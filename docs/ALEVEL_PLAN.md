# AS & A Level Physics 9702 (pipeline track, started 2026-12-08)

Status (2026-12-09): analysis done (3b), refactor + shared rules (4, freeze proven), decisions D1-D4 (7). Pilot A0 built:
58/58 exact totals after pass 2 (runs 48260611344, 48264254644), fixes ERROR_PATTERNS 461-467 / 472-473, known 468-471 / 474;
round 64 closed (10 wrong -> fixes 475-479), 56 of 58 approved. 2026-12-09 (chat 2): 2005-ON 03 / 2009-ON 31 fixed (481, old
practical-test MS reader for all 2002-2006 papers 3 / 5); A1 built (95/95 exact, fixes 482-485, known 486); 2026-12-10: round 65 (9 wrong -> 487-490),
A1 approved 88/95, round 66 open. 2026-12-11: round 66 (4 wrong -> 492-494: every grid centred, small sign pictures
re-wrap, tick table closed); A0 58/58 and A1 91/95 approved (4 MCQ papers held for 486). 2026-12-11 (chat 3): 486 / 491 fixed, A1 95/95; A2 built
(117/117 exact), round 67 open. 2026-12-13/14: rounds 67 (7 wrong) + 68 (2 wrong) -> fixes 501-509, A2 117/117 approved.
2026-12-14 (chat 4): A3 built (100/100 exact, fixes 510-512, known 513-515); round 69 (4 'wrong': 1 fix 516, brackets kept,
1 question) -> A3 100/100 approved.
2026-12-15/16: A4 (112) approved after rounds 70-73. 2026-12-17: A5a (102) approved (round 74); A5b (68) built, fixed
(605-626), round 75 (11 wrong -> 627-633), A5b approved. NEXT: A6 2007-2009.

## 1. What was uploaded (count from the branch, 2026-12-08)
- 725 qp, 710 ms, 101 ci + 112 ir (practical instructions: never processed), 52 er, 50 gt, 1 in.
- Sessions: s02-s26, w02-w25, m16-m26 (m = Feb/Mar, India). Not there: **m23** (whole session), w26 (not sat yet).
- Paper numbers by era (variants in brackets):
  - 2002-2008: papers 1-6 (one digit: 1 MCQ, 2 AS structured, 3 AS practical, 4 A2 structured, 5 A2 practical,
    6 options). 2003-2004: one combined ms per session (`ms_1+2+3+4+5+6`, `ms.pdf` -> old_papers.py split, as 0620).
  - 2009: s09 1, 2, 31, 32, 4, 5; w09 two variants (11, 12, 21, 22, 31-34, 41, 42, 51, 52) + odd `qp_et_33/34`.
  - 2010-2026: 11-13 MCQ, 21-23 AS structured, 31-36 AS practical (Advanced Practical Skills), 41-43 A2 structured,
    51-53 Planning, Analysis and Evaluation. s26 adds variants 14, 24, 37, 38, 44, 54.
- Gaps, checked 2026-12-09 against raw/manifest.json (every session, qp vs ms): fetched by the 'Fetch papers'
  Action (pipeline/fetch_papers.py, papacambridge) and copied into Dhruv's folder Desktop/A & AS/Phy 9702: the whole
  m23 session (13 files, folder 2023-march) and s05 qp_1-6 + ms_1/3/5 (folder 2005-jun). Not on any mirror tried
  (papacambridge, xtremepapers, gceguide, bestexamhelp): s02 ms_1 and w02 ms_1 (MCQ keys of 2002: those two MCQ papers
  get no answer key unless Dhruv finds them) and s26 ms_21. w26 not sat yet. Combined ms in 2003-2004 (fine).
  `9702_w09_ir_et_33/34`, `9702_w09_qp_et_33/34` ('et' versions of w09 papers 33/34: look at them in the analysis; ir are
  never processed). The branch stays until those are decided.

## 2. Different from IGCSE (known before the analysis)
- **Level**: Cambridge International AS & A Level, not IGCSE. 'cambridge-igcse' is written into 11 pipeline files
  (paths.py, extract.py `'exam': 'IGCSE'`, audit, checks, ms_align, ms_overlap, ms_sweep, ms_rebuild, cloudinary_admin
  ...): add `'board_exam': 'cambridge-as-a-level', 'exam': 'AS & A Level'` to subjects.py and read it everywhere, so
  9702 lands in bank/cambridge-as-a-level/9702-physics/ (IGCSE paths byte-identical). Do this FIRST, before any build.
  Ask Dhruv how the site should name the level (e.g. 'AS & A Level') and whether AS and A2 papers are one course.
