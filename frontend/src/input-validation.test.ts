import { describe, it, expect } from 'vitest';
import { isTrustedAvatarUrl, validateLanguage } from './modules/config.js';

describe('isTrustedAvatarUrl', () => {
  it('accepts HTTPS images from Google user-content servers', () => {
    expect(isTrustedAvatarUrl('https://lh3.googleusercontent.com/a/abc123=s96-c')).toBe(true);
    expect(isTrustedAvatarUrl('https://lh5.googleusercontent.com/photo.jpg')).toBe(true);
  });

  it('rejects other hosts, look-alike hosts, and non-HTTPS URLs', () => {
    expect(isTrustedAvatarUrl('https://example.com/a.png')).toBe(false);
    expect(isTrustedAvatarUrl('https://googleusercontent.com.evil.test/a.png')).toBe(false);
    expect(isTrustedAvatarUrl('https://evilgoogleusercontent.com/a.png')).toBe(false);
    expect(isTrustedAvatarUrl('http://lh3.googleusercontent.com/a.png')).toBe(false);
    expect(isTrustedAvatarUrl('javascript:alert(1)')).toBe(false);
  });

  it('rejects missing or malformed values', () => {
    expect(isTrustedAvatarUrl(undefined)).toBe(false);
    expect(isTrustedAvatarUrl('')).toBe(false);
    expect(isTrustedAvatarUrl('not a url')).toBe(false);
    expect(isTrustedAvatarUrl(42)).toBe(false);
  });
});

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
