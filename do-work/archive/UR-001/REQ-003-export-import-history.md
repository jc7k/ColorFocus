---
id: REQ-003
title: Export / Import history
status: completed
claimed_at: 2026-11-29T15:22:03Z
route: B
completed_at: 2026-11-29T15:24:26Z
created_at: 2026-11-29T15:05:10Z
user_request: UR-001
related: [REQ-001, REQ-002]
batch: local-stats
---

# Export / Import History

## What
Add an "Export / Import history" control so the locally saved puzzle history can be saved to a JSON file and loaded back, for backup and for moving to another device.

## Detailed Requirements

- **Export:** downloads the `colorFocusHistory` list (from REQ-002) as a JSON file, with a dated file name such as `colorfocus-history-2026-11-29.json`.
- **Import:** lets the user pick a JSON file, validates it, and loads it into the saved history. The stats panel refreshes afterward.
- Validate imported data with the same checks REQ-002 uses when reading from `localStorage`: reject files that are not JSON or not a list of well-formed records, skip bad records, and never write unvalidated values to the page. Show a clear, localized message on success and on failure.
- The cap from REQ-002 still applies after import.
- Controls sit with the stats panel from REQ-002.
- All new visible text goes in `shared/ui_text.json` for every language in the file (zh-TW, english, spanish, vietnamese, and japanese, which the other session added after capture; the Python tests check that every key has every language).
- Large, clearly labeled buttons suitable for elderly users.
- Add frontend tests for the import validation and merge logic.
- Mention export/import in the README where the stats are described.

## Constraints

- **Do not start until the other session has finished its work on `main`**, and after REQ-002.
- Keep it as simple and small as possible. No new dependencies, no build step; use a Blob download link and a file input.
- Must work on iOS Safari and Android Chrome; test the download and file picker on both, since iOS Safari handles downloads differently from desktop.
- The Content Security Policy in `frontend/puzzle.html` is tightened by REQ-001; make sure a `blob:` download still works under it and widen it only as far as needed.
- Avoid `alert` / `confirm` dialogs if the app has an existing inline message pattern.
- Run `uv run pytest -v` and `cd frontend && pnpm test`.

## Dependencies

- Depends on: REQ-002 (history storage and validation, stats panel).

## Builder Guidance

- Certainty level: Firm that the button is wanted ("include the export/import button"); behavior details are the builder's call.
- Scope cues: this exists for backup and moving devices, because local data is lost if site data is cleared. Keep it to two buttons.

## Open Questions

- Merge or replace on import: suggested default is merge, skipping records already present (same date/time and seed), so importing a backup never destroys newer results.
- Whether export should also include preferences (language, grid size, difficulty, spacing, sound). Not requested; default is history only.

## Full Context
See [user-requests/UR-001/input.md](./user-requests/UR-001/input.md) for complete verbatim input and the review findings.

---
*Source: See UR-001/input.md for full verbatim input*

## Verification

**Source**: UR-001/input.md
**Pre-fix coverage**: 100% (5/5 items)
**Post-fix coverage**: 100% (5/5 items)

### Coverage Map

| # | Item | REQ Section | Status |
|---|------|-------------|--------|
| 1 | Include the export/import button | What | Full |
| 2 | Saves a JSON file | Detailed Requirements | Full |
| 3 | For backup and moving devices | What / Builder Guidance | Full |
| 4 | Single-user, keep it simple | Constraints / Builder Guidance | Full |
| 5 | Wait for the other session on `main`; avoid conflicts | Constraints | Full |

### Fixes Applied (re-verified 2026-11-29 against the working tree)

- Language list corrected from four to five: `shared/ui_text.json` now includes japanese.

*Verified by verify-request action*

---

## Triage

**Route: B** - Medium

**Reasoning:** Clear outcome that builds directly on the REQ-002 module; merge rule, messages and mobile file handling needed deciding.

## Plan

