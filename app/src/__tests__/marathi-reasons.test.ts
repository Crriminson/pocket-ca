/**
 * Marathi (mr) reason, action and supplier-message text.
 *
 * In Marathi mode the diagnosis must explain each mismatch in Marathi, not
 * fall back to English. Results that only carry Hindi (backend place-of-supply
 * verdicts) fall back to Hindi: same script, closer to Marathi than English.
 */
import { describe, it, expect } from '@jest/globals';
import { runDiagnosis, generateWhatsAppMessage } from '../data/matching-engine';
import { localizedReason, localizedAction } from '../data/localize-result';
import { mockInvoices } from '../data/mock-invoices';
import { mockGstr2b } from '../data/mock-gstr2b';
import { DiagnosisResult } from '../data/types';

const DEVANAGARI = /[ऀ-ॿ]/;
const results = runDiagnosis(mockInvoices, mockGstr2b);
const byId = (id: string) => results.find((r) => r.invoiceId === id)!;

describe('Marathi reasons from the matching engine', () => {
  it('every result carries Marathi reason and action text', () => {
    for (const r of results) {
      expect(r.reason_mr).toMatch(DEVANAGARI);
      expect(r.action_mr).toMatch(DEVANAGARI);
      expect(r.reason_mr).not.toBe(r.reason_hi);
    }
  });

  it('HSN mismatch names both codes in Marathi', () => {
    const r = byId('inv-001');
    expect(r.type).toBe('hsn_mismatch');
    expect(r.reason_mr).toContain('1006');
    expect(r.reason_mr).toContain('1905');
    expect(r.reason_mr).toContain('चुकीचा HSN कोड');
  });

  it('missing transaction says the supplier has not filed (Marathi)', () => {
    const r = byId('inv-002');
    expect(r.type).toBe('missing_transaction');
    expect(r.reason_mr).toContain('file केलेले नाही');
  });
});

describe('Section 17(5) blocked-credit copy', () => {
  it('the demo restaurant invoice carries Marathi warning text', () => {
    const v = results.find((r) => r.s17_5?.s17_5_flag === 'FLAGGED')!.s17_5!.verdict_copy;
    for (const t of [v.caution_strip_mr, v.expanded_explanation_mr, v.ca_verify_prompt_mr]) {
      expect(t).toMatch(DEVANAGARI);
    }
    expect(v.caution_strip_mr).not.toBe(v.caution_strip_hi);
    expect(v.caution_strip_mr).toContain('17(5)');
  });
});

describe('localizedReason / localizedAction', () => {
  const r = byId('inv-001');

  it('picks the text for each language', () => {
    expect(localizedReason(r, 'en')).toBe(r.reason_en);
    expect(localizedReason(r, 'hi')).toBe(r.reason_hi);
    expect(localizedReason(r, 'mr')).toBe(r.reason_mr);
    expect(localizedAction(r, 'mr')).toBe(r.action_mr);
  });

  it('falls back to Hindi when a result has no Marathi text', () => {
    const noMr: DiagnosisResult = { ...r, reason_mr: undefined, action_mr: undefined };
    expect(localizedReason(noMr, 'mr')).toBe(r.reason_hi);
    expect(localizedAction(noMr, 'mr')).toBe(r.action_hi);
  });
});

describe('supplier WhatsApp message in Marathi', () => {
  it('drafts a Marathi message for each issue type', () => {
    for (const id of ['inv-001', 'inv-002', 'inv-003']) {
      const msg = generateWhatsAppMessage(byId(id), 'mr');
      expect(msg).toContain('नमस्कार');
      expect(msg).toContain(byId(id).invoiceNumber);
    }
  });
});
