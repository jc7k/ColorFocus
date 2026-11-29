---
id: UR-001
title: Replace Google login with local stats storage
created_at: 2026-11-29T15:05:10Z
requests: [REQ-001, REQ-002, REQ-003]
word_count: 117
---

# Replace Google login with local stats storage

## Summary

The user treats ColorFocus as a single-user personal exercise app, not a clinical tool. After a review showed the Google/Supabase login was never configured and saves nothing, they approved removing it, saving results and stats in the browser's `localStorage` instead, and adding an Export / Import history button. Work is deferred until another session finishes active development on `main`.

## Extracted Requests

| ID | Title | Summary |
|----|-------|---------|
| REQ-001 | Remove Google login | Delete the Supabase/Google auth code, UI, schema, CSP entries and docs |
| REQ-002 | Local history and stats panel | Save each checked result to `localStorage` and show simple stats |
| REQ-003 | Export / Import history | Button to save history as a JSON file and load it back |

## Batch Constraints

- **Do not start until the other session is finished on `main`.** At capture time that session had uncommitted changes to `CLAUDE.md`, `README.md`, `frontend/puzzle.html`, `frontend/src/modules/config.js`, `frontend/src/modules/puzzle.js`, `shared/ui_text.json`, `shared/color_labels.json` and others. Before starting, check `git status` / `git log` and re-read every file named in the REQs; line numbers below are from commit `ea78704` and will have moved.
- Single-user app, personal exercise, not clinical. No accounts, no server, no new dependencies, no build step.
- Project rule (CLAUDE.md): every change as simple and small as possible.
- Target users are elderly / stroke recovery: legible, simple UI. Must work on iOS Safari and Android Chrome.
- `frontend/puzzle.html` is a protected file (changes ripple widely); `shared/ui_text.json` translations need care in all five languages (zh-TW, english, spanish, vietnamese, and japanese, which the other session added after capture).
- Run `uv run pytest -v` and `cd frontend && pnpm test` before committing.
- Suggested order: REQ-001 → REQ-002 → REQ-003 (REQ-001 and REQ-002 both touch the same call site in `answers.js`; REQ-003 needs the storage from REQ-002).

## Full Verbatim Input

**User message 1:**

> please review the code for Google login, tell me the idea behind why we need it and if there is a different approach if this is a single user app not for clinical use but just personal exercise. Can the app save state and stats in a simpler way?

**User message 2 (after the review below):**

> yes go ahead, include the export/import button. However, the other session is doing active development in main. SO that we don't create conflicts, generate a plan first using /do-work UR/REQ so we can work on this after the other session agent is finished with its work.

## Review the user approved (assistant's findings and proposal, for context)

**Why the login exists:** the roadmap and `mission.md` plan for multiple people sharing one backend (patients, caregivers viewing a linked patient's progress, clinicians getting reports). That needs a server database and a way to know who is who. None of it applies to one person on their own device.

**What the code does today (at commit `ea78704`):**

- Never switched on: `frontend/src/modules/auth.js:13` still has the placeholder `YOUR_SUPABASE_PROJECT_URL`; the live site serves the same placeholders.
- Button probably still shows: when unconfigured, `auth.js:116` hides the login section by adding a `hidden` class, but no stylesheet defines `.hidden`. Clicking "Sign in with Google" would alert "Authentication not configured. Please contact the administrator." (Not confirmed on the live page.)
- Outside dependency on every load: `auth.js:6` imports supabase-js from jsdelivr at the top of the file, configured or not. If the CDN is slow or blocked, the whole app fails to start.
- Saving would fail even if configured: `savePuzzleHistory` sends `congruent_count` and `accuracy` while `scripts/supabase-schema.sql` requires `congruence_percent` and `accuracy_percent`; difficulty is sent as `easy/medium/hard/expert` but the table allows `accessible/standard/advanced/custom`; language is sent as `english/spanish/vietnamese` but the table allows `en/es/vi`.
- Nothing reads history back: `getPuzzleHistory` is never called; there is no stats screen.
- Login would not persist: the session is kept in `sessionStorage`.

**Proposal the user said "yes go ahead" to:**

1. Save each result locally. When "Check" is pressed, append a small record (date, grid size, colors, difficulty, language, correct/total, how far off) to a `colorFocusHistory` list in `localStorage`, capped at a few hundred entries.
2. Show simple stats. A small panel with puzzles completed, recent accuracy and a streak, read from that list.
3. Remove the login. Delete `auth.js`, the sign-in button and its styles, the Supabase schema file, the avatar check and its test, the auth UI strings, and the Supabase/CDN/Google entries in the Content Security Policy. Update the README, roadmap and architecture docs to match.
4. "Export / Import history" button that saves a JSON file, for backup and moving devices (user: "include the export/import button").

Stated trade-off: data lives in one browser on one device; clearing site data erases it, and iOS Safari can evict storage for sites left unused for a while. Accounts become worth it again only if cross-device sync or caregiver views are wanted later.

---
*Captured: 2026-11-29T15:05:10Z*
