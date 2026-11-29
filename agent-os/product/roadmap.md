# Product Roadmap

## Phase 1: MVP - Core Puzzle Experience

1. [x] Color Token System — Implement the 8 canonical color tokens (BLUE, ORANGE, PURPLE, BLACK, CYAN, AMBER, MAGENTA, GRAY) with DARK, BASE, and BRIGHT variants, ensuring all colors are distinguishable for common forms of color blindness. `S`

2. [x] Puzzle Grid Generator — Build the core algorithm that generates 8x8 word jungle grids with color words rendered in different ink colors, creating Stroop interference patterns. `M`

3. [x] Stroop Interference Optimization — Post-shuffle optimization that swaps cell positions to maximize adjacent interference pairs (where a tile's word matches a neighbor's ink color), increasing cognitive challenge without changing color distribution. `S`

4. [x] Answer Key Generation — Automatically calculate and store the correct count for each ink color in a generated puzzle, providing immediate verification capability. `S`

5. [x] Difficulty Tier Configuration — Implement three difficulty tiers (Accessible/Recovery, Standard, Advanced) with configurable parameters for grid size, color count, and interference level. `S`

6. [x] Puzzle Display UI — Create the main puzzle interface with large sans-serif fonts, clear grid layout, and the color counting task instructions prominently displayed. `M`

7. [x] Answer Submission Interface — Build the UI for users to enter their color counts and receive immediate feedback on accuracy against the answer key. `S`

8. [x] Adjustable Grid Spacing — Add user controls for grid density and spacing to accommodate various visual and motor abilities. `S`

9. [x] Chinese Character Labels — Add single-character Chinese labels as an alternative identifier for each color token, supporting users who may benefit from dual-coding. `XS`

10. [-] Basic User Authentication — Dropped (2026-11-29). ColorFocus is a single-user personal exercise app; the Google sign-in was never configured and saved nothing, so it was removed. Was: implement simple user accounts to enable puzzle history and progress tracking across sessions. `M`

11. [x] Puzzle History Storage — Replaced by local storage: save each checked puzzle (timestamp, settings, accuracy) in the browser's `localStorage`, no account needed. `S`

## Phase 2: Scoring and Caregiver Features

12. [ ] Scoring Metrics Calculation — Calculate and store detailed metrics including accuracy percentage, completion time, error distribution by color, and Stroop interference patterns. `M`

13. [x] User Progress Dashboard — Replaced by a small local stats panel (puzzles completed, recent accuracy, streak) read from the locally saved history. Was: a personal dashboard with accuracy trends and completion times over configurable periods. `M`

14. [ ] Caregiver Account Linking — Enable caregiver accounts to be linked to user accounts with appropriate permissions for viewing progress data. Would need user accounts, which were dropped (see item 10). `S`

15. [ ] Caregiver Dashboard — Build a dedicated dashboard for caregivers showing linked users' activity summaries, engagement patterns, and performance trends. `M`

16. [ ] Weekly Summary Generation — Automatically generate weekly summaries highlighting practice frequency, accuracy changes, completion time trends, and areas of difficulty. `M`

17. [ ] Trend Visualization Charts — Implement line and bar charts showing performance metrics over time, with filtering by date range and difficulty tier. `M`

18. [ ] Error Pattern Analysis — Analyze and display which color combinations cause the most errors for each user, identifying specific Stroop interference challenges. `S`

## Phase 3: Export and Advanced Features

19. [ ] Printable Puzzle Layout — Generate print-optimized puzzle layouts with proper margins, clear typography, and space for written answers. `S`

20. [ ] PDF Export for Puzzles — Enable users to download individual puzzles or puzzle sets as PDF files for offline practice. `M`

21. [ ] PDF Progress Reports — Generate professional PDF reports summarizing user progress, suitable for sharing with healthcare providers or family members. `M`

22. [ ] Batch Puzzle Generation — Allow generation of multiple puzzles at once for users who want to prepare a week of exercises or print a workbook. `S`

23. [ ] Custom Difficulty Configuration — Enable advanced users or clinicians to customize specific puzzle parameters beyond the three preset tiers. `S`

24. [ ] Session-Based Practice Mode — Implement timed practice sessions with multiple puzzles and aggregate scoring for structured cognitive exercise. `M`

25. [ ] Research/Clinical Mode — Add optional detailed data export capabilities for occupational therapists or researchers tracking patient progress with granular metrics. `L`

26. [ ] Expanded Puzzle Types — Introduce additional Stroop-variant puzzles such as directional interference or numeric Stroop to provide variety while maintaining the core cognitive training focus. `L`

> Notes
> - Order reflects technical dependencies and incremental value delivery
> - Phase 1 delivers a complete, accessible puzzle experience
> - Phase 2 adds engagement and monitoring features for sustained use
> - Phase 3 extends utility for clinical and offline contexts
> - Each item represents a complete, testable feature spanning frontend and backend as needed