1. `history.js`: add `exportFileName`, `parseImport` (reuses `validateHistory`), `mergeHistory` (skip same date + seed, sort, cap), `importHistory`.
2. `answers.js`: `exportHistory()` (Blob + temporary download link) and `importHistoryFile(file)` (FileReader, then merge, message, `renderStats()`).
3. `puzzle.html`: two `secondary` buttons, a hidden file input and a `role="status"` message line inside the progress card. `puzzle.css`: button row and message styles.
4. `index.js`: wire the three controls.
5. `shared/ui_text.json`: five keys in all five languages.
6. Tests for parse, merge and import; README and CLAUDE.md.
7. Browser run, including a CSP violation listener.

Open questions decided: import merges and never removes; export is history only (no preferences).

*Planned inline by the work action (no Plan agent spawned)*

## Plan Verification

**Source**: REQ-003 (13 items enumerated)
**Pre-fix coverage**: 100% (13/13 items addressed)

| # | Requirement | Plan Step | Status |
|---|------------|-----------|--------|
| 1 | Export as JSON with dated file name | 1, 2 | Full |
| 2 | Import: pick, validate, load, refresh panel | 1, 2 | Full |
| 3 | Same validation as localStorage reads; skip bad records; reject non-JSON / non-list | 1 | Full |
| 4 | Never write unvalidated values to the page | 1, 2 | Full |
| 5 | Localized success and failure messages | 2, 5 | Full |
| 6 | Cap still applies | 1 | Full |
| 7 | Controls sit with the stats panel | 3 | Full |
| 8 | Text in all five languages | 5 | Full |
| 9 | Large, clearly labeled buttons | 3 | Full |
| 10 | Tests for validation and merge | 6 | Full |
| 11 | README mention | 6 | Full |
| 12 | Blob link + file input, no alert/confirm, no dependencies | 2, 3 | Full |
| 13 | CSP check; both test suites; iOS/Android | 7 | Full (real devices not available, see Testing) |

*Verified by verify-plan action*

## Exploration

**Not needed** -- builds on the REQ-002 module and panel written in this same run. Checked: the app's inline messages use plain elements with `textContent` (no toast helper), and `button.secondary` already has the 44px minimum height.

*Skipped by work action*

## Implementation Summary

- `history.js`: `exportFileName`, `parseImport`, `mergeHistory`, `importHistory`.
- `answers.js`: `exportHistory`, `importHistoryFile`; messages set with `textContent` only. Files over 2 MB are refused.
- `index.js`: wiring. `puzzle.html`: 6 lines in the progress card. `puzzle.css`: `.stats-buttons`, `.stats-message`.
- `shared/ui_text.json`: `history_export_btn`, `history_import_btn`, `history_import_success`, `history_import_error`, `history_empty`.
- README and CLAUDE.md updated.
- CSP left as tightened by REQ-001; no widening was needed.

**Behavior decisions:** import merges (same date/time + seed is a duplicate), keeps the newest 500; a file with no usable record is refused and saved history is left untouched; Export with an empty history shows "No results saved yet" instead of downloading an empty file.

**Follow-up:** the new non-English strings are not native-speaker reviewed.

*Completed by work action (Route B)*

## Testing

**Tests run:** `uv run pytest -q`; `cd frontend && pnpm test`
**Result:** ✓ 240 Python tests passing; ✓ 154 frontend tests passing (10 new: file name, parse, merge, import)

**Browser run (Chrome, 500px wide, local server):** Export with empty history shows the message and creates no link; Export with history creates a `blob:` link named `colorfocus-history-2026-11-29.json`; importing a file with one good, one junk and one duplicate record adds 1 and refreshes the panel; re-import adds 0; a non-JSON file and a record carrying an HTML string are refused with the localized error and history is unchanged; no CSP violations and no console errors; buttons are 46px tall.

**Not tested:** the download link's click was intercepted in the browser run so no file was written to disk; the actual save-to-disk step was not exercised. iOS Safari and Android Chrome were not tested on real devices (file picker and download behavior differ there).

*Verified by work action*
