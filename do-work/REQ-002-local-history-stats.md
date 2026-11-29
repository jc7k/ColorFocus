---
id: REQ-002
title: Local history and stats panel
status: pending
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
