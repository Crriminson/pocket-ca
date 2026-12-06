import { DiagnosisResult } from './types';

export type ResultLang = 'hi' | 'en' | 'mr';

/** Reason text in the UI language; Marathi falls back to Hindi (same script). */
export function localizedReason(r: DiagnosisResult, lang: ResultLang): string {
  if (lang === 'en') return r.reason_en;
  if (lang === 'mr') return r.reason_mr ?? r.reason_hi;
  return r.reason_hi;
}

/** Action text in the UI language; Marathi falls back to Hindi (same script). */
export function localizedAction(r: DiagnosisResult, lang: ResultLang): string {
  if (lang === 'en') return r.action_en;
  if (lang === 'mr') return r.action_mr ?? r.action_hi;
  return r.action_hi;
}
