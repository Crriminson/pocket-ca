"""Backup AI providers (Groq, then GitHub Models) behind Gemini."""
import pytest

from core import gemini, llm_backups


@pytest.fixture
def chain(monkeypatch):
    """Gemini out of quota on its only key; record every backup call."""
    calls = []
    replies = {}  # provider name -> str reply or Exception

    monkeypatch.setenv("GEMINI_API_KEY", "k1")
    monkeypatch.delenv("GEMINI_API_KEYS", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "g")
    monkeypatch.setenv("GITHUB_MODELS_TOKEN", "h")

    def gemini_down(*a, **k):
        raise RuntimeError("429 RESOURCE_EXHAUSTED quota")

    monkeypatch.setattr(gemini, "_generate", gemini_down)

    def fake_post(provider, key, body):
        calls.append((provider["name"], body))
        out = replies.get(provider["name"], '{"supplierName": "Ramesh Traders"}')
        if isinstance(out, Exception):
            raise out
        return out

    monkeypatch.setattr(llm_backups, "_post", fake_post)
    # the local model is not installed in tests
    from core import local_llm
    monkeypatch.setattr(local_llm, "is_available", lambda: False)
    return calls, replies


def test_image_read_falls_through_to_groq_vision_model(chain):
    calls, _ = chain
    data = gemini.generate_json_from_image("read it", b"\x89PNG", "image/png")
    assert data == {"supplierName": "Ramesh Traders"}
    assert gemini.last_method() == "groq"
    name, body = calls[0]
    assert name == "groq"
    assert body["model"] == llm_backups.PROVIDERS[0]["vision_default"]
    parts = body["messages"][0]["content"]
    assert parts[1]["image_url"]["url"].startswith("data:image/png;base64,")
    assert body["response_format"] == {"type": "json_object"}


def test_text_uses_text_model_without_json_mode(chain):
    calls, replies = chain
    replies["groq"] = "Input tax credit is ..."
    assert gemini.generate_text("what is ITC?") == "Input tax credit is ..."
    _, body = calls[0]
    assert body["model"] == llm_backups.PROVIDERS[0]["text_default"]
    assert "response_format" not in body
    assert body["messages"][0]["content"] == "what is ITC?"


def test_groq_failing_moves_to_github(chain):
    calls, replies = chain
    replies["groq"] = RuntimeError("429 rate limit")
    assert gemini.generate_json("x") == {"supplierName": "Ramesh Traders"}
    assert [c[0] for c in calls] == ["groq", "github"]
    assert gemini.last_method() == "github"


def test_json_wrapped_in_fences_is_parsed(chain):
    _, replies = chain
    replies["groq"] = '```json\n{"a": 1}\n```'
    assert gemini.generate_json("x") == {"a": 1}


def test_unset_provider_is_skipped(chain, monkeypatch):
    calls, _ = chain
    monkeypatch.delenv("GROQ_API_KEY")
    gemini.generate_json("x")
    assert [c[0] for c in calls] == ["github"]


def test_everything_down_raises(chain):
    _, replies = chain
    replies["groq"] = RuntimeError("down")
    replies["github"] = RuntimeError("down")
    with pytest.raises(RuntimeError):
        gemini.generate_json_from_image("read it", b"img", "image/jpeg")


def test_available_without_any_gemini_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEYS", raising=False)
    monkeypatch.delenv("GITHUB_MODELS_TOKEN", raising=False)
    monkeypatch.setenv("GROQ_API_KEY", "g")
    assert not gemini.has_key()
    assert gemini.available()
    monkeypatch.delenv("GROQ_API_KEY")
    assert not gemini.available()


def test_gemini_answer_wins_when_it_works(chain, monkeypatch):
    calls, _ = chain

    class R:
        text = '{"from": "gemini"}'

    monkeypatch.setattr(gemini, "_generate", lambda *a, **k: R())
    assert gemini.generate_json("x") == {"from": "gemini"}
    assert gemini.last_method() == "gemini"
    assert calls == []
