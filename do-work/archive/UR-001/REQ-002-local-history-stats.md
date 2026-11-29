---
id: REQ-002
title: Local history and stats panel
status: completed
claimed_at: 2026-11-29T15:18:10Z
route: B
commit: 2cc47e4
completed_at: 2026-11-29T15:21:40Z
created_at: 2026-11-29T15:05:10Z
user_request: UR-001
related: [REQ-001, REQ-003]
batch: local-stats
---

# Local History and Stats Panel

## What
Save each checked puzzle result in the browser's `localStorage` and show a small stats panel read from that saved history. This replaces the never-working Supabase history.

## Detailed Requirements

**Saving**

- When "Check" is pressed, append one small record to a `colorFocusHistory` list in `localStorage`. The call site is in `frontend/src/modules/answers.js`, right after `showResults(...)` (~line 322 at commit `ea78704`), where `savePuzzleHistory` was called before REQ-001.
- Record fields: date/time, seed (not in the approved list; added at capture so repeat checks and imported records can be matched), grid size, color count, difficulty, language, correct count, total count, total off ("how far off").
- Cap the list at a few hundred entries; drop the oldest when over the cap.
- Follow the existing `localStorage` pattern in `frontend/src/modules/state.js` (the `colorFocus*` keys) and validate data read back the way `config.js` validates preferences. Corrupt or missing data must fall back to an empty history, never break the app.
- Saving must not throw if `localStorage` is unavailable or full (private browsing, quota).
- Decide and test what happens if "Check" is pressed more than once on the same puzzle, so one puzzle is not counted several times.

**Stats panel**

- A small panel showing: puzzles completed, recent accuracy, and a streak, all computed from the saved list.
- Updates after each check.
- All new visible text goes in `shared/ui_text.json` for every language in the file (zh-TW, english, spanish, vietnamese, and japanese, which the other session added after capture; the Python tests check that every key has every language), and uses the existing `data-i18n` / `getUIText` mechanism.
- Legible and simple for elderly users; reuse existing spacing and color variables; mobile-first.

**Tests and docs**

- Add frontend tests (vitest, alongside the existing `frontend/src/*.test.ts`) for the storage logic (append, cap, validation of bad data) and the stats calculations (accuracy, streak).
- Keep the pure logic in its own small module (for example `frontend/src/modules/history.js`) so it can be tested without the DOM.
- Update `CLAUDE.md` / README architecture notes to describe where history is stored.

## Constraints

- **Do not start until the other session has finished its work on `main`**, and after REQ-001. Re-read the files first; line numbers will have moved.
- Keep it as simple and small as possible. No new dependencies, no build step, vanilla JS in the existing module pattern.
- No animations that could disorient.
- `frontend/puzzle.html` and `shared/ui_text.json` are sensitive files: add only what the panel needs.
- Must work on iOS Safari and Android Chrome.
- Run `uv run pytest -v` (the Python tests check `ui_text.json` structure and language coverage) and `cd frontend && pnpm test`.

## Dependencies

- Depends on: REQ-001 (removes the old save call at the same spot).
- Blocks: REQ-003 (export/import reads and writes this list).

## Builder Guidance

- Certainty level: Firm on what to store and show; the layout and exact wording are the builder's call.
- Scope cues: "Can the app save state and stats in a simpler way?" The user wants the simplest thing that works for one person.
- Known trade-off the user accepted: data lives in one browser on one device; clearing site data erases it, and iOS Safari can evict storage for sites left unused for a while. REQ-003 is the mitigation.

## Open Questions

- "Recent accuracy": suggested definition is the average of the last 10 puzzles. Builder may choose, but state it in the UI label or docs.
- "Streak": suggested definition is consecutive calendar days (local time) with at least one puzzle completed.
- Where the panel sits (below the results, or in the existing settings/about modal) is not specified.
- Preferences (language, grid size, difficulty, spacing, sound) already persist in `localStorage`; "save state" is taken to mean those plus history. Saving an in-progress puzzle was not requested.

## Full Context
See [user-requests/UR-001/input.md](./user-requests/UR-001/input.md) for complete verbatim input and the review findings.

---
*Source: See UR-001/input.md for full verbatim input*

## Verification

**Source**: UR-001/input.md
**Pre-fix coverage**: 100% (9/9 items)
**Post-fix coverage**: 100% (9/9 items)

### Coverage Map

| # | Item | REQ Section | Status |
|---|------|-------------|--------|
| 1 | Save state and stats in a simpler way | What | Full |
| 2 | Append a record when "Check" is pressed | Detailed Requirements | Full |
| 3 | Record: date, grid size, colors, difficulty, language, correct/total, how far off | Detailed Requirements | Full |
| 4 | `colorFocusHistory` list in `localStorage` | Detailed Requirements | Full |
| 5 | Capped at a few hundred entries | Detailed Requirements | Full |
| 6 | Small stats panel: puzzles completed, recent accuracy, streak | Detailed Requirements | Full |
| 7 | Single-user, personal exercise, not clinical | Builder Guidance | Full |
| 8 | One-browser / eviction trade-off | Builder Guidance | Full |
| 9 | Wait for the other session on `main`; avoid conflicts | Constraints | Full |

### Fixes Applied (re-verified 2026-11-29 against the working tree)

- Language list corrected from four to five: `shared/ui_text.json` now includes japanese.
- Marked `seed` in the record fields as an addition made at capture, not part of the list the user approved.

