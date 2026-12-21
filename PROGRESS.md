# Progress

Read this first in every session. Update it before ending a session.

## Two tracks (from 2026-12-08) - each chat edits only its own NEXT line
- TOPICS NEXT (topics track, docs/TOPICS_PLAN.md): pilot T0 redone with method v2 (TOPICS_PLAN 6: objective-level
  tags, question pictures, blind second pass, compare) - 384 parts final in topics/0625/<session>_<paper>.json.
  Level now from the paper (syllabus/0625/paper_levels.json, Dhruv 2026-12-14), pilot levels reset. Old vs current now
  from the change register (docs/SYLLABUS_CHANGES_0625.md, built 2026-12-14); missing booklets 2002-2010 / 2012-2015
  asked from Dhruv (verify, then extend the register). Dhruv 2026-12-15: content no longer written but implied by
  the current syllabus = current (syllabus/0625/changes/implied_current.json, 17 items; 2 pilot parts re-pointed).
  WAITING FOR DHRUV: check page T0b https://claude.ai/artifact/Pxih5gDxfcj5h4VB1hnWR3 (11 items: 1 topic rule,
  10 random). Next: db_list collection T0b, apply answers, write docs/TOPIC_RULES.md, update TOPIC_LESSONS accuracy,
  then batch T1 (E3 by year, newest first) with the same method.