- **Data and formulae page** at the start of papers 1, 2, 4 (like the 0620 periodic table / 0607 formula list): one
  `paper.data_sheet`, never a question (reuse the chemistry P4 mechanism).
- **MCQ 40 questions** (paper 1) like 0625 papers 1/2; keys from ms_1x.
- **Practical papers 3x**: long tables, graph grids, apparatus diagrams; `ci` / `ir` never processed.
- **Paper 5x**: planning (a whole-page answer space) + data analysis (table + graph + uncertainties).
- **Old paper 6 (2002-2008 options)**: astrophysics / medical / telecommunications etc.: decide with Dhruv.
- **Syllabus eras**: the topics track will need 9702 syllabi later (same method as docs/TOPICS_PLAN.md).

## 3. First chat: analysis before any batch (do it in this order)
1. Fetch one session per layout family (e.g. s05/w05, s09, w14, s19, s24, s26 incl. new variants) and look at every
   paper type and its ms: cover, numbering, data page, MCQ layout, tables, graph grids, answer lines, section A/B,
   ms table styles, scanned or not.
2. Read the lessons of 0607 and 0620 (MATHS_PLAN, CHEM_PLAN 3-4 and 14-18, ERROR_PATTERNS 277+, MS_TABLE_RULES) and
   list which **gated** rules should become shared physics-path rules for 9702 (candidates below), decided by the
   look in step 1, gated `is_alevel_physics` - 0625 / 0607 / 0620 must not move (golden 0, ms_rebuild baselines).
3. Write sections 4 (pipeline changes table, like CHEM_PLAN 4), 5 (pilot sessions), 6 (decisions for Dhruv, asked with
   options) here. Then the pilot batch A0 with the full cycle (START_HERE section 2).

Candidate upgrades from 0607 / 0620 to consider at once (not after the pilot):
- data / formula page kept once per paper (0620 P4, 0607 formula list);
- page shift for pages printed off-centre, footer patterns, stray marks (0620 C8 `page_shift`, page_bounds);
- drawn arrows / Type 3 glyph spans drawn as pictures, hairline strokes at 0.5 (0620 C8);
- table frames cut between parts: open edges, the row rule kept with the part above (0620 C8 round 63);
- mark-scheme columns matched on printed positions; `max n` codes; MS_SPLIT / MS_RELABEL for printer slips (0620);
- graph grid on the page after the last part moved to the part that says 'on the grid' (0620 C8);
- scanned mark schemes: no MS, like physics (Dhruv, C8);
- maths text as LaTeX (0607) for equations in 9702 answers? (decision for Dhruv: physics 0625 kept Unicode runs);
- old one-digit papers and combined mark schemes (old_papers.py with a syllabus argument, 0620 P6);
- tools with a syllabus written in (reasons.py, ms_rebuild.py, claude_check.py, fig_blast.py): SYL=9702.

## 3b. What the look found (2026-12-09; one session per family: 2003-MJ, 2005-ON, 2009-ON, 2014-ON, 2015-2018 MS, 2019-MJ, 2024-MJ, 2026-MJ)
- Same Cambridge physics house style as 0625 (options A-D, 'Fig. 1.1', B1/C1/M1/A1 codes, [n] marks, answer lines, graph
  grids): a local build of 2005-ON 02, 2009-ON 41, 2019-MJ 21, 2026-MJ 14 on the PHYSICS path gave exact totals, 0 flags.
- **Data / Formulae**: page 2 'Data' + page 3 'Formulae' (to 2022), one page 'Data' + 'Formulae' (2023+) in papers 1, 2, 4
  and old 6 -> `paper.data_sheet` (kinds data / formulae / data_formulae).
- **Covers**: totals printed only from ~2020; before, the MS cover says 'maximum raw mark N' (all years) -> read it.
  Totals: 1 = 40, 2 = 60, 3 = 40 (2002-2006 practical test 25), 4 = 100 (2002-2006 A2 core 60), 5 = 30, old 6 = 40.
