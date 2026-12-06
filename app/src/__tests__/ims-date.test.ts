/**
 * The app must state the same IMS date as the poster and handout: IMS went
 * live on the GST portal on 1 October 2024. An older draft said "mandatory
 * since April 2026", which a judge could hold against the poster.
 */
import { describe, it, expect } from '@jest/globals';
import * as fs from 'fs';
import * as path from 'path';

const SCREENS = path.resolve(__dirname, '../screens');
const OLD = /since April 2026|अप्रैल 2026 से|एप्रिल 2026 पासून/;

describe('IMS date', () => {
  it('no screen says IMS is mandatory from April 2026', () => {
    const hits = fs.readdirSync(SCREENS).filter((f) =>
      OLD.test(fs.readFileSync(path.join(SCREENS, f), 'utf8')));
    expect(hits).toEqual([]);
  });

  it('the IMS guide gives October 2024 in every language', () => {
    const s = fs.readFileSync(path.join(SCREENS, 'ImsWalkthroughScreen.tsx'), 'utf8');
    for (const t of ['since October 2024', 'अक्टूबर 2024', 'ऑक्टोबर 2024']) expect(s).toContain(t);
  });
});
