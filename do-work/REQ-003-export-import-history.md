---
id: REQ-003
title: Export / Import history
status: pending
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
