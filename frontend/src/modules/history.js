/**
 * Local puzzle history.
 * Saves each checked result in the browser's localStorage and computes simple stats.
 * No DOM access here, so the logic can be tested on its own.
 */

import { VALID_LANGUAGES, VALID_DIFFICULTIES } from './config.js';

export const HISTORY_KEY = 'colorFocusHistory';
export const HISTORY_CAP = 500;
export const RECENT_COUNT = 10;

function isIntInRange(value, min, max) {
  return Number.isInteger(value) && value >= min && value <= max;
}

/**
 * Return a clean copy of a history record, or null if it is not well formed.
 */
export function validateRecord(record) {
  if (!record || typeof record !== 'object') return null;
  const { date, seed, gridSize, colors, difficulty, language, correct, total, totalOff } = record;
  if (typeof date !== 'string' || isNaN(Date.parse(date))) return null;
  if (!isIntInRange(seed, 0, Number.MAX_SAFE_INTEGER)) return null;
  if (!isIntInRange(gridSize, 1, 8)) return null;
  if (!isIntInRange(colors, 1, 8)) return null;
  if (!VALID_DIFFICULTIES.includes(difficulty)) return null;
  if (!VALID_LANGUAGES.includes(language)) return null;
  if (!isIntInRange(total, 1, 8)) return null;
  if (!isIntInRange(correct, 0, total)) return null;
  if (!isIntInRange(totalOff, 0, 8 * 64)) return null;
  return { date: new Date(date).toISOString(), seed, gridSize, colors, difficulty, language, correct, total, totalOff };
}

/**
 * Keep only well-formed records, newest HISTORY_CAP of them. Anything else gives [].
 */
export function validateHistory(list) {
  if (!Array.isArray(list)) return [];
  return list.map(validateRecord).filter(Boolean).slice(-HISTORY_CAP);
}

/**
 * Read the saved history. Missing, corrupt or unreadable data gives [].
 */
export function loadHistory(storage = globalThis.localStorage) {
  try {
    return validateHistory(JSON.parse(storage.getItem(HISTORY_KEY)));
  } catch {
    return [];
  }
}

/**
 * Write the history. Returns false instead of throwing if storage is unavailable or full.
 */
export function saveHistory(history, storage = globalThis.localStorage) {
  try {
    storage.setItem(HISTORY_KEY, JSON.stringify(validateHistory(history)));
    return true;
  } catch {
    return false;
  }
}

/**
 * Append one result to the saved history (oldest entries drop off past the cap).
 */
export function addRecord(record, storage = globalThis.localStorage) {
  return saveHistory([...loadHistory(storage), record], storage);
}

function dayKey(date) {
  return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`;
}

/**
 * Stats shown in the progress panel:
 * - completed: number of saved puzzles
 * - recentAccuracy: average accuracy (%) of the last RECENT_COUNT puzzles, null if none
 * - streak: consecutive calendar days (local time) with at least one puzzle,
 *   counted back from today, or from yesterday if nothing was done yet today
 */
export function computeStats(history, now = new Date()) {
  const recent = history.slice(-RECENT_COUNT);
  const recentAccuracy = recent.length
    ? Math.round(recent.reduce((sum, r) => sum + (r.correct / r.total) * 100, 0) / recent.length)
    : null;

  const days = new Set(history.map(r => dayKey(new Date(r.date))));
  const day = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  if (!days.has(dayKey(day))) day.setDate(day.getDate() - 1);
  let streak = 0;
  while (days.has(dayKey(day))) {
    streak++;
    day.setDate(day.getDate() - 1);
  }

  return { completed: history.length, recentAccuracy, streak };
}

// ===========================================
// EXPORT / IMPORT
// ===========================================

/**
 * File name for an exported history, e.g. colorfocus-history-2026-11-29.json (local date)
 */
export function exportFileName(now = new Date()) {
  const pad = n => String(n).padStart(2, '0');
  return `colorfocus-history-${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}.json`;
}

/**
 * Read the text of an exported file. Returns the well-formed records in it,
 * or null if it is not JSON, not a list, or has no usable record.
 */
export function parseImport(text) {
  try {
    const records = validateHistory(JSON.parse(text));
    return records.length ? records : null;
  } catch {
    return null;
  }
}

/**
 * Add imported records to the existing history without losing anything:
 * records already present (same date/time and seed) are skipped, the result
 * is sorted oldest first and the cap still applies.
 */
export function mergeHistory(existing, imported) {
  const key = r => `${r.date}|${r.seed}`;
  const seen = new Set(existing.map(key));
  const added = imported.filter(r => !seen.has(key(r)) && seen.add(key(r)));
  const history = [...existing, ...added]
    .sort((a, b) => a.date.localeCompare(b.date))
    .slice(-HISTORY_CAP);
  return { history, added: added.length };
}

/**
 * Import an exported file's text into the saved history.
 * Returns the number of new records, or null if the file is unusable or saving failed.
 */
export function importHistory(text, storage = globalThis.localStorage) {
  const imported = parseImport(text);
  if (!imported) return null;
  const { history, added } = mergeHistory(loadHistory(storage), imported);
  return saveHistory(history, storage) ? added : null;
}
