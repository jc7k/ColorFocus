import { describe, it, expect } from 'vitest';
import {
  HISTORY_KEY,
  HISTORY_CAP,
  validateRecord,
  loadHistory,
  saveHistory,
  addRecord,
  computeStats
} from './modules/history.js';

function fakeStorage(initial: Record<string, string> = {}) {
  const data = new Map(Object.entries(initial));
  return {
    getItem: (key: string) => data.get(key) ?? null,
    setItem: (key: string, value: string) => { data.set(key, value); }
  };
}

function record(overrides = {}) {
  return {
    date: '2026-11-29T10:00:00.000Z',
    seed: 42,
    gridSize: 4,
    colors: 4,
    difficulty: 'easy',
    language: 'zh-TW',
    correct: 3,
    total: 4,
    totalOff: 2,
    ...overrides
  };
}

// Local-time date at noon, so day math does not depend on the test machine's time zone
function localDay(year: number, month: number, day: number) {
  return new Date(year, month - 1, day, 12).toISOString();
}

describe('validateRecord', () => {
  it('keeps a well-formed record and drops unknown fields', () => {
    expect(validateRecord({ ...record(), extra: '<b>x</b>' })).toEqual(record());
  });

  it('rejects malformed records', () => {
    expect(validateRecord(null)).toBeNull();
    expect(validateRecord('text')).toBeNull();
    expect(validateRecord(record({ date: 'not a date' }))).toBeNull();
    expect(validateRecord(record({ seed: '42' }))).toBeNull();
    expect(validateRecord(record({ gridSize: 9 }))).toBeNull();
    expect(validateRecord(record({ difficulty: 'impossible' }))).toBeNull();
    expect(validateRecord(record({ language: '<script>' }))).toBeNull();
    expect(validateRecord(record({ correct: 5, total: 4 }))).toBeNull();
    expect(validateRecord(record({ total: 0, correct: 0 }))).toBeNull();
    expect(validateRecord(record({ totalOff: -1 }))).toBeNull();
  });
});

describe('loadHistory', () => {
  it('returns an empty list when nothing is saved', () => {
    expect(loadHistory(fakeStorage())).toEqual([]);
  });

  it('returns an empty list for corrupt or wrong-shaped data', () => {
    expect(loadHistory(fakeStorage({ [HISTORY_KEY]: '{not json' }))).toEqual([]);
    expect(loadHistory(fakeStorage({ [HISTORY_KEY]: '{"a":1}' }))).toEqual([]);
  });

  it('skips bad records and keeps good ones', () => {
    const saved = JSON.stringify([record(), { junk: true }, record({ seed: 7 })]);
    expect(loadHistory(fakeStorage({ [HISTORY_KEY]: saved })).map(r => r.seed)).toEqual([42, 7]);
  });

  it('returns an empty list when storage throws', () => {
    const broken = { getItem: () => { throw new Error('blocked'); }, setItem: () => {} };
    expect(loadHistory(broken)).toEqual([]);
  });
});

describe('addRecord and saveHistory', () => {
  it('appends records in order', () => {
    const storage = fakeStorage();
    expect(addRecord(record({ seed: 1 }), storage)).toBe(true);
    expect(addRecord(record({ seed: 2 }), storage)).toBe(true);
    expect(loadHistory(storage).map(r => r.seed)).toEqual([1, 2]);
  });

  it('drops the oldest records past the cap', () => {
    const storage = fakeStorage();
    saveHistory(Array.from({ length: HISTORY_CAP }, (_, i) => record({ seed: i })), storage);
    addRecord(record({ seed: 999999 }), storage);
    const history = loadHistory(storage);
    expect(history).toHaveLength(HISTORY_CAP);
    expect(history[0].seed).toBe(1);
    expect(history[HISTORY_CAP - 1].seed).toBe(999999);
  });

  it('returns false instead of throwing when storage is full or unavailable', () => {
    const full = { getItem: () => null, setItem: () => { throw new Error('quota'); } };
    expect(addRecord(record(), full)).toBe(false);
    expect(saveHistory([record()], undefined)).toBe(false);
  });
});

describe('computeStats', () => {
  const now = new Date(2026, 10, 29, 15);

  it('gives zeros and no accuracy for an empty history', () => {
    expect(computeStats([], now)).toEqual({ completed: 0, recentAccuracy: null, streak: 0 });
  });

  it('averages accuracy over the last 10 puzzles only', () => {
    const old = Array.from({ length: 5 }, () => record({ correct: 0 }));
    const recent = Array.from({ length: 10 }, (_, i) => record({ correct: i < 5 ? 4 : 2 }));
    const stats = computeStats([...old, ...recent], now);
    expect(stats.completed).toBe(15);
    expect(stats.recentAccuracy).toBe(75);
  });

  it('counts consecutive days ending today', () => {
    const history = [
      record({ date: localDay(2026, 11, 25) }),
      record({ date: localDay(2026, 11, 27) }),
      record({ date: localDay(2026, 11, 28) }),
      record({ date: localDay(2026, 11, 28) }),
      record({ date: localDay(2026, 11, 29) })
    ];
    expect(computeStats(history, now).streak).toBe(3);
  });

  it('keeps the streak when today has no puzzle yet, and resets after a missed day', () => {
    const yesterday = [record({ date: localDay(2026, 11, 27) }), record({ date: localDay(2026, 11, 28) })];
    expect(computeStats(yesterday, now).streak).toBe(2);
    expect(computeStats([record({ date: localDay(2026, 11, 27) })], now).streak).toBe(0);
  });

  it('counts a streak across a month boundary', () => {
    const history = [record({ date: localDay(2026, 11, 30) }), record({ date: localDay(2026, 12, 1) })];
    expect(computeStats(history, new Date(2026, 11, 1, 9)).streak).toBe(2);
  });
});
