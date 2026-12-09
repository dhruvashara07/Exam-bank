# AS & A Level Physics 9702 (pipeline track, started 2026-12-08)

Status: PDFs stored: 1753 of 1758 files in Releases (raw-9702-<year>, raw/manifest.json); the 'Upload batch' run hit
GitHub's rate limit once (raw_store.py now retries) and finished on rerun. Sections 1-2 are facts found on 2026-12-08;
section 3 is the first chat's job (analysis); nothing built yet.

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