*Verified by verify-request action*

---

## Triage

**Route: B** - Medium

**Reasoning:** Clear outcome with a named call site, but panel placement, the repeat-check rule and the i18n/storage patterns had to be read from the existing code.

## Plan

1. New pure module `frontend/src/modules/history.js`: `validateRecord`, `validateHistory`, `loadHistory`, `saveHistory`, `addRecord`, `computeStats`. Key `colorFocusHistory`, cap 500, try/catch around all storage access, validation reusing `VALID_LANGUAGES` / `VALID_DIFFICULTIES` from `config.js`.
2. `answers.js`: after `showResults(...)` in `checkAnswers`, save one record (date, seed, grid size, colors, difficulty, language, correct, total, total off). Save only once per generated puzzle; add `renderStats()`.
3. `puzzle.html`: a static "Your Progress" card below the answer key with three numbers, reusing `.results-summary` / `.result-stat`. Labels via `data-i18n`.
4. `puzzle.css`: card styles from existing variables; hide in print.
5. `index.js`: call `renderStats()` at startup.
6. `shared/ui_text.json`: four keys in all five languages.
7. Tests in `frontend/src/history.test.ts`; docs in CLAUDE.md and README.

Open questions decided: recent accuracy = mean of the last 10 puzzles (stated in the label); streak = consecutive local calendar days, counted from today or from yesterday if nothing was done yet today; panel sits below the answer key, always visible.

*Planned inline by the work action (no Plan agent spawned)*

## Plan Verification

**Source**: REQ-002 (16 items enumerated)
**Pre-fix coverage**: 94% (15 full, 0 partial, 1 missing)
**Post-fix coverage**: 100% (16/16 items addressed)

| # | Requirement | Plan Step | Status |
|---|------------|-----------|--------|
| 1 | Append a record on Check at the old save call site | 2 | Full |
| 2 | Record fields incl. seed | 2 | Full |
| 3 | Cap, drop oldest | 1 | Full |
| 4 | `colorFocus*` key pattern, validate on read, fall back to empty | 1 | Full |
| 5 | Never throw when storage unavailable/full | 1 | Full |
| 6 | Repeat Check does not double count | 2 | Full |
| 7 | Panel: completed, recent accuracy, streak | 3 | Full |
| 8 | Updates after each check | 2 | Full |
| 9 | Text in ui_text.json, five languages, data-i18n | 3, 6 | Full |
| 10 | Legible, existing variables, mobile-first | 3, 4 | Full |
| 11 | Vitest tests for storage and stats | 7 | Full |
| 12 | Pure logic in its own module | 1 | Full |
| 13 | CLAUDE.md / README | 7 | Full |
| 14 | No dependencies, no animation, minimal html/json changes | all | Full |
| 15 | Both test suites | 7 | Full |
| 16 | Check the page in a browser (iOS Safari / Android Chrome support) | -- | Missing -> Fixed (added a browser run to testing) |

### Fixes Applied

- Added a real-browser run of the page to the testing step.
- During implementation, added one rule not in the plan: a Check with every answer left blank is not saved, so an accidental tap does not record 0%.

*Verified by verify-plan action*

## Exploration

Done inline while planning:

- `state.js` reads `colorFocus*` keys at load and validates with `config.js` functions; `config.js` already imports cleanly under vitest's node environment.
- `ui.js` `updateAllUIText()` fills every `[data-i18n]` element, so static labels need no extra code.
- `generatePuzzle()` stores a new array in `state.currentPuzzle` each time, so object identity tells whether a puzzle was already saved.
- Existing strings for Spanish and Vietnamese are written without diacritics; the new strings follow that. `tests/test_japanese_language.py` requires a Japanese-script value for every key.

*Explored by work action*

## Implementation Summary

- Created `frontend/src/modules/history.js` and `frontend/src/history.test.ts` (14 tests).
- `answers.js`: save on first answered check of each puzzle; `renderStats()`.
- `index.js`: `renderStats()` at startup.
- `puzzle.html`: "Your Progress" card (19 lines). `puzzle.css`: `.stats-section` rules, hidden in print.
- `shared/ui_text.json`: `stats_header`, `stats_completed`, `stats_recent_accuracy`, `stats_streak`.
- README, CLAUDE.md, roadmap items 11 and 13 marked done.

**Behavior decisions:** only the first answered check of a puzzle is saved (later checks show the correct counts, so they would inflate accuracy); regenerating the same seed counts as a new attempt; a puzzle checked after revealing the answer key is still saved.

**Follow-up:** the new zh-TW, Spanish, Vietnamese and Japanese labels were written by the assistant and are not native-speaker reviewed.

*Completed by work action (Route B)*

## Testing

**Tests run:** `uv run pytest -q`; `cd frontend && pnpm test`
**Result:** ✓ 240 Python tests passing; ✓ 144 frontend tests passing (14 new in `history.test.ts`: validation, corrupt data, cap, storage errors, accuracy window, streak incl. month boundary)

**Browser run (Chrome, 500px wide, local server):** empty history shows 0 / - / 0; blank Check saves nothing; first answered Check saves one record and updates the panel; second Check on the same puzzle does not add another; a new puzzle adds a second record; corrupt `colorFocusHistory` loads as empty with no console errors.

**Not tested:** iOS Safari and Android Chrome on real devices. The once-per-puzzle rule lives in DOM code and is covered by the browser run, not by a unit test.

*Verified by work action*
