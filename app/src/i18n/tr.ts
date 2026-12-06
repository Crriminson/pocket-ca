import type { Language } from './strings';

/** Pick an inline label for the UI language. */
export function tr(lang: Language, hi: string, en: string, mr: string): string {
  if (lang === 'mr') return mr;
  return lang === 'hi' ? hi : en;
}
