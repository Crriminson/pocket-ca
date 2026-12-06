/**
 * Every visible label must have a Marathi version. A two-way
 * `lang === 'hi' ? '…' : '…'` makes Marathi users see English, so it must not
 * come back; use tr(lang, hi, en, mr) instead.
 */
import { describe, it, expect } from '@jest/globals';
import * as fs from 'fs';
import * as path from 'path';
import { tr } from '../i18n/tr';
import strings from '../i18n/strings';

const SRC = path.resolve(__dirname, '..');
const TWO_WAY = /\b(lang|l|isHi)\s*(===\s*'hi')?\s*\?\s*(['"`])[^'"`\n]*\3\s*:\s*(['"`])[^'"`\n]*\4/;

function files(dir: string): string[] {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const p = path.join(dir, d.name);
    if (d.isDirectory()) return d.name === '__tests__' || d.name === 'i18n' ? [] : files(p);
    return /\.tsx?$/.test(d.name) ? [p] : [];
  });
}

describe('i18n coverage', () => {
  it('has no Hindi/English-only inline labels', () => {
    const hits: string[] = [];
    for (const f of files(SRC)) {
      fs.readFileSync(f, 'utf8').split('\n').forEach((line, i) => {
        const m = line.match(TWO_WAY);
        if (m && !line.includes("'mr'")) hits.push(`${path.relative(SRC, f)}:${i + 1}`);
      });
    }
    expect(hits).toEqual([]);
  });

  it('Hindi and Marathi tables hold no English-only labels', () => {
    // Proper terms that stay in Latin script in every language.
    const KEEP = new Set(['name', 'gstr2bSummary', 'gstinLabel', 'gstinPlaceholder', 'gstin',
      'turnover1', 'turnover2', 'turnover3', 'turnover4', 'imsAccept', 'imsHold', 'entries']);
    const latin: string[] = [];
    const walk = (lang: string, obj: Record<string, unknown>, at: string) => {
      for (const [k, v] of Object.entries(obj)) {
        if (typeof v === 'string') {
          if (!KEEP.has(k) && !/[ऀ-ॿ]/.test(v)) latin.push(`${lang}.${at}${k}`);
        } else if (v && typeof v === 'object') walk(lang, v as Record<string, unknown>, `${at}${k}.`);
      }
    };
    walk('hi', strings.hi as unknown as Record<string, unknown>, '');
    walk('mr', strings.mr as unknown as Record<string, unknown>, '');
    expect(latin).toEqual([]);
  });

  it('tr picks the label for each language', () => {
    expect(tr('hi', 'सभी', 'All', 'सर्व')).toBe('सभी');
    expect(tr('en', 'सभी', 'All', 'सर्व')).toBe('All');
    expect(tr('mr', 'सभी', 'All', 'सर्व')).toBe('सर्व');
  });
});