- **Paper types by era**: 2002-2006 one-digit 1 MCQ, 2 AS structured, 3 practical test, 4 A2 structured (core), 5 practical
  test, 6 Options (answer TWO of five: astrophysics, fluids, medical, environmental, telecommunications; printed sum 100,
  max 40). 2007-2008 the new syllabus with one-digit files: 31/32 Advanced Practical Skills, 4 A2 (100), 5 Planning.
  2009-2014 paper 4 has Section A / Section B. Practical papers to 2009 print no [n] marks (examiner boxes only).
- **Margins**: 'For Examiner's Use' column on the right to ~2010 (as 0620 C5-C8 / old 0625).
- **Scanned**: question papers 2003-MJ 02 and 06, 2003-ON 02 (pictures, no text); mark schemes 2002-MJ 02-06, 2002-ON 02-06.
- **Mark schemes**: 2002-2016 portrait text ('Page n | Mark Scheme | Syllabus | Paper' box, codes + [n]); 2017-2025 landscape
  table Question | Answer | Marks (paper 5: D1..D10 'max' list in a code column, 'Additional detail ... 6'); 2026 four columns
  with Guidance + annotation / tick tables. MCQ keys: two-column key table (old) / Question | Answer | Marks (new).
- 2026 qp use the 'AllAndNone2' answer-dot font (as 0625 2026: handled). No BEL / control codes to clean (0620 rule 357 not needed).
- `9702_w09_qp_et_33/34`: the four files the filer left in inbox/ (branch store-as-phy: 'et' versions of 33/34, not filed,
  not needed - 33 and 34 themselves are filed). Branch can go once Dhruv agrees.

