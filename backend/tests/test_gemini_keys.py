"""Gemini key rotation: several keys in GEMINI_API_KEYS, tried in turn when one runs out."""
import pytest

from core import gemini


class FakeResp:
    def __init__(self, text):
        self.text = text


class FakeClient:
    """Answers with `outcomes[(key, model)]`: an exception to raise or a string to return."""

    def __init__(self, key, outcomes, calls):
        self.key = key
        self.models = self
        self._outcomes = outcomes
        self._calls = calls

    def generate_content(self, model, contents, config):
        self._calls.append((self.key, model))
        out = self._outcomes.get((self.key, model), "ok")
        if isinstance(out, Exception):
            raise out
        return FakeResp(out)


@pytest.fixture
def fake(monkeypatch):
    outcomes, calls = {}, []
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEYS", "k1, k2 ,k3")
    monkeypatch.setattr(gemini, "MODEL", "fast")
    monkeypatch.setattr(gemini, "FALLBACK_MODEL", "big")
    monkeypatch.setattr(gemini, "_clients", {})
    monkeypatch.setattr(gemini, "_preferred", 0)
    monkeypatch.setattr(gemini, "_make_client", lambda key: FakeClient(key, outcomes, calls))
    monkeypatch.setattr(gemini.time, "sleep", lambda s: None)
    return outcomes, calls


QUOTA = RuntimeError("429 RESOURCE_EXHAUSTED. You exceeded your current quota")
BAD_KEY = RuntimeError("400 INVALID_ARGUMENT. API key not valid. Please pass a valid API key.")
OVERLOADED = RuntimeError("503 UNAVAILABLE. The model is overloaded.")


def test_reads_keys_from_list_and_single_var(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k0")
    monkeypatch.setenv("GEMINI_API_KEYS", "k1,,k0, k2,YOUR_GEMINI_API_KEY")
    assert gemini.api_keys() == ["k0", "k1", "k2"]
    assert gemini.has_key()


def test_no_keys_means_no_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("GEMINI_API_KEYS", " , ")
    assert gemini.api_keys() == []
    assert not gemini.has_key()


def test_quota_on_first_key_moves_to_second_without_retrying(fake):
    outcomes, calls = fake
    outcomes[("k1", "fast")] = QUOTA
    assert gemini.generate_text("hi") == "ok"
    assert calls == [("k1", "fast"), ("k2", "fast")]


def test_invalid_key_is_skipped(fake):
    outcomes, calls = fake
    outcomes[("k1", "fast")] = BAD_KEY
    outcomes[("k2", "fast")] = BAD_KEY
    assert gemini.generate_text("hi") == "ok"
    assert calls[-1] == ("k3", "fast")


def test_working_key_is_remembered_for_the_next_call(fake):
    outcomes, calls = fake
    outcomes[("k1", "fast")] = QUOTA
    gemini.generate_text("one")
    calls.clear()
    gemini.generate_text("two")
    assert calls == [("k2", "fast")]


def test_all_keys_out_on_fast_model_falls_back_to_big_model(fake):
    outcomes, calls = fake
    for k in ("k1", "k2", "k3"):
        outcomes[(k, "fast")] = QUOTA
    assert gemini.generate_text("hi") == "ok"
    assert calls[-1] == ("k1", "big")


def test_overload_retries_then_tries_next_key(fake):
    outcomes, calls = fake
    outcomes[("k1", "fast")] = OVERLOADED
    assert gemini.generate_text("hi") == "ok"
    assert calls == [("k1", "fast"), ("k1", "fast"), ("k2", "fast")]


def test_bad_request_is_not_retried_on_other_keys(fake, monkeypatch):
    outcomes, calls = fake
    outcomes[("k1", "fast")] = RuntimeError("400 INVALID_ARGUMENT. Request contains an invalid argument.")
    with pytest.raises(RuntimeError, match="invalid argument"):
        gemini._generate("hi", json_mode=False)
    assert calls == [("k1", "fast")]


def test_everything_failing_raises_the_last_error(fake):
    outcomes, calls = fake
    for k in ("k1", "k2", "k3"):
        for m in ("fast", "big"):
            outcomes[(k, m)] = QUOTA
    with pytest.raises(RuntimeError, match="RESOURCE_EXHAUSTED"):
        gemini._generate("hi", json_mode=False)
    assert len(calls) == 6
