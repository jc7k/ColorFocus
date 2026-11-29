# Spec: Mirror Tracing Workbook

## Goal
A printable, landscape workbook of two-hand mirror tracing paths for stroke survivors with
weakness in one hand. Both hands trace mirror-image paths at the same time, so the stronger
hand can help guide the weaker one. Progress is very gradual so the reader meets success, not frustration.

Design constraints: the reader may be early in recovery and tire quickly; can grasp but has little
finger dexterity (so finger tracing must count as success); first language Vietnamese, also reads English.

## Scope
- New CLI command: `workbook-trace --languages vietnamese,english --name ... --steps N --start N -o out.pdf`
- New module `backend/app/services/tracing.py`, reusing CSS and helpers from `workbook.py`
- Languages: Vietnamese and English only for now (health-related text; Vietnamese needs native-speaker check)

## Pages
1. Cover (one column per language): why this helps, how to do it, what success means, one-line note
   (home exercise, ask your therapist, stop if anything hurts)
2. Practice pages, in the first language: header band with page number and step stars,
   an encouraging message, the mirrored path pair, "How did it feel?" faces. Nothing else.
3. Log page: date / page / notes, plus a short helper note (watch the left side; keep sessions short)

## Success on a page
Both hands reach the star. Leaving the path is normal and fine. A finger counts as well as a marker.

## Progression (one change per step, each step printed twice)
| Step | Path | Size | Path width |
|---|---|---|---|
| 1 | Straight line, top to bottom | Long | Very wide |
| 2 | Straight line, center outward | Long | Very wide |
| 3 | Gentle diagonal | Long | Very wide |
| 4 | One big gentle curve | Long | Very wide |
| 5 | One big gentle curve | Long | Wide |
| 6 | Slow wave (2 bumps) | Long | Wide |
| 7 | Big circle | Large | Wide |
| 8 | Big circle | Large | Medium |
| 9 | Wide zigzag | Large | Medium |
| 10 | Wave (3 bumps) | Large | Medium |
| 11 | Wave (3 bumps) | Medium | Medium |
| 12 | Smaller circle | Medium | Medium |

(Steps 8 and 10 were added during building: the first draft changed two things at once in three places.)

`--steps N` prints steps 1..N only; `--start N` begins at step N.

## Verification
- Tests: progression order (widths never grow), mirrored pairs, both languages, step limits
- Render a real PDF and visually check the pages