## 4. Pipeline changes (all gated; 0625 / 0607 / 0620 output byte-identical)
| # | Change | Gate | Safety proof (2026-12-09) |
| --- | --- | --- | --- |
| A1 | IGCSE-path refactor: `subjects.board_exam / exam / store_root`; paths.paper_dir, extract meta 'exam', audit, ms_align, ms_overlap, ms_sweep, year_audit, ms_rebuild read it (`store/*/<syl>-*`) | 9702 entry only | IGCSE strings identical; old vs new local build of 0625 2019-MJ 21, 0620 2024-MJ 41, 0607 2024-MJ 41: 0 file diffs |
| A2 | 9702 paper types / totals / `level` (AS, A Level) in meta (`subjects.alevel_paper_type`, ALEVEL_TOTAL) | is_alevel | new keys only for 9702 |
| A3 | Data + Formulae pages kept once (`extract.data_page_kind`, rule `data_sheet`) | rule | chemistry branch unchanged |
| A4 | Shared chemistry rules BY NAME (`subjects.rule(syl, name)`, chemistry = all): `ms_max_mark` (MS 'maximum raw mark'), `ms_labels` (label typos 342/378/413/351), `ms_no_header` (table on a page without / with a low header 287/313/426), `ms_guidance_frame` (empty Guidance cell 282/351), `ms_max_n` ('max 2 [2]' 434), `ms_map_all` (ms_map.json label slips in every year), `ms_marksum` (pass-1 Marks-sum hint 295) | rule | chemistry: rule() == is_chem; 0625 / 0607: False as before |
| A5 | Bare-key physics slips (SCAN_TOTALS / SCAN_QMARKS / MS_RELABEL '2003ON_03') read only for 0625 (was 'not chemistry': 9702 2003 ON would have taken physics' slips) | is_physics | maths has no pre-2014 papers: same |
| A6 | Not adopted (chemistry-only): structures, atoms, dot-and-cross, Cl kerning, BEL / control codes, periodic table, end-atom MCQ split. Adopt WHEN a 9702 batch shows the class: old-layout class 457 (< 2009 romans in tables, sub-totals), 459/460 (< 2005 examiner-column rule, symbol-font arrows), page_shift (C8) - for batch A-old (2002-2008). | - | - |
| A7 | Equations: Unicode runs as 0625 (no LaTeX) unless D4 says otherwise | - | - |
Freeze before every push: golden 0; nothing under cambridge-igcse in `git status`; a shared-code change -> old vs new local
build of one 0625 / 0620 / 0607 paper = 0 diffs.
Selectors `9702/2019-MJ/21`, ids `9702_2019MJ_21`, `SYL=9702` for session tools, bank/store under cambridge-as-a-level/9702-physics.

## 5. Pilot A0 (4 sessions, 58 papers, two-pass flow, one review round)
| Session | Why |
| --- | --- |
| 2005-ON | old syllabus: one-digit papers 1-6, practical tests without [n], Options paper 6, portrait text MS |
| 2009-ON | first variants, examiner column, paper 4 Section A/B, Planning paper 5, portrait MS with boxes |
| 2019-MJ | 3-column table MS (2017-2025), formula page 3, paper 5 D-code lists |
| 2026-MJ | newest: one Data+Formulae page, 4-column MS with Guidance, new variants 14 / 24 / 37 / 38 / 44 / 54 (no ms_21) |
Then batches of ~3 years newest first (like chemistry): A1 2024-FM..2026-FM, A2 2021-2023, A3 2018-2020, A4 2015-2017,
A5 2010-2014 (split), A6 2007-2009, A7 2002-2006 (scans, Options) - sizes ~60-70 papers each (9702 sessions are big: 17-23).

## 6. Decisions for Dhruv (asked 2026-12-09; answers in section 7)
- D1 site level: one course 'AS & A Level' with each paper tagged AS / A Level (recommended) / two courses.
- D2 old paper 6 Options (2002-2006): build with the option name on each question (recommended) / leave out.
- D3 the 3 scanned question papers (2003-MJ 02, 06; 2003-ON 02): leave out (recommended) / whole pages as pictures.
- D4 equations: Unicode like 0625 (recommended) / LaTeX.
- Missing (not on any mirror): 2002 MJ + ON ms_1 (MCQ keys) -> those two MCQ papers without answers unless found; 2026 MJ ms_21.

## 7. Decisions (Dhruv, 2026-12-09)
| # | Decision |
| --- | --- |
| D1 | ONE course '9702 Physics', divided by paper code (paper 1, paper 2 ...) with boxes 'AS' (papers 1-3) and 'A Level' (4-6) on the site. Nothing to decide in the pipeline now: every paper carries paper code + `level` (AS / A Level). |
| D2 | Old Paper 6 Options (2002-2006): BUILD, each question tagged with its option (astrophysics, fluids, medical, environmental, telecommunications). |
| D3 | Scanned question papers 2003-MJ 02 / 06, 2003-ON 02: LEFT OUT (listed as missing). Scanned MS 2002: no MS (as chemistry C8). |
| D4 | Editable text: Unicode like 0625, LaTeX ONLY where Unicode cannot show it (stacked fractions, roots, matrices) - like chemistry D1: a check flags those parts. |

## 8. THE target for every mark scheme (Dhruv 2026-12-16, after rounds 70-73 - read before every batch)
"Our MS has its own layout. We take the DATA from the original MS (text, marks, formulas, values, pictures) and put it in
OUR table the proper way." The printed page is the source of content, never of layout:
- Layout = ours (the approved 2017-19 look): Q | Answer | Marks, one marking point per sub-row, mark beside its first line,
  headings as bold sub-rows, full 11 pt text using the WHOLE Answer cell width.
- Never copy the printed line breaks, column widths, font sizes or gaps. For each printed line ask: does it continue the
  sentence (join it to the line above) or start a new point / sentence / formula (own line)? Is this empty space needed?
- Never squeeze or scale: a long formula, a list of graph options or a wide line takes extra lines (break only between whole
  blocks or before a top-level '='); an equation is never broken in the middle, glued words and operator runs stay together.
- Printed tables inside an answer: a planning 'Mark | Expected Answer | Guidance' table becomes our rows; a limitations /
  improvements table becomes the whole cell at full size, cells re-wrapped; a values table stays a small table in our style.
- Pictures / drawings from the original (fraction bars, brackets, roots, figures) are carried over and drawn whole and
  readable (no clipped bracket pieces, no glyph that changes meaning - I vs l vs 1, pi vs E spacing).
- Check: render EVERY distinct practical / planning MS of the batch (ms_compare --zoom, left half, 3/4) before a round and
  after every change, and diff the data of every changed file. Rules: ERROR_PATTERNS 517-563, MS_TABLE_RULES (9702 lines).