- PIPELINE NEXT (pipeline track, docs/ALEVEL_PLAN.md): 2026-12-16 A4 = 9702 2015-MJ .. 2017-ON, 112 papers (no 2015 FM).
  Round 70: 4 ok / 11 wrong (527-530). Round 71: 6 ok / 10 wrong -> 'like 2017-19' decisions, classes 531-554 (ERROR_PATTERNS).
  Round 72 (closed, review/rounds/72.json): 11 ok / 7 wrong. Dhruv r72 = ONE main class: REFLOW, not the printed line breaks -
  answer text must use the whole Answer cell width (2015 MJ 51 q2, 2016 MJ 52 q2), take extra lines instead of squeezing /
  scaling a long formula (2015 MJ 52 2(e): no scale, wrap; its last bracket broken), method-of-analysis cells congested with
  overlapping fractions and a smaller font (2015 MJ 51 q1, 2016 MJ 52 q1; also no empty gap between its last 2 lines); plus
  '1/I' unreadable in question AND MS (2015 ON 51 q2 - check the question picture / LaTeX too), 'pi' too close to 'E' in
  2016 MJ 51 q2 first MS cell (check the formula spacing; answer Dhruv's 'do we use LaTeX' question: MS formulas are PDF text
  laid out by ms_layout, question pictures by alevel_tex).
  2026-12-16: r72 fixed as ONE class for papers 3 / 5 (ERROR_PATTERNS 555-562): fill reflow to the whole Answer cell, formulas /
  graph lists flow onto extra lines (never scaled), operator / glued runs never split, 10 pt lines at 11 pt, gaps closed, tall
  brackets whole, Verdana I serif (key 'gi', 9702 2010-17, question + MS), Greek letters clear. All 62 distinct 2015-16
  practical / planning MS re-rendered after every change (+ data-level diffs). Golden 0, freeze 0 (0625/0620/0607 old vs new
  identical). Pushed 4cd16eee5; GitHub rebuild of all 8 A4 sessions (run 49755919529) = local (only checked_at stamps differ).
  Round 73 (13 items: the 7 + 6 calibration) on the shared page https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  2026-12-16: round 73 closed (12 ok, 1 wrong: 2015 MJ 51 2(d)(ii) '1/2' drawn twice + long bar shortened -> 563, 4 planning q2
  rebuilt locally = run.py). A4 APPROVED (112 papers). Dhruv's target for every batch written as ALEVEL_PLAN section 8.
  A5a (9702 2012-MJ .. 2014-ON, 102 papers): GitHub pass 1 run 49765840869 (12.8 min, 174 reasons, 0 'No module').
  All 86 distinct practical / planning MS rendered against ALEVEL_PLAN 8 BEFORE the reasons: classes 564-573 fixed (marks
  column lost in every practical q1, table cells moved, letter column, '4 max.', points ending with their mark, justified gaps,
  operator clearance, P1/M3 codes, values tables, double gap close). Golden 0, freeze 0. Rendered r30 (/tmp, not kept):
  pairs p00-p05 + every changed one looked at; p06-p42 NOT yet looked at one by one after the last changes.
  2026-12-17 (chat 7): all 86 rendered again and read one by one (r31-r35, every change re-rendered, token / marks diff of every
  changed file): classes 574-598 (re-encoded symbols Y/[/R/#, torn 2012 formulas, root as brace, Uncertainties working by
  its U code, limitations relayout, 6 wrong Marks totals 12/16/21/0 of 20/15, a planning q1 that fell to the printed copy,
  'Space for working' in 362 MCQ questions). All 174 reasons resolved (142 passed, 30 fixed, 2 known; 0 open). Golden 0,
  freeze 0 (0620 2012-ON + 0607 2024-MJ ms_rebuild old = new). A4 effect: 33 approved 2015-16 practical / planning MS re-wrap
  (no text / mark change) -> re-show + re-approve. Local builds discarded (copy /tmp/local_store) for pass 2.
  Pass 2 (run 49989024714, 12.5 min): GitHub = local build byte for byte (2012-16); 0 open (151 passed, 27 verified, 2 known);
  collateral all explained (359 MCQ = 598, MS = the classes). It also rebuilt approved 2009 ON and showed leaders back (599,
  fixed) and practical cut drift since A0 -> 2009 ON restored to its approved state (approvals back), handled with A6.
  Round 74 (20 items: 12 fixes, 3 approved A4 re-shows, 5 calibration) on https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  2026-12-17: round 74 closed (15 ok, 5 wrong incl. calibration 2013 ON 41 q8 'Section B'): fixed as 600-604 (Section B,
  limitations table edges, Greek letter scripts, tiny 1/2, |b| bars); blast 2010-16 read old vs new (50 q); all 86 re-rendered
  (r36), marks script 0 off in 2012-16 (2013 ON 53 q1 known). Golden 0, freeze 0. A5a APPROVED (102 papers). The 5 fixes and
  2016 MJ 23 q3 (approved A4, '½') go into the next round as rechecks.
  A5b (2010-2011, 68 papers): GitHub pass 1 run 49992189166 built; marks script showed 19 practical / planning Marks columns off.
  2026-12-17 (chat 8): all 58 distinct 2010-11 practical / planning MS rendered (left half 3/4) and read one by one, re-read after
  the fixes by a row-hash image diff (r1 -> r2) + data diffs; classes 605-626 (limitations heads '(4)' / '[4]' -> 8 marks, 12 lost
  '[1]' in 2010 ON 31/33, '(f)(i),(ii)' / '(i) Problems' / unlabelled tables (MS_SPLIT for 9702), 2011 MJ 52 q2 planning table
  that had fallen apart, torn numerators, '(Graph)' indent, subscript note gaps, planning '[E3]' working, values-table rules,
  |x| bars, theory 'B1' codes taken as side notes, 'max n' notes). All 121 reasons resolved (pass 1: 101 passed, 20 fixed;
  pass 2: 0 open). Marks script: every 2010-11 practical / planning Marks column = question total except 2011 MJ 35 q1/q2
  (the printed MS sums 18 / 19 of 20 - calibration). Blast 2012-16: 20 approved questions change (all read; 2 re-shown, rest
  improvements: fractions, 'max n', values-table rules) -> re-approve with A5b; other 9702 years: only 2009 ON 42 q9 ('max 2',
  goes with A6). Golden 0, freeze 0 (0607 2024-MJ, 0620 2012-ON, 0625 2019-MJ old vs new identical). Pushed 565d51d3d; pass 2
  run 50019032671 (14 min): GitHub = local byte for byte.
  Round 75 (22 items): 11 ok, 11 wrong -> classes 627-633 (Marks codes kept the printed font's width; '½' 1.3x in ALL years
  (Dhruv: yes); values tables one line per cell; note under limitations tables 11 pt; empty table tail; 2010 ON grids centred on
  what they draw; 2011 MJ 35 marks per the question paper and 2011 MJ 31/33/35 range signs filled in - Dhruv's choices, data in
  pipeline/alevel_ms_fix.json). Blast 2005-2026 read as old-vs-new diff sheets; marks sums exact; golden 0; freeze 0.
  A5b APPROVED (68) + 238 changed approved papers re-approved (2012-2026, 2005 ON). 2009 ON (4 papers changed) waits for A6.
  2026-12-18 (chat 9): A6 full cycle. All 42 distinct 2007-09 practical / planning MS rendered and read one by one (r1-r9, row-hash
  diffs, Marks-sum script each pass): pass 1 had them on the generic pre-2009 path (17 Marks columns off). The 2010-16 rules now
  start at 2007 (one gate change) + era classes 634-652 (ERROR_PATTERNS): heading indents, label repeats, marks column, cp1252,
  codes column off, limitations heads, '(i) & (ii)' rows, 'Question N' / shorthand summary dropped, 2007 MJ 01 q27-40 (question
  side), data fills (alevel_ms_fix.json: Delta, <, <=, 2009 ON 52 C3 mark). Theory blast 83 q read old vs new (improvements:
  bigger 1/2, Section B dropped, fractions, tables, Verdana I). Golden 0, freeze 0 (0625 2019-MJ 41, 0620 2012-ON 32, 0607
  2024-MJ 41 run.py old vs new identical). Pushed d64080c97; pass 2 run 50285666859 = local; all 122 reasons resolved (0 open).
  Round 76 (20 items) on https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  2026-12-19 (chat 10): round 76 = 9 ok / 11 wrong, fixed as classes 653-660 (ERROR_PATTERNS): examiner mark boxes, 'total'
  sentence word (10 approved 2010-12 questions restored + re-approved), headings to the top of their own row (Dhruv's choice),
  'Max 4 Max 4' row, planning-scheme tabs, '+ 4He' line join, blank control codes (whole lines as glyph pictures), 2007 ON 01
  q11 option split. All 42 practical / planning MS rendered again (r11-r13), marksum, golden 0, freeze 0. GitHub pass run
  50462905688 = local (A6 reasons: 0 open). APPROVED 26 A6 papers + 2009 ON 11/12/21/22/41/42 re-approved + 10 changed 2010-12
  re-approved. HELD (11): the papers of round 77's items (2007 ON 01/05/31, 2008 MJ 02/05/31, 2008 ON 05, 2009 MJ 32, 2009 ON 52)
  and the open 2009 MJ 31, 2009 ON 33. Round 77 = 7 ok / 4 wrong: approved 2007 ON 01/31, 2008 MJ 05, 2009 MJ 32, 2009 ON 52;
  fixed 661-664 (index collision, empty frame row, '(x' wrap, ½ size); round 78 = 2008 MJ 02/31, 2008 ON 05 (held until ok).
  Round 78: 2008 MJ 02/31 ok (approved); 2008 ON 05 2(d) bars -> 665, round 79 (1 item).
  2007 ON 05 held for the question-table work (Fig. 2.2 picture still carries mark boxes).
  2026-12-20 (chat 11): round 79 ok -> 2008 ON 05 approved. A6 classes for all years (ERROR_PATTERNS 666-670): question
  tables printed as 'Fig.' -> text tables (7 questions: 2007 MJ/ON 05, 2008 ON 05, 2009 MJ 05, 2016 ON 51/53, 2017 MJ 41);
  '½' at line size 2010-19 (211 approved q, nothing else changed); split fraction bars 2010+ (8 q, paths only); 2009 ON 33
  2(h) head and 2009 MJ 31 'Special case' fixed. Blast of all 9702 MS (226 files token-diffed), golden 0, freeze 0 (0607
  old = new code). GitHub run 50641901008 (A7 pass 1 + 29 changed sessions) caught collateral of the first 666 version
  (MCQ option tables) -> narrowed, rebuilt locally; it also revoked 10 approved practical papers (store drift: empty space
  after the last part trimmed - old code does the same). Round 80 (12 items) on https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  A7: pass 1 done (276 reasons, classes in ERROR_PATTERNS 'A7'), NOT resolved; practical-test MS 2003-06 need the 2007-16
  rules (experiment AL03, off) + era forms.
  Round 80: 10 ok -> 12 papers approved; Dhruv: '½' 1.3x in ALL years (664/667 undone, blast read); 2009 MJ 31 2(e) Q cell
  '2(e)(i) / & / 2(e)(ii)' (671). 2009 MJ 31 still held (re-show).
  2026-12-20 (chat 12): round 81 = 2 ok (2009 MJ 31 APPROVED), 1 wrong (2009 MJ 32 1(d) script '½' small -> 672, all years,
  39 q token-diffed). A7: practical tests 2003-06 on the 2007-16 rules (AL03 ON) + era forms 673, reader 674 (2005 MJ 05
  q2 scheme, 2003 MJ 05 'Measurements'), theory 675-676 (2004 ON 04 part totals, paper 6 'Option' headings, leader
  widths). All 23 practical schemes rendered and read (r1 -> r2), marksum: every practical Marks column = total. All
  276 reasons resolved (249 passed, 18 fixed, 9 known - ERROR_PATTERNS 'KNOWN (A7'). Golden 0, freeze 0 (0607 / 0620 /
  0625 old = new code). 2005 ON 03 / 05 (approved A0) changed -> approvals revoked, re-show in the round.
  Pass 2 (run 50659269084, 47 sessions, ~47 min): 0 not fixed, 8 new (planning codes / '(parent)' - passed), 61
  collateral = the A7 classes themselves (+ 2003 ON 01 q39 / 2006 ON 01 q11 option metadata, 2020-25 table rows and
  2023 ON 11 q14 / 2024 FM 12 q20 options as text: drift to the current code, read - correct). 0 open.
  Round 82 (17 items) on https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  2026-12-21: round 82 = 10 ok, 7 wrong -> 677-682 (± bar + char-by-char widths, question-side Greek size / subscripts /
  solid grids, '=' column + bracket gaps < 2007, planning code gap 2003-06, page-top code point = own row, (d)(iii) tail
  joins its cell). A7 practical + theory rebuilt: marksum all exact (2006 ON 03 prints none), theory 0 changed by the
  last fixes, golden 0, freeze old = new. Question-side fixes (store.py) need run.py -> pass 3 on the Action.
  Pass 3 (Action built 11 sessions; reasons pass run locally - the Action has no 'pass3' command, use 'pass2' again):
  review/claude/A7_pass3.md: 0 not fixed, 4 new (1% ink from 679, passed), 61 collateral = Greek letters in Symbol font
  now our sans (678, 55 q) + the r82 MS classes - read. Reasons: 261 passed, 18 verified, 9 known, 0 open.
  Round 83 (8 items: the 7 r82 fixes + 2009 ON 31 q1, approved paper changed by the '±' fix) on the review page.
  2026-12-21: round 83 = 8 ok, 0 wrong (closed). Approved 55 A7 papers + 2009 ON 31 again; 2003 ON 06 held (q6 [4]).
  Known A7 items fixed (683-686: page-foot '[4]', '(ii)1' items, Symbol '×' line, '(B1) – max 4)' note); run.py on all
  2002-06 papers 2-6: only 9 questions changed (all checked by render); approvals revoked for 2003 MJ 04, 2003 ON 04,
  2004 MJ 04, 2004 MJ 06, 2004 ON 06 (+ 2003 ON 06 held). 687: 'Option M' headings in 17 paper-6 questions (2002 MJ /
  ON, 2003 ON, 2004 ON, 2006 MJ 06 revoked). Golden 0, freeze identical. Round 84 (10 items) on the review page.
  2026-12-22: round 84 = 7 ok, 3 wrong (2003 ON 04 q4/q5 'redraw the figures', footer code; 2003 ON 06 q6 tiny
  Total, [4] cut) -> 688-690: the 7 blurry figures of 2003 ON 04 redrawn as vector (pipeline/alevel_redraw), Ω,
  footer, Total size. Dhruv: '[n]' on its own line stays as printed; 'redraw all 25 raster figures' - checked: only
  the 7 of 2003 ON 04 are blurry, the other 18 are sharp shaded drawings (told him). run.py on all 2002-06 papers:
  only 2003 ON 04 / 06 changed (+ tiny MS drift). Golden 0, freeze identical. Round 85 (5 items).
  Approved the 7 round-84-ok papers (2002 MJ / ON 06, 2003 MJ 04, 2004 MJ 04 / 06, 2004 ON 06, 2006 MJ 06).
  Round 85: 2003 ON 06 q6 ok (approved); 2003 ON 04 x4 wrong - the Figures section showed the redrawn figures cut off
  ('pt' sizes, 691). Round 86 (4 items).
  Round 86: q2/q4/q5 ok; q1 Fig. 1.2 'looks bad, redraw with maths' -> built in 3D (692). Round 87 (1 item).
  Round 87: Fig. 1.2 'replace ours with the original' -> the printed picture again; 2003 ON 04 approved.
  A7 DONE: every 2002-2006 paper approved (the 3 scanned question papers are left out, ALEVEL_PLAN D3).
  2026-12-22: the 2 open A7 cosmetics fixed (693 page-top line to the row above, 694 indented lists one item per line):
  4 practical questions changed (2003 MJ 05 q2, 2004 MJ 03 q1, 2004 MJ 05 q2, 2005 MJ 05 q2), their papers revoked,
  round 88. Golden 0, freeze identical, marksum exact.
  NEXT (pipeline): read round 88, re-approve 2003 MJ 05, 2004 MJ 03, 2004 MJ 05, 2005 MJ 05; then the next batch in
  docs/ALEVEL_PLAN.md.

## Chemistry 0620 (started 2026-11-25) - plan: docs/CHEM_PLAN.md, entry: docs/START_HERE.md, steps: docs/PLAYBOOK.md
- 2026-11-25: analysis + CHEM_PLAN.md (Dhruv's decisions D1-D4: Unicode like physics + LaTeX only where needed; MS columns
  follow print; Periodic Table once per paper; pilot 2005-MJ 2015-MJ 2024-MJ 2026-MJ). Shared code: the 12 'not 0625 = maths'
  gates now ask subjects.is_maths (chemistry runs the physics path); chemistry-only code asks subjects.is_chem.
- 2026-11-25: pilot C0 (56 papers) built: GitHub pass 1 (run 45545804757) + pass 2 (45548516463), then the last fixes rebuilt
  LOCALLY (= Action; both GitHub passes of the budget used). 56/56 papers exact mark totals, 0 blocking. Patterns 277-289.
  Reasons: 2040 passed, 189 verified, 3 fixed, 29 known, 0 open. Freeze proven before each push: golden 0 changed cuts,
  nothing tracked under 0625/0607 changed, maths ms_layout byte-identical on 192 questions, ms_rebuild list = untouched baseline.
- Round 41 (chemistry pilot, 7 items: 3 new rules, 3 calibration, 1 decision - faint MS structure pictures redraw yes/no) on
  Dhruv's OWN-account review page https://claude.ai/artifact/PCdP6oibAkjQvGz8mKm73e (this chat runs in his own account; round 34
  dropped from it). Maths rounds all closed (round 44 closed 2026-11-27); the shared-account page is empty.
- Known C0 items (not in the round, ERROR_PATTERNS 'Known (C0...)'): 2026 MJ 23 q36 MCQ option pictures cut over two rows
  (paper NOT to approve until fixed); options-table pictures holding question text (2026 MJ 12 q3, 2015 MJ 11 q1); practical
  marking points (iii)/(iv) under a split part (2026 MJ 51 q2, 52 q1, 52 q2); Cambridge label slips (2024 MJ 33 q2, 52 q1, 32 q6);
  2015 MJ 33 q7 7(b)(i) small text beside a faint picture.
- 2026-11-26: round 41 closed (7 answers: 2 ok, 5 wrong). Fixed as classes (patterns 290-302): table cell drawings as one
  picture each, 2005 answer dots, empty bands, ONE standard MS column proportion, 2005 MS Marks column (was empty) and notes,
  faint structure redrawn by hand (chem_redraw/), and ALL items left open in C0 (MCQ option crops, question text in option
  tables, label slips, practical marking points). 2015 paper numbering confirmed online (to 2015: 2 = Core Theory). C0
  rebuilt locally: 56/56 exact, 0 flags, 0 blocking. Freeze: golden 0, nothing under 0625/0607, maths layout identical.
  Round 42 (recheck, 9 items) on the own-account page https://claude.ai/artifact/PCdP6oibAkjQvGz8mKm73e.
- 2026-11-26: round 42 closed (9 answers: 6 ok, 3 wrong), all 3 fixed as classes (patterns 303-305): drawn-letter tables are
  text, thermometer tube walls join their cell picture, MS Q column shows the paper's labels after remapping. C0 rebuilt: 56/56
  exact, 0 flags. Freeze: golden 0, nothing under 0625/0607, maths layout identical (192/192), ms_rebuild list = baseline.
  C0 APPROVED (56 papers). Pilot done.
- 2026-11-27: C1 (2024-FM 2024-ON 2025-FM 2025-MJ 2025-ON 2026-FM, 70 papers) built: GitHub pass 1 (run 45959753924, 83 reasons -
  the C0 classes held; new pass-1 hint ms_marksum = Marks-column sum, ERROR_PATTERNS 295) + pass 2 (45969884881: 12 verified, 0 open).
  Fixed as classes (patterns 313-319, all gated to chemistry): MS rows lost on a page continuing without header / '(a)(ii)'
  without number; end atoms of displayed formulae as drifting text; picture under a re-wrapped line; structures under the last
  text line cut off (2026 FM 42 6(c) missing); column-rule stub in a structure picture; long Answer lines over the Marks/Guidance
  column (also 2 approved C0 questions: 2015 MJ 32 q3, 2015 MJ 21 q6 - in the round). Freeze: golden 0, nothing under 0625/0607,
  maths ms_layout hash identical on all 4014 maths questions (so the ms_rebuild list = baseline).
  Known (budget rule): C0 2026 MJ 41 4(c)(i) and 2026 MJ 63 2(a) text still overlapping (4 tries, 2 questions, approved papers,
  NOT rebuilt - stored as approved); polymer open bonds as short stubs (3 Qs); 2025 ON 23 q36 options inside the picture.
  2026 FM 32: Cambridge removed 3(d)(iv): marks 79/80 is a blocking check - approve with --force-note if approve.py refuses.
  Round 45 (10 items: 5 calibration, 3 fixes, 2 changed pilot questions) on https://claude.ai/artifact/PCdP6oibAkjQvGz8mKm73e.
- 2026-11-27 (evening): round 45 closed (10 items, 3 wrong -> patterns 320, 321, 319 repeat; fixed as classes, 56 approved C0
  questions re-laid out by 321 and sampled). C1 APPROVED in git (70 papers). Freeze: golden 0, nothing under 0625/0607, maths
  ms_layout hash 0 of 5268. The own-account review page is now the CHEMISTRY page ('Chemistry Question Review',
  PCdP6oibAkjQvGz8mKm73e); the shared account keeps maths (8YDJDKJCXfURh5QFLnpTw8).
- 2026-11-28: C2a (2022-ON 2023-FM 2023-MJ 2023-ON) built: 58 papers - 2023-ON paper 51 is NOT in Releases (not done, like
  maths 2019 MJ; build it when Dhruv uploads it). Before building: SYL=0620 ms_rebuild over C0+C1 = only 2026-MJ/p41/q04 (known).
  GitHub pass 1 (run 46141426546, 8 min, 51 reasons) + pass 2 (46144079379: 13 verified, 15 figure items confirmed by eye, 0 new);
  then a LOCAL rebuild of C2a (= Action: fonttools + PDFs; store/ unchanged) for the editable-text fixes found after pass 2.
  Classes (all gated to chemistry): 342 MS label typos, 343 doubled label slip, 344 'Cl2' shown 'C2l' in MS rows (41 approved
  C0/C1 questions re-laid out too), 345 end atoms cut at the crop's left/right edge, 346 editable 'BaCl 2' / 'Al F3' spaces,
  348 BEL control char in stored text, 297 two hand-drawn MS scans redrawn (2023 ON 43 6(e)(ii)). 58/58 exact marks, 0 flags,
  0 open reasons. Freeze: golden 0, nothing under 0625/0607, maths ms_layout hash 0 of 5293 (before M4's last merge; my layout
  change is gated to CHEM). Known (budget rule): approved C0/C1 figures (53, 345) and editable text (346, 348: 70 files with BEL)
  improve only at their next rebuild - REBUILD C0/C1 before the MongoDB push.
  Round 47 (10 items: 5 calibration, 4 fixes, 1 approved question changed) on https://claude.ai/artifact/PCdP6oibAkjQvGz8mKm73e.
- 2026-11-28 (later): round 47 closed (10 items, 1 wrong: 2023 ON 12 q34 options as one picture -> class 349). Also found
  350 (SVG matrices cut to 3 decimals: 68 approved 2024-2026 figures out of place - fixed, 15 papers rebuilt). C2a APPROVED
  (58 papers; 2023-ON 51 not uploaded = not done). Approved C0/C1 papers re-touched by 345/346/348/349/350 keep their approval
  (cut unchanged). Physics 30 / maths 2 figures carry the 350 risk - frozen, for Dhruv to decide.
- 2026-12-01 (structures chat 2): STRUCTURES PLAN done (CHEM_PLAN 14, patterns 382-385): 9 complex MS structures + 3 MS
  dot-and-cross pictures redrawn from specs, junk crops dropped, question-side text-letter structures -> 47 exact-cut pictures
  (extract.chem_structures), U+FFFD answer dots -> dots (110 files), _chem_nocap cache bug. Rebuilt locally (= Action), golden 0,
  nothing under 0625/0607. Round 56 (24 items) on the shared page https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  Known: structures in ruled table cells keep letters in the editable cells.
- 2026-12-03: round 56 read (20 ok, 4 wrong) and fixed (ERROR_PATTERNS 386-388: table-cell structure pictures, stacked
  diagrams one picture, last U+FFFD dots); MS picture rule written (389) and applied to approved papers (2023 ON 43 6(e)(ii)
  handwritten structures redrawn). C3a APPROVED (60 papers incl. 2021 FM 42); 19 changed approved papers re-approved.
- C3b (2018-FM 2018-MJ 2018-ON 2019-FM 2019-MJ, 66 papers): record pushed, GitHub pass 1 DONE (run 46686062092, 8.7 min, 91 open
  reasons: 20 ms_picture, 17 ms_table, 23 figure crop notes, 11 text %, 4 marksum ...; the new struct cuts already in it).
  2026-12-03: step 1b DONE. All 30 C3b MS pictures are specs (390 'cover' for structures in pieces; stacked-redraw empty bands
  fixed in 6 approved questions too). Fixes 390-395, 397 (MCQ tick tables EMPTY in every chemistry paper rebuilt since C2b:
  control codes of symbol fonts). GitHub runs: pass 1, pass 2 (46966414920), run 3 + 4 (47042260055 - tick fix, 47043690790 -
  tick fix narrowed: TAB stays a space). Reasons: 0 open (59 passed, 26 verified, 15 known = ERROR_PATTERNS 396). checks.py
  66/66 0 blocking; golden 0; nothing under 0625/0607. Round 57 (23 items) on the shared page
  https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  2026-12-03 (later): round 57 closed (19 ok, 4 wrong -> 398 old-font arrows / ticks as text, 399 nuclide notation, 400 6 pt
  under every redraw (35 questions; approved 2025 ON 33 4(h) spec was wrong: O- -> O-H), 401 label letters ('hydrocarbon A')
  are no names - 3 more question structures cut). Run 5 (47055698784); 2015 MJ 31 built locally (Action: transient 'store
  build failed' for 2015 MJ 31 and 2018 MJ 32 - 2018 MJ 32 keeps its run-4 store, complete; its queue entry is stale).
  C3b APPROVED (66 papers); 37 changed approved papers re-approved. Golden 0, nothing under 0625/0607.
  2026-12-03 (end): OWED rebuild DONE (runs 47061665674, 47066561281, 47071232835): all 23 built chemistry sessions rebuilt
  with 345/346/348 (C0/C1) and 397-410; tick_scan 0 missing; 62 changed approved questions compared old vs new, no
  regression; approvals refreshed (pending 0). New: 402 duplicate figures, 403-407 label / box rules, 408 Action paper.json
  race (0 failures since), 409 SymbolMT '°' / arrows, 410 wide ArialMT codes ('……' 2026 MJ 12 q37). Still-known list:
  ERROR_PATTERNS after 407. Golden 0, physics untouched (one wrong dispatch '2026-MJ' rebuilt physics 2026-MJ - reverted
  exactly, commit e68e1b961; nothing reached MongoDB, sync is off).
- 2026-12-03: C4a (2017-FM 2017-MJ 2017-ON 2016-ON, 60 papers) built: pass 1 (run 47073611503) + pass 2 (47081072271), reasons 0
  open (42 fixed, 64 passed, 11 known), checks 60/60 0 blocking, tick_scan 0, queue clean. Fixes 411-416 (2017 FM ruled
  portrait MS, struct cell cut, '1(d)ii', inner-table row, editable control codes + MCQ key), 8 MS pictures spec'd. Known 417.
  OWED: 415/416 reach APPROVED sessions only at their next rebuild (99 MCQ tick options, 837 questions with '\x08') - rebuild
  all chemistry before the MongoDB push. Round 58 (15 items) on the shared page https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  Round 58 closed 2026-12-04 (6 wrong -> 418 empty MS bands, 419 arrows, own clean dot-and-cross; 282 chemistry MS layouts
  rewritten locally). C4a APPROVED 2026-12-04 (60 papers).
  2026-12-04: C4b (2016-FM 2016-MJ 2015-FM 2015-ON, 43 of 44 papers built) - pass 1 (run 47313771270; reasons run locally:
  the dispatch passed '0620/' in the reasons input) + pass 2 (47325198238, also rebuilt approved 2015-MJ / 2018-ON / 2019-MJ).
  All 2015 FM / ON PDFs are FPDF re-renders; 2015 ON qp_61 is BROKEN (blank pages) - asked Dhruv (upload or skip).
  Fixes 420-428 (FPDF text maps, letters / romans in odd columns - 2016 MJ 31-33 had ~100 parts merged, graph axis titles,
  [Total:n], header-less MS page with bare question number, (h)(i), blank 'turn over' page); 10 MS pictures spec'd.
  Reasons: 0 open (115 passed, 22 verified, 1 ask, 1 known 425; 429 known). checks 43/43 0 blocking, tick_scan 0, queue clean,
  golden 0, nothing under 0625/0607. C4 watch item: 2015 FM 32 q5 stored crop is clean (no watermark).
  Round 59 (23 items incl. approved 2018 ON 33 q4 / 2019 MJ 51 q1 axis titles, 4 calibration) on the shared page
  https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  OWED before the MongoDB push: approved 2021-MJ (42), 2022-ON (41-43), 2025-MJ (22), 2025-ON (11/22/23) - arrows as text (420).
  OWED (Dhruv 2026-12-04 'skip now, I will upload later'): 2015 ON qp_61 - when Dhruv uploads a good 0620_w15_qp_61.pdf,
  store it and build 0620/2015-ON/61 (one paper), check, approve.
  2026-12-04 later: round 59 read (17 ok, 6 wrong) -> fixed as classes 427, 430 (2016 MJ part-total line: Dhruv chose 'drop
  the total, marks beside their answers'; 'max N' where points > total; survey of all 48 sessions: only 2016 MJ), 431, 432,
  433; GitHub rebuild 47378230525; checks 43/43 0 blocking, tick_scan 0. C4b APPROVED (43 papers); 2015 ON 61 pending (owed).
  2026-12-04 C5 (2012-MJ .. 2014-ON, 90 papers): pass 1 (run 47385613584, 144 reasons) -> fixes 434-439 (old-layout MS class,
  tick glyph names, graph axis titles / structure name rows / 'Experiment 1' crops, MCQ option split, store MCQ option cells kept
  raw tick codes - 44 MCQs 2005-2017 incl. approved, rebuilt locally); pass 2 (run 47396386242, + 2015-FM/MJ/ON); local run.py for
  12 papers after it (approved 2015-MJ/ON, 2016-FM/MJ, 2017-FM, 2019-MJ 52, 2005-MJ 01 changed: re-approve after round 60).
  Round 60 (27 items, 5 calibration) on the shared page https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  2026-12-05: round 60 read (10 ok, 17 wrong; all 5 calibration items wrong: the 2012 'Use' I never saw) -> classes 440 (old MS
  reflow: carried words, marks where the text ends, redrawn underlines, scaled wide tables, ';' ends a point), 441 (examiner
  'Use' 60 pt), 442 (uncaptioned drawings in paper 2 and captioned papers BEFORE 2015, rack = drawn ink, whole matching
  exercises, table rows never crop labels, indented question sentences), 443 (astext baseline, charge minus < 2016). Every new
  picture of 329 pages looked at; each first rule that moved approved 2015+ papers was gated back. Local run.py (84 papers),
  tick_scan 0, golden 0, checks 0 blocking. C5 APPROVED (90) + 33 approved papers re-approved after their diffs were inspected.
  Owed: hatching-tile crop growth (3 C5 crops take a question line), 2017 ON 61 q2(b) axis title words left of x 30, 2015 ON 33
  6(e) piece in columns, 2015 ON 61.
  2026-12-06 C6 (2009-MJ .. 2011-ON, 72 papers): pass 1 (run 47616326040), fixes 444-448 + tools (2009 MJ qp_1/qp_3 hold
  11+12 / 31+32; 2009 ON 02 was dropped by session_papers), pass 2 (run 47619843399), Claude check (every sheet read) ->
  449, 450; golden 0, 72/72 no blocking. Round 61 (36 items) on https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  MISSING mark schemes (Dhruv uploads): 2010 MJ 23, 53; 2011 ON 11, 12, 13, 21, 22, 23, 31, 32.
  Round 61 closed (34 answers, 8 wrong) -> 451-454: unlabelled MS 4(g) split; bold MS headings go to the next part + ms_map
  2009 ON 06 q5; bold MS words from advance widths (nameless subset fonts, MS 2010-2016 MJ); named structure sets (A B C / D E)
  one picture (also restored lost structures in 2005-2022 approved papers). Blasts on CLEANED PDFs incl. qp_0x, every change
  drawn and looked at; table cells (2016 FM 42, ON 43) kept apart (zero-height bond rects). Rebuild of 26 sessions (run
  47688205385; its last step failed on my bad reasons input, builds fine). C6 APPROVED (62 with a mark scheme) + 80 approved
  papers re-approved after their diffs (462 bold-only, rest viewed bank vs print). Pending: the 10 missing MS + 2015 ON 61.
  C7 setup (455): 2008 qp_03 / ms_31 hold 31 + 32 -> split, cleaned copy keeps its own pages; listings 31/32.
  C7 pass 1 dispatched 2026-12-06 (0620/2005-ON .. 2008-ON, reasons pass1 C7). 2007 ON qp_6 is not in Releases (ms_6 is).
  C7 pass 1 built (run 47692442182, 34 papers, 10 min); its reasons step ran as maths (review/cycle/C7.json said 0607 -
  start C7 lacked --subject) -> fixed, pass 1 re-run locally: 133 open reasons (SYL=0620 reasons.py classes C7).
  Seen at a glance: 2005 ON paper 3 MS not read ('no table (scan?)', q1-q7 no mark scheme), 2008 MJ 32 q2(b) no MS rows,
  practical MS rows 'no matching part' (2006-2008 papers 5/6 - likely label slips / old layout), crop-cut figures.
  2026-12-07 missing files: downloaded (Dhruv: 'use any website, check it against the QP') - PMT copies of 0620 w11 ms 11-13,
  21-23, 31, 32 and w07 qp 6, each verified (printed code/session/headers, Cambridge print codes, MCQ keys = examiner report,
  totals = our QPs, 2007 qp 6 / 2015 qp 61 = our MS) -> store_pdfs.sh, built (2011-ON all 80/80, 40/40), every 2011 ON MS
  viewed -> 2011 ON 11-13, 21-23, 31, 32 APPROVED. 2010 MJ 23 / 53 = 22 / 52 word for word (their MS apply; ms_23 / ms_53 were
  never published) -> APPROVED. PapaCambridge's 2011 ON files are zero bytes; gceguide.cc redirects to a gambling site.
  2015 ON qp_61 in Releases is an image-only FPDF scan (why 61 never built); a genuine PMT copy is verified (in Dhruv's
  Downloads + /tmp). Dhruv: replace -> stored (old scan byte-identical in his Downloads), 2015-ON rebuilt (only p61 changed),
  all 6 questions viewed -> 2015 ON 61 APPROVED. 2007 ON 06 joined C7 (35 papers). No owed uploads left.
  2026-12-07 C7 (2005-ON .. 2008-ON, 35 papers): pass 1 re-run with 2007 ON 06 (138 reasons) -> ONE class 457 (old 2005-2008
  layouts, all gated chemistry < 2009): practical tests-table labels inside the table, romans under the question number,
  2005 ON 03 'Question N' MS (was unread), sub/grand/paper total lines, fitting ruled MS tables (2008 ON 31/32 R/NR grid),
  unruled table columns, stem-row marks, physics MS_RELABEL leaking into chemistry (2006 ON 06 q4), MS slips in ms_map
  (2006 ON 05 q2, 2007 ON 06 q5, 2008 MJ 06 q6, 2008 MJ 32 q2), '⇌' glyph. GitHub pass 2 (47786601195) + run 3
  (47789751789) with approved 2005-MJ (changes: structure D restored in 02 q1, stray 'Sub' gone, 03 q2/q4 columns; approval
  kept - shown in the round); 2006 ON 03 rebuilt locally after a one-mark-each fix (80/80). Reasons: 0 open (72 passed,
  72 verified, 2 fixed, 3 known). Every MS sheet + figure read (claude_check, review/claude/C7_check.md). 35/35 exact marks,
  golden 0, nothing under 0625/0607. Known (457): 2006 MJ 02 q1(f)(ii) / 2006 ON 02 q5(e) crops 2-4 pt short at the bottom;
  2006 MJ 05 q1 'Experiment 5' block inside 1(e).
  Round 62 (18 items: 13 fixes/approved changes, 5 calibration) on the shared page https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
  Round 62 answered (11 ok, 7 wrong) -> class 458 (prompt words in one-word answers, flowchart top box in the picture,
  'Fraction | Use' drawn as a ruled table, 'Experiment 1(a)' labels, table top margin, Q-column rule after a merged
  heading, 2006 ON 05 2(b) back in 2(a)); GitHub run 4 (47887793446): 0 not fixed, 0 new; C7 APPROVED (35 + re-touched,
  pending 0). Round 62 closed.
  2026-12-07 C8 started (2002-ON .. 2004-ON, 25 papers). Dhruv: scanned mark schemes (2002 ON 2/3/5/6, 2003 ON all) get
  NO mark scheme, like physics Nov 2002; totals and the 2003 ON MCQ key read by eye (run.SCAN_TOTALS / SCAN_KEYS, keyed
  with the syllabus); 2002 ON paper 1 has no MS file (no key). Combined MS files split by old_papers.py (2003 MJ
  ms_1-2-3-5-6, 2004 MJ ms.pdf by code; 2003 ON scan by page map SCAN_SPLIT).
  2026-12-08 C8: pass-1 reasons resolved as classes (ERROR_PATTERNS 459, all gated chemistry < 2005; approved 2005-2009
  sample rebuilt: no diff), GitHub pass 2 x4 (runs 47994651354, 47997574683, 48001413295, 48003189943), Claude check of
  every page (25 overviews, 17 MS sheets): reasons 85 passed, 61 verified, 5 fixed, 0 open. Round 63 (25 items: 9 fixes to
  confirm, 4 calibration, 1 question, 11 flagged) published on the shared page. Known: 2003 MJ 06 q5 grid under 5(c).
  Round 63 answered (17 ok, 8 wrong) -> class 460 (hairline/glyph arrows, footer bounds, left-printed pages, glyph
  structure as a diagram, table frame edges + row rule kept with its part, MS printed-position columns, 'max 2');
  GitHub pass 2 (48015446420): 0 not fixed, 0 new; C8 APPROVED (25, pending 0). Round 63 closed.
  ALL chemistry batches C0-C8 approved (2002-ON .. 2026-FM; nothing older uploaded).
  2003 MJ 06 q5: the graph grid moved from 5(c) to 5(a)(i) ('Draw a smooth line graph on the grid'), extract rule gated
  chemistry < 2005; only that question changed in C8; re-approved. CHEMISTRY CLOSED for now (Dhruv, 2026-12-08).
  NEXT chemistry (only when Dhruv reopens it): owed work before the MongoDB push (CHEM_PLAN 15: rebuild approved C0/C1 for 345/346/348, reaction
  arrows 420 for 2021-MJ 42 / 2022-ON 41-43 / 2025-MJ 22 / 2025-ON 11/22/23; 2015 ON 61 if uploaded), then ask Dhruv
  about the MongoDB push (sync paused in bank.yml).
  (old) NEXT chemistry: read round 63 answers (db feedback_r63), fix wrong items as classes (gated < 2005), pass 2, approve C8
  (approve.py --pending), docs, push.
  (old) NEXT chemistry: C7 - resolve the 133 reasons as classes (reasons.py classes / sheets), fixes, pass 2 (dispatch
  'pass2 C7 --skip-checks'), Claude check of every page, round 62.
  (old) NEXT chemistry: read round 61 (feedback_r61), fix wrong items as classes, approve C6 (papers with a mark scheme) and
  re-approve 2012 MJ 61, 2012 MJ 51-53, 2012 ON 51, 2013 MJ 53/61-63, 2013 ON 23, 2014 MJ 23 (approve.py --pending). 2015 ON 61 owed.
  (old) NEXT chemistry: batch C6 (2009-MJ .. 2011-ON; old_papers.py first for 2009). 2015 ON 61 still owed (build if uploaded).
  (old) NEXT chemistry: read round 60 (db feedback_r60), fix wrong items as classes, approve C5 (90) + re-approve the approved papers
  approve.py --pending lists, docs, push. Then C6 (2009-MJ .. 2011-ON; old_papers.py first for 2009). 2015 ON 61 still owed.
  (old) NEXT chemistry: batch C5 (2012-MJ .. 2014-ON) - old layouts; watch 432 name rows above stacked structures (2012 MJ 22/23
  q6(e), 2014 ON 21 q1, 2011 MJ 21 q4).
  2026-12-04: OWED rebuild DONE (runs 47305038396, 47306431422, 47308384312): 28 approved chemistry sessions rebuilt with 415/416;
  then SymbolMT code 1 ('→' wide / '°' narrow, 7 questions) mapped too and those 8 papers built locally. Bank scan: 0 raw tick /
  arrow / backspace codes, 0 MCQ options with the key; approvals pending 0; tick_scan 0; golden 0. Nothing owed.
  (old) NEXT chemistry: batch C4a (C4 = 2015-FM 2015-ON 2016-FM 2016-MJ 2016-ON 2017-FM 2017-MJ 2017-ON, 104 papers: split C4a / C4b).
  Dispatch sessions ALWAYS with the syllabus: '0620/2015-FM'. C4 WATCH: 2015 FM 32 q5 crop into the watermark.
- 2026-11-18: CHEM stored: 1599 of 1600 PDFs in Releases (only chemistry_0652_to_0620_mapping.pdf, not a Cambridge name,
  stays on branch store-chem). inbox.py now keeps gt/ci/ir/in/eq/one-digit/combined files (302 had been skipped).
  Branches store-chem and store-chem-rest: Dhruv deletes them (this session cannot delete branches).
- 2026-11-24 (round 37 work, Dhruv asked 'what is wrong in the 7 pending papers - show me'): all 7 fixed (ERROR_PATTERNS
  257-262), plus 14 other mark schemes whose rows were cut too high (approved ones included) - rebuilt locally, photos sent
  to Dhruv in chat.
- 2026-11-24: Dhruv ok on round-37 photos -> M3 DONE: all M3 papers approved (16 approved today incl. 9 re-shown MS
  row fixes). Only 0607_2023MJ_32 stays pending (M2 item below).
- 2026-11-24 (own account): pattern 240 fixed, 0607_2023MJ_32 approved -> ALL maths papers approved (0 pending). The fix
  moved 60 approved questions (vectors kept whole; checked side by side, fine): list in review/claude/R240_changed.txt, re-show
  a sample of 5 in the next round.
- 2026-11-24: screenshot-redraw batch DONE locally (ERROR_PATTERNS 264): 96 blurry MS pictures redrawn (ms_graphs.SPECS),
  11 kept as printed; same rebuild applied the round-35 rules to 35 approved papers (83 papers rebuilt, 227 questions checked
  side by side, all approved still). Round 38 published (10 redraws + 5 calibration + 5 vector-bracket items).
- 2026-11-24: round 38 closed (13 ok, 7 wrong - fixed, patterns 265-269). New rule + check: faint / blurry pictures are
  redrawn or flagged (pattern 270, maths_check picture_checks); 3 faint graphs redrawn.
- 2026-11-24: picture batch RD2 DONE locally (ERROR_PATTERNS 271-273): 181 flagged MS pictures in all 0607 batches (149
  questions): 180 redrawn (107 graphs, 19 grid shapes, 14 Venns, 11 data plots / bar charts, 10 tables, 9 dot patterns, 3 trees,
  2 pies, 2 mappings, 3 sketches), 1 kept (2025 FM 62 10(a), Dhruv decides). maths_check picture_checks: 0 left. One local
  rebuild (ms_rebuild, 105 questions written after the groups; all redraws looked at side by side); golden 0, nothing under
  0625; approvals unchanged (hash = cut + marks). Round 39 published (10 redraws + 5 calibration + 1 decision).
- 2026-11-27: M4 BUILT + CHECKED (2014-ON 2015-MJ 2015-ON 2016-MJ 2016-ON 2017-MJ 2017-ON, 124 papers; shared account). GitHub pass 1
  (45986873997: 623 reasons) + pass 2 (46008096059); the later fixes rebuilt LOCALLY (= Action: fonttools + PDFs). 124/124 papers exact
  marks (papers 5/6 from the MS: FT/dep codes, alternative methods, Part Marks column, communication rows). Patterns 320-335 (maths;
  chemistry used 320/321 too - see the note in ERROR_PATTERNS). 31 MS pictures redrawn, 19 kept as printed for Dhruv's decision
  (ms_graphs.KEPT). Freeze: golden 0, nothing under 0625; approved maths MS labels/cuts identical on all 460 schemes (codes only differ,
  none feeds an approved paper's marks). My own slip, caught by the blast before approval: pattern 330 (pushed code, approved data
  untouched). Known (not in the round): 2014 ON 51 q2-q4 layout -> 2014 ON paper 5 (51/52/53) NOT to approve yet; 2017 MJ 42 q7/q8
  partial marks shrunk; 2015 MJ 43 5(b)/11(d) partial line under the graph; 2016 MJ 41 13(b) unlabelled; crop fragments (327).
  Improvements waiting for a rebuild of APPROVED papers (pattern 324, re-show then): 2014 MJ 21 q8, 2014 MJ 32 q9, 2018 MJ 31 q8,
  2022 ON 51 q2, 2023 ON 62 q2, 2025 MJ 61 q2 (labels / tree slots now inside the crop).
  Round 46 (19 items: 6 fixes, 4 decisions, 5 round-44 rechecks, 4 calibration) on the shared page
  https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8.
- BIOLOGY 0610 STORED (2026-12-03, not processed - no 0610 pipeline yet): 1,616 PDFs 2002-ON .. 2026-MJ in Releases raw-0610-2002..2026,
  checked: every manifest entry is in Releases with its size, every qp/ms's printed 0610/<paper> + session matches its folder
  (2002-ON MS are scans, looked at). 0610_w08_qp_o3 (letter o) stored as 2008-ON/qp_03 via store-bio-2. Branch store-bio keeps 3
  unneeded files (0610_y19_et / _sy syllabus docs, 2nd copy 0610_s15_ir_52_et); store-bio-2 can be deleted (Claude's git got 403).
- MATHS NEXT: PAUSED by Dhruv 2026-12-01 (work moved to chemistry C3a). Later: Batch M3b when Dhruv uploads 2019 MJ
  (NEXT_CHAT 'Maths M3b'). Rounds 53 + 54 closed (all ok after 373). Every 0607 paper is approved; MongoDB push of maths not
  done (Dhruv's call). Small known (372): 2 standalone figure crops, 2018 ON 62 spiral grid as layout.

- 2026-12-01: round 49 closed (4 ok incl. 2024 ON 23 q7 'keep 10 pt as printed'; 5 wrong) -> pattern 368: stacked / '(a),(d)'
  labels shown in the Q column, 2 graphs + 4 dotted grids redrawn, my figure-revert slip undone (24 papers rebuilt), Editable
  figures on small rounds. Golden 0; 2015 ON 41 re-approved after a look.

- 2026-11-28: ML (maths leftovers) DONE locally: patterns 358-363 (broken MS text layer, paragraph under a redrawn graph,
  unlabelled 13(b), pictures in 2014-2016 column-layout rows, stacked labels, sentence stubs in figure crops). ~60 questions in
  27 papers rebuilt and looked at side by side; golden 0, nothing under 0625/0620; re-approved 2014 MJ 41, 2014 ON 42, 2016 MJ 41.
  Correction: the 'raster MS redraws' and 'pattern 240' in the NOT DONE line below were done on 2026-11-24 (that line was stale).

- 2026-11-28: M4 FINISHED: 2014 ON 51/52/53 approved (pattern 347: narrow ruled MS table now in the maths layout - q2 Partial Marks
  column, q3 3(b)(i), q4 cube table + its 4 mark; unlabelled 'Communication in ...' row = paper communication mark). The same
  ms.py fix moved APPROVED 2014 ON 63's 'Communication in 2(c)' out of 7(b) (Dhruv: yes) - re-approved after a look. Blasts: only
  these 4 papers change; golden 0, nothing under 0625/0620.
- 2026-11-28: M4 APPROVED: 121 of 124 papers (2014 ON 51/52/53 pending). Round 46: 19 items, 8 wrong, fixed as classes
  (ERROR_PATTERNS 336-341): row edges ignore hair-thin tiles; one Q-column width per paper 5/6; INTRO PICTURES ARE TASK
  FIGURES now (~105 intros, every paper 5/6); duplicate-paper tasks are stubs; the store build that failed on tile-heavy pages
  (5 maths papers, also in HEAD) works; tile pictures redrawn (Venns, tree, number line, stars, inequality and model graphs).
  Re-approved after a check: 2022 MJ 61, 2023 MJ 51, 2023 MJ 61, 2025 ON 62 (MS code lists only: alternative-method codes no
  longer counted, '1dep' read), 2024 MJ 62 (intro tree figures). Approved 2018 MJ 33 / 2020 MJ 31: MS cut 2 pt lower onto the
  row rule after the tile rule - Action rebuild drops their approval only if the cut hash changes (then re-approve: same check).
- 2026-11-27: RD2 DONE (rounds 39, 40, 43, 44 closed). 180 MS pictures redrawn; graphs match the printed grid; every MS tree
  has the question's geometry; dot paper = whole pictures; no 0607 paper pending approval (cuts unchanged).
- 2026-11-24: ROUND 36 closed (7 ok, 1 wrong: no function label on the redrawn 2019 ON 61 graph - removed). M3 APPROVED:
  62 of 69 papers + re-approved 2019 ON 43, 2021 ON 42, 2022 MJ 31, 2022 MJ 42 (their part marks were corrected); 7 M3
  papers kept pending for the known open MS pictures. Rounds 35-36 removed from the review page.
- 2026-11-24: ROUND 35 answered (7 ok, 3 wrong). Fixed: 2019 ON 61 q5 brace + graph redrawn from the model; 2020 ON 51
  q1/q2 rows of diagrams = one picture with captions, dotty paper drawn. Dhruv's decisions -> MATHS_PLAN section 12
  (plain words in rounds; drawn grids need no image; row rule; dotty paper). GitHub dispatch was refused this time:
  M3 rebuilt locally (same as the Action).
- 2026-11-23: M3 BUILT + pass 1/pass 2 (2018 MJ/ON, 2020 MJ/ON = 69 papers; 2020-MJ has no 13/33/53 at all). Pass 1: 182 reasons
  in 115 questions -> 30 fixed (patterns 241-250: white marks, Communication rows, number-less labels, label typos, answer line
  beside the next label, crop side-cut / arrow column / hatch clipping / question text in crops, new equation-font glyphs),
  125 passed, 30 known (251-252). Blast measured before push (fig_blast.py, ms old/new): 4 approved papers had wrong part
  marks (245) and 2019 ON 61 q5(c)(ii) a lost MS piece (242) - corrected. Pass 2 (run 45231218239): 27 verified, 0 new,
  30 collateral all looked at (corrections or 2 pt rule shifts); approved-session extras = bracket extenders only.
  Golden 0 changed cuts, nothing under 0625. Round 35 published on a NEW review page (shared account).
- 2026-11-22: ROUND 34 CLOSED (13 items, 6 wrong -> patterns 234-239, all fixed and checked side by side), M2 APPROVED: 116 of
  117 papers (2023 MJ 32 waits for pattern 240). Pass 2 on GitHub (run 45052380975): 2 not fixed passed (231 grids), 17 NEW
  = bracket-extender words (check now ignores them) + the two redraws; 52 collateral questions all looked at: one real
  regression of my own (stray extender line, fixed) and 3 old vector-wrap defects (pattern 240, 2 fixed, 3 open).
- 2026-11-20: M2 passes 3-5 on GitHub; known items fixed (patterns 230-233: tree in one picture, Step grids split, word box
  as text, rounded formula box as text, crops never grow into a sibling); pass 4 caught my own collateral (54 questions),
  narrowed and re-tested - all approved crops back to their approved boxes. Reasons file: 0 open, 0 ask.
- 2026-11-19: two-pass flow BUILT (pipeline/reasons.py, bank.yml 'reasons'); pattern 209: fontTools missing on GitHub ->
  ~880 approved maths questions had been stored in the fallback layout; all 11 approved sessions rebuilt (R209: ms_mode
  0). M2 built (117 papers), pass 1 resolved (62 fixed / 263 passed / 4 known, patterns 211-227). Approved papers whose
  rebuild changed must be re-approved after the pass-2 look (approve.py).
- 2026-11-17 (night): round 33 (9 of 23 wrong) fixed - patterns 201-208; GitHub run 44134367484; M1 APPROVED (111 papers:
  100 of 2024-2026 + 11 earlier papers whose approval the re-cut removed). MongoDB unchanged (Dhruv: approve in git only).
  Bridge upload of zips timed out (only <=40 MB files pass): Dhruv uploads PDFs himself.
- 2026-11-17 (evening): round 32 fixed (patterns 181-200): ms_graphs.py, tasks.py (75 task records), re-flow stops at
  sub-row rules, columns align under a rule only where it would be dropped, text under tables, notice regex; 3 GitHub
  runs (44085611730, 44119747495, 44125482795); golden 0; round 33 published.
- 2026-11-17: M1 built on GitHub (90 papers, 11 min, run 43893190451), checks 0 blocking; ONE Claude check round found
  20 classes (ERROR_PATTERNS 161-180) incl. the 2026 MJ Guidance column (5 columns, Dhruv: 40:30:30), the paper-6
  section note (Dhruv: top of every modelling question), fraction bars dropped / denominators split (also re-shown from
  approved M0), dotted rules from pictures, diagram crops beside sentences. ms_align adapted to maths (was listing every
  question since M0). New tool pipeline/ms_rebuild.py (layout-only rebuild). Golden 0, nothing under 0625.
- 2026-11-16 (night): M0 PILOT DONE - 60 papers approved (rounds 27-31; round 31 36/40 ok, 3 fixed: patterns 157-159).
  Known limit: mark-scheme graphs that are pasted SCREENSHOTS (most of 2014) have no line data - only contrast is raised,
  they cannot be redrawn as lines (graphs the PDF draws as lines ARE redrawn).
- 2026-11-16 (evening): round 30 (14/40 wrong) fixed - ERROR_PATTERNS 149-156; faint graphs redrawn + darkened (Dhruv);
  'similar not exact' layout rule (MS_TABLE_RULES 30); checks 60/60; golden 0.
- 2026-11-16: round 29 fixed (ERROR_PATTERNS 130-138) and Claude's ONE check round introduced (Dhruv: one round, rules +
  checkboxes, side by side only in doubt; `pipeline/claude_check.py`, checklist review/claude/M0_check.md, zoom sheets
  `ms_compare.py --zoom`, new checks ms_mode and q_rule). That round found 8 more classes (139-147) and fixed them before
  Dhruv's round. Answer column now 60 % / Partial Marks 40 % of the free width (Dhruv; MS_TABLE_RULES 28). Review page:
  stored figures at the question's scale. checks 59/60 (2014 MJ 62 marks 39/40, pattern 148). Golden 0.
- 2026-11-14 (evening): round 28 (25 of 34 wrong) fixed as ERROR_PATTERNS 91-121; new appearance checks (maths_check)
  and pipeline/ms_compare.py; PLAYBOOK 2b+/2b++. Open: 2014 MJ 62 p4 (broken text layer: (g)(i)/(ii) one row, stray
  rule pieces in its cell pictures), a wrap inside a long bracket (2014 MJ 62 q6(g)(v)), wide inner tables shrink to 60 %.
- 2026-11-14: round 27 fixed (ERROR_PATTERNS 75-90): one font 11 pt with bold, run split, paragraph re-flow, picture
  cells, dot lines, diagram crops, 4th-level labels, nested fractions and question tables kept as the printed picture
  (LaTeX: 2118 parts ok, 228 picture). maths_check: 9 hits left (2014 62 broken page, 2 overflows, 1 missing word).
  Open (MATHS_PLAN 10): 2025 MJ 53 q3 pyramid cut by a part boundary; 2014 43 q3(b) inequality signs; 2019 ON 52 3(b)
  inner-table shading; 6 MS questions on old paths.
- 2026-11-13 (later): mark schemes fixed before the round (Dhruv): new `pipeline/ms_maths.py` - every maths MS row laid
  out cell by cell (fractions / vectors / graphs kept whole, rows grow, Answer = Partial Marks width): 645 questions in
  our 4-column layout, 13 still on old paths (2019 ON 11 q8 etc., see MATHS_PLAN 10). Also: 2019 ON 11-13 MS parsing
  (rules decide the columns), tables lower on a page, 2014 paper 6 part B numbered from 1 again (extract + ms),
  communication 'C2' marks, 'M1' marks in 2014 marks columns, diagram crops take axis labels / sideways titles /
  long tree-diagram labels, bar charts no longer taken for tables. checks: 59/60 no blocking (2014 MJ 62: 39/40, one
  row on a page with a broken text layer). LaTeX: 2229 parts ok, 118 picture. Golden 0 changed cuts.
- 2026-11-13: M0 pass 1 done and pushed (60 papers built on GitHub, then rebuilt locally). New for maths (ERROR_PATTERNS
  64-70): formula page -> paper.formula_list (print + LaTeX list), investigation/modelling intros -> paper intros,
  page-top instruction lines dropped, marks of 2014-2024 investigation papers from the mark scheme, communication marks
  as paper marks, equation-editor symbols (# -> × ...) fixed in print and text, uncaptioned diagrams cut as figures
  (`extract.diagrams`), LaTeX content per part (`pipeline/maths_tex.py`: 2186 parts ok, 120 fall back to the printed
  picture, KaTeX + character check), store paper.json, 4-column mark schemes Q | Answer | Marks | Partial Marks with
  Answer = Partial Marks width (Dhruv). checks: 57/60 papers no blocking (2014 MJ 62/63 marks, one piece). Physics
  untouched (golden 0 changed cuts, store identical after `dupes`).
- 2026-11-12: plan agreed with Dhruv (MATHS_PLAN.md 1). Pipeline made subject-aware without moving physics:
  pipeline/subjects.py, maths paper types from the cover, syllabus-aware selectors/session tools (SYL=0607),
  dupes per syllabus, store-only upload branches (store_pdfs.sh + upload.yml), batch record (batch_log.py).
  Golden set now 26 papers incl. 6 from 2004-2012: 0 changed cuts. Test run on 7 maths papers: cuts work,
  marks = total on 6/7, MS linked on 252/263 parts; open problems listed in MATHS_PLAN.md 3.
- PDFs in Releases: all 946 maths PDFs (2014-2026; 2019-MJ missing - Dhruv gets it before M3). Stored 2026-11-13 with
  pipeline/store_pdfs.sh in 5 parts. Old branches store-0607-part2..5 and store-0607-rest can be deleted on GitHub.

## 2002-2012 (started 2026-11-09, batches of 3 years) - why: docs/AGENT_GUIDE.md, how: docs/PLAYBOOK.md, mistakes: docs/ERROR_PATTERNS.md
- Physics finished (cleanup done 2026-11-12). Every year 2002-2026 approved; nothing pushed to
  MongoDB or Cloudinary since 2026-10-30 (Dhruv: not until the data size is known).
- 2026-11-12 cleanup: git - 49 orphan store files and pipeline/strip_svgs.py removed; history (~950 MB) left as is
  (Dhruv). Cloudinary - question_bank/ deleted with Dhruv's OK: 38,299 old-format SVGs, 1.62 GB; account now empty
  (workflow cloudinary.yml, list/delete). The 66 papers synced to MongoDB on 2026-10-30 (old format, review/published.json)
  now point at deleted images until the fresh push. Cloudinary's usage counters refresh daily (credits were 54.7/25).
- 2026-11-12: round 26 answered (50 items, 12 wrong), all fixed, 2002-2012 rebuilt twice and re-checked: 0 blocking,
  `ms_align list` empty, every mapped question's rows = its map (now for ALL 205 maps: 3 old approved maps whose entries
  sat on superscript lines fixed - 2004 ON 05 q4, 2006 MJ 05 q4, 2009 ON 06 q1), golden 0 changed cuts, nothing outside
  2002-2012 moved. New rules: MS_TABLE_RULES 20 (hard to separate -> Cambridge's grouping, our layout, one row per
  mark, headings merged), 21 (one mark over several parts = merged Marks cell), 22 (values split in order), 23 (block
  totals on the part). ERROR_PATTERNS 55-63. 2011-2012 approved (58); 2004 ON 03 and 06 re-approved.
  Approved-year changes, all improvements: ≥ glyph (2009 MJ 02 q9, 2010 ON 51 q4), part marks of block totals (data
  only, ~190 questions, totals unchanged), 17 figure crops a pixel or two wider (labels taken whole).
- 2026-11-11: batch 4 (2011-2012, 58 papers) built and checked: 0 blocking; `ms_align list` empty (65+17 questions
  mapped); ms_sweep clean (13 hits are codes printed inside Cambridge's own answer text); golden 0 changed cuts.
  Pipeline fixes: fraction bar above a line was cut out of every piece (ERROR_PATTERNS 50), 2011 MJ 52/61 had no
  mark scheme at all because the question number is printed '1.' (51), map prefixes matched against our own table (52),
  rows sorted by sub-part and not only by letter (53, MS_TABLE_RULES 19), `dupes` after any single-paper rebuild (54).
  Approved years moved in 3 questions only, all improvements: 2004 ON 06 q5 (2 pt of ink kept), 2005 MJ 05 q4 and
  2005 ON 05 q3 (row order). All three are in round 26.
- 2026-11-11: batch 1 (2002-2004, 25 papers) APPROVED. Round 22 closed (21 wrong, all mark-scheme layout -> MS_TABLE_RULES 16).
  Batch 2 (2005-2007, 30 papers) built + fixed (ERROR_PATTERNS 17-22); round 23 closed (11 wrong -> fixed); 2005-2007 APPROVED.
  Batch 3 (2008-2010, 56 papers) APPROVED after rounds 24-25 (fixes ERROR_PATTERNS 31-49: MS rows by meaning, question order, spacing, side notes, stacked codes). All 2002-2010 rebuilt; ms_align list empty; golden 0 changed cuts. Next (new chat): 2011-2012, its round re-shows the 20 round-25 fixes.
- Batch 1 = 2002-2004 (25 papers: 01 MCQ, 02 core, 03 extended, 05 practical test, 06 alt. to practical). APPROVED (round 22).
  Pipeline fixes made (golden: 0 changed cuts; 2013-2026 untouched): pre-2009 paper types (02 = core theory, 03 = extended;
  was read as MCQ), mark-scheme total from "MAXIMUM MARK" (pre-2009 only), practical-test (05) mark scheme parser
  (`ms.practical_rows`, one row per question, marks from "TOTAL n"), scanned MS (2002 ON: no false "no mark scheme" flags),
  2002 ON 05 (answer booklet pages dropped, "Question 1" headings, totals read by eye: SCAN_TOTALS/SCAN_QMARKS in run.py),
  figure crop rising past beside-text, invisible text is no caption, "For Examiner's Use" heading + drawn rule removed,
  footer code `0625/1/O/N/02`, blank page with copyright note, CMYK pictures black in browsers (render.fix_cmyk_images),
  MS label "10(a)" as one word. checks: 25 papers, 0 blocking, 9 flags (all looked at: 32 MCQ sets side by side = fine).
- 2026-11-11: F/C (target grade) column removed from old Paper 2 mark schemes (clean.strip_tier_column, Dhruv).
  Round 22 (33 items, 8 flagged) on the review page (portal.json review_url; closed rounds 9, 10, 21 removed from the page).
- DONE (was open for batch 1): old mark schemes now in our table layout (MS_TABLE_RULES 16-18, rounds 22-25).
- Known gaps (no fix possible): 2002 ON: paper 01 has no mark scheme file (no MCQ answers); other 2002 ON mark schemes are scans (page pictures); 2010 MJ variants 13, 23, 53 have no mark scheme file.
- GitHub build note: `bank.yml` "sessions" step runs `checks.py` with ids without `0625/` so it checks nothing; run checks locally.

## v5 prototype (2026-11-03) — waiting for Dhruv's approval
- Hourly task `trig_0173DCrQWm76nnTXrW52TPjC` stays OFF. `review/backlog.json` `running_since` is a stale lock from a
  crashed run (00:06 IST); not cleared yet (Dhruv asked to have it explained first).
- Built on the pilot papers only (2014 MJ 21/51/52/53/61/62/63, 2014 ON 31/51, ...): new `pipeline/store_v5.py`,
  `renumber.py`, `store_view.py`; `store.py` schema 5 (caption = layout text, tagged numbering roles, answer bands,
  tables as text via `store_options.table_picture_reason`, `caption_masked` when drawing ink shares the caption row).
  Question-bank view / print view / renumbered worksheet work. `golden.py check`: 0 changed cuts (2014 MJ 52 q04 now cuts Fig 4.1).
- Rules from Dhruv for the bank view: remove working space and full dotted lines; keep dots inside a sentence, the last
  answer line with label/unit, tables to complete, grids.
- NOT done until approval: rebuild of the other years, review page upgrade (H), BACKLOG.md update, hourly task back on.
- Known gaps: practical mark schemes are one block per question; MS row labels like "(a)(i)(ii)" not relabelled; "°C" glyph in
  some 2014 mark schemes looks odd; 63 q02 Fig 2.1 crop edge includes the neighbour's label leader (cut issue).

## Portrait mark schemes (2026-11-03) — samples sent to Dhruv, waiting for his OK
- `pipeline/ms_portrait.py`: re-wraps landscape MS rows (2016 MJ+) to 523 pt portrait, column widths by content, header once, picture rows natural size; 97.5% of 9,007 rows wrap, 2.5% scale to fit. Rules: docs/MS_TABLE_RULES.md.
  Not yet in `store.py build`. Details and next steps: docs/CONVERSATION_LOG.md (last entry).

## Done
- 2026-10-29: 134 PDFs (0625 Physics, Feb/Mar 2025 to May/Jun 2026) in `raw/`.
- 2026-10-29: Pipeline v1: watermark removal, question/part splitting, exact SVG pieces, figures,
  mark-scheme linking, test-paper builder. 66 papers → 1,200 questions; every paper's marks match its cover.
- 2026-10-29: Review round 1 (57 items): 48 ok, 9 wrong. All 9 were dashed lines/hatching + 1 figure crop.
  Cause 1: review previews were rasterised by MuPDF, which ignores SVG `stroke-dasharray`; the SVGs
  themselves were right. Previews now rendered with Chromium. Cause 2: MCQ figure finder cut figures
  (zero-width lines ignored by fitz Rect union; hatch-pattern cells reported at fake positions; vertical
  gap limit). Rewritten: prose lines separate figures, labels attached, invisible ink dropped
  (pixel check), fraction-bar-only clusters ignored.
- 2026-10-29: Storage reorganised into `bank/` (one folder per question: JSON + question/, figures/,
  markscheme/ SVGs), `bank/index.json`. Cloudinary public id = `question_bank/` + path inside bank/.
  MongoDB: database `question_bank`, collections `papers`, `questions` (our format, not QuestionV2 —
  Dhruv adapts the website). Only approved papers (`review/approvals/<paper>.json`) are synced.
- 2026-10-29: Daily scheduled Claude check set up (docs/DAILY_CHECK.md, `pipeline/check.py`,
  `pipeline/approve.py`). All 66 current papers approved.
- 2026-10-29: `.github/workflows/bank.yml`: upload PDFs to `inbox/` from phone → filed to `raw/` →
  processed → committed → Cloudinary + MongoDB. Full re-run takes ~3.5 min.
- 2026-10-29: **2015–2024 added**: 477 papers (Feb/Mar 2015 – May/Jun 2026), 8,624 questions. Every
  paper's marks match its cover; pixel coverage 0 lost ink on 6,545 pages; no footer/barcode/notice text
  inside any piece; no overlapping pieces; 59 papers (one per year x paper number) sampled visually.
  Old-paper support: 2015 numbering, standard totals (no cover total before 2020), rotated/landscape and
  column-format mark schemes, two-column MCQ keys, erratum pages, A3 and 612x859 pages scaled to A4,
  mark schemes drawn in clipped pieces (text rebuilt from characters), MS label typos ('9b(i)',
  '(b)(ii)', '7(a)((i)', '3(b)(i)1.', '(h)(l)' ranges), centred 'Question N is on the back page.' notices.
  Review queue: 34 items, all genuine Cambridge labelling differences between paper and mark scheme
  (e.g. paper 2(b)/(c) = MS 2(b)(i)/(ii)), 1 erratum, 1 question removed by Cambridge (2024MJ_21 q14).
- 2026-10-29: **Editable layer** (`pipeline/editable.py`, run by run.py): `content` blocks per node:
  text (HTML b/i/sub/sup, LaTeX `\(\frac{}{}\)`), lists, tables (real cells), figure refs, answer
  space, marks, MCQ options (text, options table, or "drawn in the diagram"). Exact SVGs stay the master.
- 2026-10-29: **Review website** `site/` → GitHub Pages (`.github/workflows/site.yml`), pictures from
  Cloudinary; "Report a problem" opens a GitHub issue labelled `review`.
- 2026-10-29: **PDFs to GitHub Releases** prepared (`pipeline/raw_store.py`, `.github/workflows/raw.yml`,
  branch `incoming-raw`); new PDFs are git-ignored in main.
- Review page: https://claude.ai/artifact/LGic38rQwKjkZze9jL1zmq — round 1 feedback in collection
  `feedback`, round 2 (9 fixed + 15 new MCQ figure checks) in `feedback_r2`. Doc id = question id.

- 2026-10-30: **Professional flow** (agreed with Dhruv, portal option A, twice-daily check, editable = text
  only): `upload.yml` (PDFs on an upload branch → Releases → process → checks → batch → main), batch tracker
  (`batch.py`, stages derived from files), automatic checks (`checks.py`: marks, coverage, page furniture,
  figure crops, editable-text score; figure/text are warnings), golden set (20 papers, `golden.py`),
  approvals and Claude checks tied to a cut hash (re-runs keep them when the cut is unchanged), review rounds
  (`review_round.py` + `site/review/index.html` on the review page), website Batches tab, `docs/UPLOAD.md`.
  Figure crops rebuilt from printed ink (tight ink + grow along lines); captions stay with their figure.
  All 477 papers: marks match, coverage 0, 0 blocking problems; 46 crop + 58 text warnings (of 8,624 questions,
  editable text mean 99.9% of printed words).

## Waiting on Dhruv
1. (done 2026-10-29: all 983 PDFs in Releases.)
2. Turn on GitHub Pages (Settings → Pages → Source: GitHub Actions) for the website.
3. Review round 3 (90 questions, review page link in review/portal.json). Round 2 was replaced by it.
4. May/Jun 2026 variant 7: mark schemes 17 and 27 exist, question papers missing.

## Next
- 2016-2019 full check-up done (2026-11-05): 2016 FM - 2020 ON COMPLETE (2026-11-06): all MS in our table (old portrait ones too), all approved = final check in git (MongoDB paused until everything is done). 2022-2026 built ahead on GitHub. 2021, 2022 and 2023 approved (round 18 closed, fixes in all years). 2013 MJ - 2026 MJ ALL FINAL in git (round 21 closed 2026-11-09; 2013-2016 FM old MS in our table). Not done: 2002-2012 (scope to confirm with Dhruv: only 7 test papers built), then cleanup (old figures in git/Cloudinary), MongoDB push of everything (sync is paused in bank.yml), symbol library, 2017 MJ qp_11 missing. New chat: start from docs/NEXT_CHAT.md. Known: 2019 ON 41 q9(a)(ii) hatched circles plain. Then 2022, 2023 ...; the older years 2013-2015 FM also need the old-portrait MS conversion (ms_layout._old_rows) when they are done; after his answers + fixes approve the remaining 2016-2019 papers, then 2020 under the new plan (build -> I check flags -> short round -> approve).

1. Daily check: read Dhruv's round 3 answers (`feedback_r3`), fix anything marked wrong, approve the 2015–2024
   backlog by the rule in docs/DAILY_CHECK.md §6. 40 flagged questions did not fit round 3 (mostly editable-text
   warnings): they go into round 4 once round 3 is closed.
2. Website issues (label `review`), fix anything wrong.
2. Topics/subtopics/keywords from the 0625 syllabus; alt text for figures.
3. Other subjects (Chemistry, Biology, Maths), then AS/A level, IB.
4. Test-paper builder on the website (reads MongoDB `question_bank.questions`).

## How to run
    pip install -r requirements.txt
    python3 pipeline/raw_store.py fetch               # original PDFs from Releases
    python3 pipeline/run.py                          # all papers (~27 min for 477)
    python3 pipeline/run.py 2025-MJ/41               # one paper
    python3 pipeline/build_test.py out.pdf 0625_2025MJ_41_q01 0625_2025MJ_41_q05:c --ms
    python3 pipeline/coverage.py                     # check nothing on the pages was missed

## Daily check log
One line per run: date, pending papers checked/approved, feedback handled, fixes, notes.
- 2026-10-29 (setup): 66 papers approved by hand after the full check. Review round 2 published, not yet answered.
  Safe push (`pipeline/push.sh`) + CLAUDE.md added so the Action, this chat and the daily check never clash.
  Action runs fail at the MongoDB step until Dhruv adds the secrets (expected).
- 2026-10-29 10:xx IST: secrets added. Cloudinary rejected 62 SVGs ("Resource is invalid") = every SVG with
  >=1000 <use> (one per glyph). render.limit_uses: drop empty-glyph uses, inline glyph paths above 900.
  Pixel-identical (Chromium, 122 files). All 66 re-approved. Run logs are not readable from Claude's
  workspace: scripts report via GitHub annotations (gh api .../check-runs/<job>/annotations).
- 2026-10-29 14:xx IST (chat session): 2015–2024 processed (see Done). 2025–26 re-approved (66): only
  whitespace at cut edges, notices/barcodes excluded, better MS codes, tighter figures, editable layer.
  411 older papers pending for the daily check. Cleaned-PDF cache now also rebuilds when clean.py changes.
- 2026-10-29 22:xx IST: figure-crop fix (axis titles / centred labels were taken as prose, so 63 of 3,483
  figure crops were cut); full re-run, all checks clean, 2025–26 re-approved (question pieces unchanged).
  2015–2024 PDFs pushed to branch `incoming-raw` → Releases. Daily check paused while Dhruv and Claude agree
  the batch/portal plan (portal A: Pages + Claude review page; twice-daily check; text-only editable layer).
- 2026-10-30 00:xx IST (chat session): new flow built (see Done). 2025–26 re-approved (66, cut hash stored).
  411 older papers at 'auto checked'; Claude-checking them via overview images, newest first.
- 2026-10-30 12:xx IST (chat session): Claude check of all 411 backlog papers (overview of every page, newest
  first). Pipeline fixes found by it: a lone '[n]' printed level with the next label is now cut below the mark
  (+ check `piece: mark at the top`); 'Question continued on next side' is page furniture; a part label printed
  in the question-number column ('(e)' on 2020 FM 52 p4) is accepted when it is the next letter; figure crops:
  bullet lists, table captions under the table, key text ('= positive particles'), cells of ruled tables,
  split prose rows ('… × 10⁶' + 'km.') and caption-only crops fixed; crops never reach past their piece.
  Full re-run (JOBS=2, ~23 min): 477 papers, 0 blocking, golden 0 changed cuts; 21 papers re-cut (11 visibly,
  each looked at again), 2025 MJ 42 re-approved (0.3 pt shift). 411 papers recorded `claude_checked`.
  Review round 3 published (90 items: 72 flagged + 18 spot checks; `--max 90` keeps a page version under 511 files).

- 2026-10-30 22:xx IST (chat session): question-store experiment (`docs/STORE_DESIGN.md`,
  `pipeline/experiments/qstore.py`): per-part layout units + figure files, MS rows as text, duplicates stored
  once. Bank fixes found by it: glyphs crossing a piece edge were cut away (render.py, 687 SVGs better, cut
  hashes unchanged); side-by-side figures split by caption; 'Fig. n' inside a table cell is not a caption.
  Full re-run: 477 papers, 0 errors, golden 0 changed cuts. Critical store test: 23 papers, 1,612 units,
  9 above 1% pixel difference (all explained: font-width '1', one italic letter, one MS tick past its row).
  Waiting for Dhruv's go-ahead before the pipeline switch-over. Cloudinary upload paused (over credits).
- 2026-11-02 (chat session): question store is now the pipeline. `pipeline/store.py` (+ store_units, store_options,
  store_text) builds `store/` from every cut: layout units, figures per label at true size, MS rows, MCQ options
  (table rows / one figure per option / text), tables as text, duplicates once, no empty meta. run.py builds it;
  the Actions verify it (review/store/<paper>.json) and feed differing pieces into review rounds. SVG pieces
  removed from bank/ (1.8 GB -> 94 MB, `strip_svgs.py`), cut hashes unchanged (golden 0). MongoDB and
  Cloudinary steps paused until all years are finalised. Site and review pictures draw from store/.
  2002-2014 PDFs (qp+ms, 434 + 153 renamed/split by `old_papers.py`) in Releases; backlog in
  review/backlog.json, hourly run docs/BACKLOG.md (scheduled task trig_0173DCrQWm76nnTXrW52TPjC, enabled
  after the first full verify). Older-paper fixes: component ids 0625_2005MJ_03, old MS label columns,
  stamp images removed (clean.py), scanned MS kept as page pictures (ms_scan).
- 2026-11-02 12:05-13:00 UTC (hourly backlog run): round 3 closed (17 of 90 answered, open >3 days; 2 wrong,
  both fixed: 2015 ON 51 q1 side-by-side figure split now ignores a third figure's ink (also better crops for
  2017 MJ 53 q2, 2022 FM 42 q3); 2015 ON 51 q4 Table 4.1 is already text in the store). 2015-2024 papers can now
  be approved by DAILY_CHECK §6; round 4 (40 leftover flagged + fixed items) not yet made. Backlog 2014 processed
  (30 papers, batch b20261102-1259, state claude_check): fixes 'Turn over for Question n' = page furniture,
  '(b) (i)' on one line with a tall fraction = one cut (no sliver). 2015-2026 extract output unchanged
  (all 477 compared), golden 0 changed cuts. Next run: overviews of the 30 2014 papers, then round 4.
- 2026-11-02 13:39-14:25 UTC (hourly backlog run): 2014 Claude check: overview of all 30 papers looked at; 27 ok, 3 needs_fix:
  figure crop starts on a prose row that an inline fraction splits ('one tenth (1/10) of …' in 2014 ON 11 q32 = ON 12 q24;
  'ρ = m/VA' with VA hanging below the line in ON 62 q1(a)(iv)). Fix drafted, not committed to the pipeline:
  pipeline/experiments/prose_rows_wip.patch (layout.split_prose_rows; mcq_figures with ends=False). Compared over all 514 papers:
  pair rule (mcq) changes only the two 2014 crops + 2018 FM 12 q38 (crop no longer includes the stem, but the store then keeps
  q38's options as one figure instead of optA-D: check before accepting). The 'end piece' rule cut option D off 2024 ON 22 q1 and
  the find_figures use changed 3 caption-only crops (2021 ON 63, 2023 ON 61, 2020 MJ 51): not used. Round 4 not made yet.
  Store 'differ' items in 2014 are MS rows with 1-2.6% extra ink (0 missing).
- 2026-11-02 14:44-15:40 UTC (hourly backlog run): 2014 crop fix finished and in the pipeline: MCQ figures use
  layout.split_prose_rows (pairs only: 'one tenth (1/10) of …' printed in pieces is prose); find_figures counts a short
  denominator hanging below the end of a prose line ('ρ = m/VA') as prose. Compared find_figures over all 2014-2026 question
  papers: only 3 crops change, all better (2014 ON 62 q1(a)(iv); 2021 ON 63 q3(c) and 2023 ON 61 q3(b)(iv) caption-only
  'Table 3.1' crops no longer take the 'hO' denominator); mcq rule: 2014 ON 11 q32 = ON 12 q24, and 2018 FM 12 q38 (stem was
  inside the option drawings; now the stem is text and the options are one figure, options_on_figure). Golden 0 changed cuts.
  2014: all 30 Claude-checked ok -> round 4 published (70 items, 40 flagged), state your_review. 2013 processed (30 papers, 0 blocking, batch b20261102-1539; 86 figure warnings to look at), state claude_check.
- 2026-11-02 16:00-16:45 UTC (hourly backlog run): round 4 has no answers yet. 2013: older papers have a 'For Examiner's Use'
  column (long vertical rule + heading at the right edge) that figure crops took as drawing ink (crops grew up to the stem line and
  out to the margin): clean.strip_examiner_column removes it (only where the rule and the heading are both found). Scanned all 477
  2014-2026 question papers: none has the column, so their cleaned PDFs are unchanged; golden 0 changed cuts. 2013 re-run: 0 blocking,
  figure warnings 86 -> 1. Claude check of 2013 started: 6 ok, ON 13 needs_fix (q34 MCQ figure crop leaves out the 'insulated
  connecting wire' labels above/below the drawing). Next run: fix that crop, overviews of the remaining 23 2013 papers.
- 2026-11-02 17:13-17:50 UTC (hourly backlog run): round 4 is being answered (2 of 70: 2014 MJ 62 q1 ok; 2014 MJ 51 q1 wrong:
  "Figs 1.1 and 1.2 missing from the figure section"). Cause: side-by-side captions printed as ONE text line ('Fig. 1.1      Fig. 1.2')
  never matched as captions, so those figures were never cropped. Fix: extract.split_captions (one line per caption, placed by
  search_for; also splits the line's ink box in find_figures); when the split figures' drawings are joined (bench line, labels between)
  each caption gets the whole row. checks.py uses the same split. Scanned all 537 2013-2026 question papers: 28 papers have such lines
  (3 in 2013, 3 in 2014, 22 in 2015-2025); all 67 new figure crops looked at (contact sheet + store SVGs in Chromium). Only those 28
  papers changed in bank/ (figures added, caption line left out of question text); golden 0 changed cuts; checks 0 blocking.
  2013 Claude check not continued this run (raw PDF fetch took 9 min). Next: rest of round 4 answers, ON 13 q34 crop, 2013 overviews.

## Own consistent MS layout, year by year (2026-11-03)
- Done: MS cut widened to the real table edge (ms.py); golden 0 changed cuts.
- Done: 2016 MJ re-run, `ms_layout.py` (own frame, header once, Total row), `ms_p` stored, review round 5 published (41 items).
- 2026-11-05: round 5 closed (37 ok, 4 wrong -> fixed). 2016 ON built; round 6 on the NEW review page (portal.json).
- 2026-11-05 13:10: round 6 closed (43 ok, 3 wrong -> option clean-cut rule). 2016 MJ APPROVED (Dhruv). Symbol library: later, after all years (also: drawn ✓/✗ -> text).
- 2016 ON APPROVED. Round 8 = 2017 MJ+ON (strict, risk-based) on review page 2017. Waiting: his round 8 answers, approval of 2017 (FM+MJ+ON), his answer on a standing approval rule. 2017 MJ qp_11 missing. Rounds 8 (2017 MJ/ON), 9 (2018), 10 (2019) on ONE review page (portal.json review_url, button per year). Standing rule: approve a year after its round once wrong items are fixed (2017 FM approved). Next: 2020.


## Usage per year (Dhruv 2026-11-09: track speed and capacity)
Effective tokens = input + 0.1 x cache reads + 2 x cache writes + 5 x output (from the session transcript). Weekly % = Dhruv
reads it in Settings > Usage before/after a year (I cannot see it).

| Years | Dates | Effective tokens (M) | Share of that stretch | Weekly % (Dhruv) |
| --- | --- | --- | --- | --- |
| 2021-2023 | 2026-11-06 | 8.2 | 34 % | - |
| 2024 (+ start 2025-26) | 2026-11-07 | 9.5 | 39 % | - |
| 2025-2026 + round 20 | 2026-11-09 | 6.6 (to 14:00) + round 20 fixes | 27 % | - |
| round 20 fixes + 2013-2015 + round 21 | 2026-11-09 12:30-18:30 | - | - | 15 % (Dhruv) |

- NOT DONE (recorded 2026-11-23): maths 2019 May/June (0607 2019-MJ) - skipped in M3 by Dhruv's choice, PDFs missing; later batch M3b. Also not done: 2002-2012, MongoDB push of everything. (The raster MS redraws and pattern 240 were done 2026-11-24.)
