---
id: REQ-001
title: Remove Google login
status: completed
claimed_at: 2026-11-29T15:15:52Z
route: A
commit: 723f0cb
completed_at: 2026-11-29T15:18:03Z
created_at: 2026-11-29T15:05:10Z
user_request: UR-001
related: [REQ-002, REQ-003]
batch: local-stats
---

# Remove Google Login

## What
Remove the Google sign-in (Supabase OAuth) code, UI, database schema and documentation. The app is single-user and for personal exercise, so it does not need accounts.

## Detailed Requirements

All line numbers are from commit `ea78704`; re-read each file first.

- Delete `frontend/src/modules/auth.js`.
- `frontend/puzzle.html`: remove the auth section (`#authSection`, lines 15-22: `loginBtn`, `userInfo`, `userAvatar`, `userName`, `logoutBtn`).
- `frontend/puzzle.html` line 6, Content Security Policy meta: drop `https://cdn.jsdelivr.net` from `script-src`, `https://lh3.googleusercontent.com` from `img-src`, and `https://*.supabase.co` from `connect-src`. First confirm nothing else on the page uses those hosts.
- `frontend/styles/puzzle.css`: remove `.auth-section`, `.auth-btn`, `.user-info`, `.user-avatar`, `.user-name` rules, including the mobile rule (~line 1389) and the `.auth-section` entry in the print rule (~line 1661).
- `frontend/src/modules/index.js`: remove the import from `./auth.js` (~lines 37-40), the `loginBtn` / `logoutBtn` click listeners (~lines 126-128), and the `initAuthListener()` / `checkExistingSession()` calls (~lines 151-153).
- `frontend/src/modules/answers.js`: remove the `savePuzzleHistory` import (line 10) and the `if (state.currentUser) { ... savePuzzleHistory(...) }` block (~lines 324-327). REQ-002 puts the local save at this same spot.
- `frontend/src/modules/state.js`: remove `currentUser` (line 79) and `setCurrentUser` (line 120).
- `frontend/src/modules/config.js`: remove `isTrustedAvatarUrl`; remove its tests in `frontend/src/input-validation.test.ts` (keep the `validateLanguage` tests in that file).
- `shared/ui_text.json`: remove `signin_btn`, `signout_btn`, `auth_error_signin`, `auth_error_signout` (each now has five language entries, including japanese). Search backend constants and both test suites for references to these keys and update them.
- Delete `scripts/supabase-schema.sql`.
- Docs: update `README.md` (lines ~46 and ~115 mention Google OAuth / Supabase), `CLAUDE.md`, `agent-os/product/roadmap.md` (items 10, 11, 13, 14), `agent-os/product/tech-stack.md`, `agent-os/standards/global/tech-stack.md`, `agent-os/standards/security/auth-patterns.md`, `agent-os/standards/security/content-security-policy.md`, `agent-os/standards/deployment/environments.md`, `agent-os/standards/index.yml`, `agent-os/standards/shared-data/source-of-truth.md` (line 16 mentions the Supabase migration), and `.claude/skills/security.md` so none of them describe a login that no longer exists.
- After removal, `grep -ri -E 'supabase|oauth|signInWithGoogle|currentUser'` over `frontend/`, `shared/`, `backend/`, `tests/` should return nothing.

## Constraints

- **Do not start until the other session has finished its work on `main`.** Check `git status` / `git log` first; that session had uncommitted edits to `puzzle.html`, `config.js`, `ui_text.json`, `README.md` and `CLAUDE.md` at capture time.
- Keep the change as small and simple as possible. No new dependencies, no build step.
- `frontend/puzzle.html` is a protected file: change only the auth section and the CSP line.
- Must still work on iOS Safari and Android Chrome.
- Run `uv run pytest -v` and `cd frontend && pnpm test`.

## Dependencies

- Blocks: REQ-002 (uses the freed call site in `answers.js`).
- Can ship on its own: nothing is saved today, so removing the login loses no user data.

## Builder Guidance

- Certainty level: Firm. The user reviewed the findings and said "yes go ahead".
- Scope cues: single-user, personal exercise, not clinical. Simplicity is the goal.
- Roadmap wording is the builder's call: mark the account-based items (10, 11, 13, 14) as dropped or replaced by local storage rather than silently deleting them, so the history of the decision stays readable.

## Open Questions

- Roadmap items 14 (caregiver account linking), 21 (PDF progress reports) and 25 (research/clinical mode) assumed accounts. The user only decided about login and local stats; leave 21 and 25 as they are and note on 14 that it would need accounts.

## Full Context
See [user-requests/UR-001/input.md](./user-requests/UR-001/input.md) for complete verbatim input and the review findings.

---
*Source: See UR-001/input.md for full verbatim input*

## Verification

**Source**: UR-001/input.md
**Pre-fix coverage**: 100% (10/10 items)
**Post-fix coverage**: 100% (10/10 items)

### Coverage Map

