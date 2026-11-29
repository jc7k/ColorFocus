import { describe, it, expect } from 'vitest';
import { validateLanguage } from './modules/config.js';

describe('validateLanguage', () => {
  it('keeps supported languages', () => {
    for (const lang of ['zh-TW', 'english', 'spanish', 'vietnamese']) {
      expect(validateLanguage(lang)).toBe(lang);
    }
  });

  it('falls back to zh-TW for anything else', () => {
    expect(validateLanguage('klingon')).toBe('zh-TW');
    expect(validateLanguage('')).toBe('zh-TW');
  });
});