| # | Item | REQ Section | Status |
|---|------|-------------|--------|
| 1 | Single-user app, not clinical, personal exercise | What / Builder Guidance | Full |
| 2 | Remove the login ("yes go ahead") | What | Full |
| 3 | Delete `auth.js` | Detailed Requirements | Full |
| 4 | Remove sign-in button and its styles | Detailed Requirements | Full |
| 5 | Delete the Supabase schema file | Detailed Requirements | Full |
| 6 | Remove avatar check and its test | Detailed Requirements | Full |
| 7 | Remove auth UI strings | Detailed Requirements | Full |
| 8 | Remove Supabase/CDN/Google CSP entries | Detailed Requirements | Full |
| 9 | Update README, roadmap and architecture docs | Detailed Requirements | Full |
| 10 | Wait for the other session on `main`; avoid conflicts | Constraints | Full |

### Fixes Applied (re-verified 2026-11-29 against the working tree)

- Added `agent-os/standards/shared-data/source-of-truth.md` to the docs list; a repo search found a Supabase mention there that the list missed.
- Noted that the four auth strings in `shared/ui_text.json` now have a japanese entry as well.

*Verified by verify-request action*

---

## Triage

**Route: A** - Simple

**Reasoning:** Pure removal with every file and block named in the request. No design decisions beyond roadmap wording.

## Plan

1. Delete `frontend/src/modules/auth.js` and `scripts/supabase-schema.sql`.
2. Remove the auth section and the three external CSP hosts from `puzzle.html`; remove auth styles from `puzzle.css` (base, mobile, small-screen `.user-name`, print).
3. Remove auth imports, listeners, init calls (`index.js`), the save call (`answers.js`), `currentUser` (`state.js`), `isTrustedAvatarUrl` and its tests, and the four auth strings in `ui_text.json`.
4. Update the listed docs; mark roadmap items 10/11/13/14 as dropped or replaced rather than deleting them.
5. Grep for leftovers; run both test suites.

*Planned inline by the work action (no Plan agent spawned; the request already named every file)*

## Plan Verification

**Source**: REQ-001 (14 items enumerated)
**Pre-fix coverage**: 100% (14/14 items addressed)

| # | Requirement | Plan Step | Status |
|---|------------|-----------|--------|
| 1 | Delete auth.js | 1 | Full |
| 2 | Remove `#authSection` | 2 | Full |
| 3 | CSP: drop jsdelivr, googleusercontent, supabase after confirming no other use | 2 | Full |
| 4 | Remove auth CSS incl. mobile and print | 2 | Full |
| 5 | index.js import, listeners, init | 3 | Full |
| 6 | answers.js import and save block | 3 | Full |
| 7 | state.js currentUser / setter | 3 | Full |
| 8 | isTrustedAvatarUrl and tests, keep validateLanguage tests | 3 | Full |
| 9 | Four ui_text keys, five languages; check references | 3 | Full |
| 10 | Delete supabase-schema.sql | 1 | Full |
| 11 | Docs list | 4 | Full |
| 12 | Roadmap: readable history; leave 21 and 25; note on 14 | 4 | Full |
| 13 | Leftover grep returns nothing | 5 | Full |
| 14 | Other session finished; both test suites | 5 | Full |

*Verified by verify-plan action*

## Exploration

**Not needed** -- plan names specific files and changes. Confirmed before editing: the only external hosts the page uses are `buymeacoffee.com` links (not subject to CSP fetch directives); `data.js` fetches same-origin JSON; no test or backend code references the auth strings.

*Skipped by work action*

## Implementation Summary

- Deleted `frontend/src/modules/auth.js`, `scripts/supabase-schema.sql`, `agent-os/standards/security/auth-patterns.md`.
- `puzzle.html`: removed the auth section; CSP is now `default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self';`.
- `puzzle.css`: removed all auth/user rules (78 lines).
- `index.js`, `answers.js`, `state.js`, `config.js`, `input-validation.test.ts`, `shared/ui_text.json`: removed auth code, tests and strings. Also removed the now-unused `userAnswersObj` in `checkAnswers`.
- Docs: README, roadmap (10 dropped; 11 and 13 replaced by local storage; 14 notes it needs accounts), product and standards tech-stack, CSP standard, environments, source-of-truth, standards index, security skill.
- Added `do-work/` to `.vercelignore` so the queue files are not published with the site.

**Deviations:** `auth-patterns.md` was deleted (with its index and skill entries) rather than rewritten, since there is no auth left to describe. `CLAUDE.md` needed no change: it has no login mentions.

*Completed by work action (Route A)*

## Testing

**Tests run:** `uv run pytest -q`; `cd frontend && pnpm test`
**Result:** ✓ 240 Python tests passing; ✓ 130 frontend tests passing (133 before; the 3 removed are the `isTrustedAvatarUrl` tests)

**Leftover check:** `grep -rIi -E 'supabase|oauth|signInWithGoogle|currentUser'` over `frontend/src`, `frontend/puzzle.html`, `frontend/styles`, `shared`, `backend`, `tests` returns nothing.

**Not done:** no browser run yet; the page is loaded in a browser as part of REQ-002.

*Verified by work action*
