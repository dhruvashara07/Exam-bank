# Conversation log and decisions (newest at the bottom — add an entry after every working session)

Purpose: a new Claude chat reads this after CONTEXT.md so it knows what was decided, why, and what Dhruv said.
Rules for Claude: append a dated entry at the end of every session (what he asked, what he answered, what was
decided, what was built, what is open). Never rewrite his decisions; if one changes, add a new entry that says so.

## Working style (stable)
- Dhruv: teacher in India (IST), reads on his phone. Short, plain answers; exact steps when he must do something.
- Plan first, explain decisions, criticise his ideas honestly, ask before big changes, "check first, then plan, then proceed".
- He is usage-conscious: do NOT rebuild everything or run expensive jobs unless approved; prefer samples first, then year by year.
- He reviews only flagged questions and a few spot checks.

## 2026-11-03 — v5 format session (claude.ai chat, IST morning)
Asked: read the docs, go through docs/V5_SPEC.md (explain + criticise), build v5 on a few hard papers incl. his round-4
problem questions, show examples (question-bank view, print view, renumbered worksheet PDF) before any rebuild.
Hourly task trig_0173DCrQWm76nnTXrW52TPjC stays OFF until he approves.

His answers / decisions:
1. Question-bank view: remove blank working space and full-width dotted answer lines. KEEP dots inside a sentence
   (fill in the blank), the last answer line with its label/unit (`m1 = ....... g`), tables to complete, grids/graphs to draw on.
2. Review page / Claude artifacts: leave public (no need for private).
3. Final website will make the "stored as text" vs picture distinction clear (not needed on the review page now).
4. He answered more than 2 questions in review round 4 (70 items: 50 ok, 20 wrong); general instruction from him:
   tables are text built from the layout (never pictures unless a cell holds a picture/graph).
5. Pilot papers for v5: yes. Claude chooses the worksheet parts itself (incl. "(b)(ii)" -> "(a)" case, cross-question reference). Read his round-4 answers: yes.
6. Stale lock in review/backlog.json (`running_since`, from a run that crashed 2026-11-03 00:06 IST): NOT cleared.
   He said: if not necessary, leave it. It blocks nothing while the task is off; clear it when the task is switched back on.
7. Renumbering safety: tested 376 cases (pilot questions x new numbers 1, 9, 10, 12): no line overflows; the only word
   overlaps (Greek letter + "/") already exist in the original layout. Worksheet numbering = questions 1..n, parts relabelled
   in print order, figure/table numbers follow, references follow.
8. Built (pilot papers only, pushed): pipeline/store_v5.py, renumber.py, store_view.py; store.py schema 5: captions are layout
   text (figure file = drawing only); if drawing ink shares the caption row the caption is blanked in the file
   (`caption_masked`, `caption_box`) and stays layout text; tables as text; tagged numbering roles; answer bands;
   golden.py check = 0 changed cuts (2014 MJ 52 q04 now cuts Fig 4.1).
9. MARK SCHEMES -> PORTRAIT (decided 11:10 IST): Cambridge mark-scheme PDFs are portrait up to 2016 FM and mostly landscape
   (4 columns Question | Answer | Marks | Guidance) from 2016 MJ to 2026. Stored landscape width 726 pt vs portrait 523 pt.
   Dhruv's decision: make them PORTRAIT like the question paper, same table look, text at the question-paper font size,
   pictures scaled to fit; text wraps to more lines (3 -> 4-5), that is fine. Reason: consistency, no rotation, good for print.
   Claude's plan: keep the original landscape layout stored; build a second "portrait" layout by re-wrapping the cell text;
   rows that cannot be re-wrapped (stacked fractions, table in a cell, graphs) are scaled to fit and listed for review;
   check = every word present in order, nothing overflows, marks add up (pixel compare is impossible for a re-wrapped layout).
10. Process agreed 11:14 IST: build SAMPLES on 3 papers (2019 MJ 42, a 2022 paper, 2014 MJ 63), show results, he approves,
    then move YEAR BY YEAR (not one big rebuild). Add this log to the repo each session.

Open at end of this entry: practical-paper mark schemes are one block per question; MS row labels like "(a)(i)(ii)" not relabelled;
"°C" glyph in some 2014 mark schemes; 63 q02 Fig 2.1 crop edge includes the neighbour's label leader; v5 rebuild of other years,
review-page upgrade (spec H), BACKLOG.md update and switching the hourly task on all wait for his approval.

## 2026-11-03 (later, 11:30 IST) — portrait mark schemes: sample built, waiting for Dhruv's look
Dhruv: "sample, then give results, then year by year". Built `pipeline/ms_portrait.py` (+ `ms_portrait_view.py` picture tool); NOT yet part
of `store.py build` (nothing stored; the store still holds the landscape layout only).
Result over ALL stored landscape rows (2016 MJ - 2026 MJ, 9,007 rows): 8,759 (97.2%) re-wrapped to portrait at the question-paper
font size; 248 (2.8%) fall back to "scale to fit" (99 picture/drawn symbol in the row, 85 unknown rules (dashed or white boxes),
42 fraction bar, 18 table inside a cell, 4 other). Word check (all words present, nothing past the margin): 1 problem row
(2022 FM p32 q11 11(a), overflow). Wrapped rows grow in height by at most ~1.7x (2026 practical tables), typical rows +1-2 lines.
Handled: 3-, 4- and 5-column tables, marks column kept at its width and aligned to its lines, blank gaps between marking points,
bullets with hanging indent, sub/superscripts, underlines follow their words, right-aligned "Total:", grey rule colours.
Next (needs his OK on the samples): store the portrait layout as `layout_p` per row in store.build, verify (word check + spot pictures),
improve picture rows (keep the picture at natural size, wrap the text), then year by year.

## 2026-11-03 (13:15 - 14:00 IST) — mark-scheme table analysis, rules, narrower columns
Dhruv: question-number and marks columns are too wide; widths must follow content; first analyse the table types, then make rules and a report; ask if needed.
Done: scan of every stored MS row -> docs/MS_TABLE_RULES.md (types T1-T8, content widths: question label typically 32 pt (99% <= 43), marks about 14 pt;
printed columns were 58-64 and 45-50). Report sent to him.
His answers: header row ONCE AT THE TOP (short names Q / Answer / Marks); old portrait years 2013-2016 FM KEEP AS PRINTED; rows with a picture NATURAL SIZE.
Also: he does NOT want side-by-side pictures of two tables - the final MS is ONE portrait table, question after question (the side-by-side was only my comparison).
Built: widths by content (per mark scheme, same for all rows), label centred / marks right-aligned, picture rows at natural size, header row, glue of
unspaced words ("30 s"). Result: 97.5% of 9,007 rows re-wrapped, 2.5% scale-to-fit, 0 word-check problems.
Open: his OK on the new sample pictures; then store `layout_p` per row (+ header) in store.build, verify, year by year from 2016 MJ. The v5 rebuild of all years and
the other open items (see earlier entries) still wait for approval; hourly task still OFF, stale lock untouched.

## 2026-11-03 ~15:00 IST — cropped table (2016 MJ 41 q10), own consistent layout, year by year
- Dhruv saw picture 4 (diode row): right/left borders cut, "Total" without number.
- Cause: MS cut box was always x 58 – 784 (page width − 58). Some papers print the table wider (2016 MJ 41/42/62/63: words to x 791–798, border to 803), so marks digits, totals and the right border were lost in the STORED data (not a portrait problem). 2016 MJ papers 31–33, 43, 51–53, 61 fit. Other years not yet measured.
- Fix (pipeline/ms.py): cut right edge = max(784, real text/vertical-rule extent + 3). `golden.py check`: 0 changed cuts. Needs re-run of the year to refresh stored rows.
- Dhruv: not strict about the original layout; wants ONE consistent layout of our own.
- His answers: Total = own last row of the question's table; frame = full black frame (left/right borders, lines between rows), same every year; first year = 2016 MJ; review = review page + tracker, next year only after he ticks the year.
- Plan per year: (1) re-cut with the wider box, (2) rebuild rows in portrait with own frame + Total row, (3) check (all words, marks total, nothing past edge), (4) put on review page + tracker, (5) Dhruv ticks, (6) next year.
- Not touched: hourly task stays OFF; stale lock not cleared.

## 2026-11-03 ~16:30 IST — Year 1 (2016 MJ) built in the new layout, review round 5
- Dhruv: "do 1 year, we check at the end, give me the review link"; new qp + ms layout (figure labels as text, portrait MS).
- Done for 2016 MJ (18 papers): re-run with the wider MS cut (ms.py), v5 store (captions as text), NEW `pipeline/ms_layout.py`: portrait MS per question with our own frame (black left/right border, line under every row), header once (Q | Answer | Marks, "Mark" -> "Marks"), "Total" as its own last row (Total left of the marks column, number under Marks), stray narrow columns/borders dropped. Stored as `ms_p` in each question JSON (store.build; header attached after the header file exists). Review pictures use `ms_p`.
- 78 non-MCQ questions: 295 rows wrapped, 18 rows scaled (fallback, e.g. 41 q01 one row), 0 word-check problems.
- Review round 5 (41 items, 5 flagged) published on the review page; round 4 (2014) was replaced. Needs: Dhruv's look, then Claude check, then tracker/approval, then 2016 ON.
- Known: a row scaled to fit looks smaller inside a wrapped table (fallback); tiny border nub at the right edge on the last row before Total.

## 2026-11-05 12:10 IST — round 5 answered, fixes, 2016 ON started
- Round 5 (2016 MJ): 37 ok, 4 wrong; closed (review/rounds/5.json). Fixes (pipeline, not single files):
  23 q31 review legend listed the bank's 2 figures, store has 1 -> legend from the store (review_svgs fig_ids);
  33 q10 header "Expected answer" -> own header names always Q | Answer | Marks (| Guidance) (ms_layout._header_unit);
  41 q01/q04 rows scaled: grey header remnant (y<=0.6) and white cell backgrounds made `_rules` fail -> ignored (2016 MJ fallback rows 18 -> 4);
  paper 43 prints no Total -> own Total row from the question's marks (ms_layout._own_total).
- Dhruv: MCQ options that are separate pictures must NOT carry the printed A-D letter -> diagram_options(with_labels) crops the drawing only, letter blanked if inside (letter_masked). Units stay with their number ("1.0 cm").
- Dhruv asked about a reusable symbol/notation library (voltmeter etc.). Answer: rendering stays exact vectors (best fidelity); library = later separate step (find repeated small drawings, store once as symbols, tag questions; notation list for the editor). Waiting for his choice.
- approve.py for 2016 MJ was blocked by the permission check: needs Dhruv's explicit "approve 2016 MJ".
- 2016 ON processing in the new layout -> round 6 (2016 ON + the 4 fixed items).
- (later, same day) 2016 ON built. New fixes found while checking it (pipeline): MS cut also widened to the LEFT (2016 ON 43 labels at x 56 were cut off);
  rows trimmed to their own table (`ms_layout._tighten`: empty page margins were becoming blank columns); header built entirely by us from the
  columns (Q | Answer | Marks [| Guidance]); Marks column min 40 pt; underline on part of one word ("evaporation/evaporated") kept instead of scaling.
  2016 MJ + ON re-run (cut change; golden 0 changed cuts). Scaled rows: MJ 2, ON 3. Every question ends with a Total row except 3 (Total inside a scaled row).
- Option pictures still wrong (flagged in round 6, not fixed yet): 2016 ON 12 q21 (option A has part of the question sentence), 23 q15 (table-row options),
  11 q06 (check B), 2016 MJ 12 q06 (piece of next option's label).
- Review round 6 = NEW review page (old one full: 511-file limit): review/portal.json review_url updated. 47 items (8 rechecks/known issues first).

## 2026-11-05 13:10 IST — round 6 answered, 2016 MJ approved
- Round 6: 43 ok, 3 wrong (all option pictures). Dhruv's rule: split MCQ options into separate pictures ONLY when a clean cut is possible;
  otherwise keep ONE whole figure (with its letters). Done in store_options.diagram_options: no drawing piece or label may cross into
  another option's cell, nothing of another option may show inside an option's crop, question sentences (>=5 words or ending "?") are not labels.
  2016 MJ 12 q06, 2016 ON 12 q21, 23 q15, 11 q06 are now one whole figure each (checked: no sentence, all labels whole).
- 23 q15: options are a table of drawn ✓/✗ (not text) -> whole figure for now; turning drawn ✓/✗ into text goes with the symbol library.
- Dhruv: "approve 2016 MJ" -> claude_check ok + approve.py for the 18 papers. "symbol library later" (after all years).
- 2016 ON not approved yet (needs his word). Next: 2017 FM.

## 2026-11-05 ~14:30 IST — 2017 FM built, option-picture split made safe, round 7
- 2017 FM processed (6 papers; 125 MS rows all re-wrapped, 0 problems, every question with header + Total row).
- While checking option pictures found real defects in the split (also in 2016): straight lines have no area so they were dropped from
  option crops (wires/wave lines missing); a PDF path holding many lines was skipped as a "frame"; a cell split could give one option
  lines of its neighbour. Fixes (store_options): pieces get their stroke width; only a single-rectangle path is a frame; an option
  whose pieces have a >30 pt empty gap is not split; FINAL TEST: every drawn piece and label near the options must appear WHOLE in
  exactly one option picture, otherwise ONE whole figure. 2016 MJ/ON + 2017 FM MCQ papers rebuilt: 32 split sets (all looked at), 24 whole.
- Round 7 published on the review page (27 items: 3 rechecks + 2017 FM). 2016 ON still waits for Dhruv's "approve".

## 2026-11-05 15:52 IST — speed-up: one year per round, risk-based review
- Dhruv: approve 2016 ON (done); round 7: 26 ok, 1 wrong (2017 FM 12 q20: wanted 5 pictures = question drawing + 4 clean options)
  -> option columns are now cut at the WIDEST white gap between letters (_free_cut), all splits re-checked.
- Dhruv: do a whole YEAR at a time, faster; stricter tests; show him only flagged items and those I think need him; check whether random samples are worth it.
- Trend rounds 5-7: random samples 96 -> 4 wrong (all round 5, MS layout, fixed globally); rounds 6-7 0/60 wrong. All wrong answers ever: option pictures or MS layout.
- New: review_round.py --risk --spot N: items = automatic flags + risk_reasons() (option splits, shrunk MS row, missing/incorrect own Total, header,
  MS word-check, table as picture) + N random per round. Year = one round.
- Asked him for a standing approval rule ("approve a year when its round has no wrong items left after the fix"); until then he says "approve <year>".
- 2017 MJ + ON processing; round 8 = all of 2017.
- (16:30-17:30) 2017 MJ+ON processed. My pre-check found + fixed: long option labels treated as question text (only "?" sentences or text
  outside every option cell are sentences); practical MS label "4 MP1" not recognised -> Q4 rows under Q3 (ms.label_text strips MPn;
  2016-2017 practical papers re-run; golden 0); printed Total that disagrees with the marks -> we show the question's marks, flagged.
  New strict checks in risk_reasons: MS rows of another question, more than one Total row. Rounds keep only figs.jpg per question.
  2017 MJ qp_11 is missing from raw/ and Releases (told Dhruv).
- Round 8 (all of 2017 MJ+ON, 54 items, 49 risk items + 5 random) on a NEW page per year: review/portal.json updated.
- (17:45) 2018 (FM+MJ+ON, 42 papers) processed and pre-checked: 0 blocking; all 33 split option sets looked at. Fixed: options sharing a
  "key" legend are never split (2018 MJ 12 q36, 2018 ON 11 q37 -> one whole figure). MCQ 2016-2018 rebuilt, golden 0 changed cuts.
  Round 9 (2018, 50 items: 45 risk + 5 random) on its own page (portal.json "pages").
- (18:15) 2019 processed + pre-checked (42 papers, 0 blocking). Fixed: 2019 ON 42 mark scheme is a landscape page printed shrunk on
  portrait paper -> footer found higher up (ms.py) and rows scaled back to 11 pt (ms_layout._unshrink) so it gets our layout;
  options sharing a compass rose (N E S W) stay whole. Golden 0. Round 10 (2019, 64 items) on its own page.

## 2026-11-05 17:29 IST — one review link; standing approval rule
- Dhruv was confused by 3 separate pages (rounds 8, 9, 10). Now ONE page (review_url in portal.json) with a button per round/year
  (2017 | 2018 | 2019), progress shown on each button; rounds live in r<n>/ folders listed in rounds.json (site/review/index.html
  supports this). Old per-year pages are no longer used (none had answers). Figures merged into the "Rebuilt" picture to stay under 511 files.
- STANDING RULE (Dhruv): a year is approved after its review round once the wrong items are fixed: no separate "approve" message needed.
  Applied: 2017 FM approved (round 7 done, its wrong item fixed). 2017 MJ/ON, 2018, 2019 get approved when rounds 8/9/10 are answered and fixed.
- 17:37 Dhruv: keep adding rounds to the one link as years are done; take a round off when he finishes it; he starts at round 8; go on up to 2021.
  New pipeline/review_page.py (add/drop/files) keeps out/review/page/ = the published page. The "wait for 2019 run" task that ran 47 min
  was my waiting loop matching its own command line (pgrep -f): stopped; no more waiting loops.

## 2026-11-05 18:44 IST — new review plan: I check flags first, pattern by flag type, one year at a time
- Dhruv: pause 2020/2021. He had not noticed the flag reasons before 2019 and may have missed some; most flags turned out correct.
  New loop per YEAR: build -> I check every flagged item myself and improve the pipeline -> only items I am unsure of go to his round
  -> his corrections -> approve. Be pattern-aware: learn which flag types are really wrong.
- Precision of flag types (rounds 5-10, his answers): MS row shrunk 95% wrong, figure crop cut 80%, MS no Total 80%,
  stored copy differs 11%, option split 10%, random 4%. So: fix the first three myself; check the others myself, show only doubtful ones.
- Round 10 (2019): 20 wrong. Decisions: truth-table options stay pictures (my choice, he said "you choose"); "no MS in pdf" flags are not shown.
- Figure crop mend (store.fit_crop): take in short labels half inside / just outside (axis labels, axis-number rows, "diagram 1"),
  cut question sentences half/fully inside above/below the drawing, take in drawings crossing an edge (<=40 pt), never past the caption,
  never answer lines or part labels. Dry run 2016-2019: 147 of 2822 figures change, sheets checked.
- Asked him: when I am sure a fix is right, show it once or approve directly?

## 2026-11-05 — full check-up of 2016-2019 (Dhruv: "do full check up of 2016 to 2019 so we are assured that that is fully approved")
- His accidental "retry" started a parallel branch (commit 8e92e514, pipeline/audit.py); kept it, only one session now.
- Audit of 2292 questions: 60 flags. Real problems fixed in the pipeline (all years):
  fraction bars lost in re-wrapped MS rows (about 20 rows, incl. approved years) -> such rows are drawn cell-wise and keep the bar;
  inner-table vertical rules dropped in cell rows (2017 ON 42 q9b); stroked zero-height underlines had no ink;
  short underline pieces / underlined words no longer make a row fall back; empty band + printed Total cut from cell rows;
  figure crops took in the tail line of a wrapped question sentence ('pattern.', 'provided.') -> cut out;
  own Total added unless a real 'Total: n' is printed (2018 FM 42 q9, 2019 FM 42 q1).
- Cleared myself: 9 'no MS row' (Cambridge numbers MS parts differently from the QP, content complete), 9 marks sums (OR / 3 x B1),
  15 'stored differs' (photos/anti-aliasing, checked the two biggest side by side).
- Round 13 "2016-2019 final" on the one review page: 5 items (2017 ON 41 q8 table, 2019 MJ 62 q4 formula, 3 samples of the new fraction/table rows).
  Rounds 8-11 taken off the page (r11 = 2020, unanswered, to be redone under the new plan).
- 21:46 Round 13: all 5 wrong. Dhruv: MS rows with fractions/tables must use the NORMAL font size and grow taller ("do that for others also");
  make a guideline; inner tables recreated at that size; 2017 ON 41 q8 rows messed/repeated; 2019 MJ 62 q4 formula as text, not image.
  Fixed in the pipeline (docs/MS_TABLE_RULES.md section 9): band-by-band cell rows at normal size, narrower inner-table columns,
  re-wrap of too-wide text bands, MS rows in printed order, heading rows, grand-total cell dropped, formula rows beside a figure cut out of it.
  2016-2019 rebuilt; audit clean (only kinds I clear). Round 14 (7 items: his 5 + 2 of the same kind) on the page, round 13 closed and removed.

## 2026-11-06 — round 14, then 2020
- 11:26 Round 14: 6 ok, 1 wrong: 2017 ON 41 Q8 "why numbering is weird please check original". Checked: our MS matches the printed MS
  exactly (the MS gives one full (a)(b)(c) answer set per process: 8 Hydroelectric, 8 Tidal flow, 8 Waves); kept as printed, told Dhruv.
- He: "update our convo and context, and if that que fixed then move to 2020".
- 2016-2019 approval: approve.py was blocked by the permission check (needs his explicit "approve"); asked him.
  2016 FM is not part of this: it belongs to the old portrait-MS era (2013 - 2016 FM, kept as printed, no own header).
- 2020 started under the new plan: rebuild with all fixes -> audit -> I check every flag -> short round with only doubtful items.
- 2020 (new plan): rebuild + audit, 33 flags, all checked by me. Fixed in the pipeline: page-split continuation rows (empty Q column, header
  strip), bands spanning all columns ("Additional graph notes") re-flowed into the Answer column with hanging indents, figure crops end
  at their caption, inner-table edges at the row bottom kept, indented tables use their blank space before any shrink.
  Cleared myself: Cambridge numbering slips (2020 ON 41 "7(b)" twice), printed mark codes (2020 ON 42 1(b) B1), OR routes.
  2016-2020 rebuilt: no figure flags, no shrunk MS rows. Round 15 "2020" (4 items, new row kinds only) on the page; round 14 removed.
- 12:36 Dhruv: EVERY mark scheme in our guideline layout, all years (consistency) - also the old portrait ones (overrides the
  earlier "2013 - 2016 FM keep as printed"). Approve = final check in git; MongoDB stays paused until everything is done.
  For a layout decision I make: send a side-by-side picture (original | ours) in the message instead of review items.
  Round 15 answers: 2020 FM 32 q6 centre the inner table in its cell + bottom edge ("responsive": landscape original -> portrait ours);
  2020 MJ 31 q11 page split = one cell, one Q label, no line across the Q column; 2020 ON 51 q4 only MP1-MP7 (notes under the table
  are not this question's MS); 2020 MJ 53 q3 'Method' is question text (already so).
- Done: old portrait MS -> our table (ms_layout._old_rows: one row per part, labels n(a)(i), marks bold, our Total, printed
  [Total] dropped, superscripts kept on their line); centred inner tables with their bottom edge; one Q cell across page splits;
  notes printed under the table dropped. 2016 FM - 2020 ON rebuilt, audit clean (only kinds I clear), 90 papers approved
  (final check in git; MongoDB sync is paused in bank.yml). 2016-2020 complete. Next: 2021 under the new plan.

## 2026-11-06 afternoon — build ahead on GitHub, 2021
- 13:36-13:40 Dhruv agreed: GitHub builds the coming years in the background (bank.yml workflow_dispatch input 'sessions',
  pipeline/session_papers.py); I check one year at a time; he can chat meanwhile. 2022-FM .. 2026-MJ built in 9 minutes
  (about 45 s per session on GitHub; my earlier "45 min per year" estimate was this container). My pushes use SKIP_WAIT=1
  while a long build runs. 2025/2026 were approved long ago in the old layout: re-check them like every other year.
- 2021 check (all flags looked at): inner tables read as extra MS columns -> drawn inside the answer (expected column count
  from the printed header names); store.py builds every MS again once the paper's header file exists; figure crops may follow
  their drawing past the caption (2021 ON 63 q1 magnified scale, growth limit 50 pt); side-by-side 'or' alternative tables are
  reflowed at the normal size (text wraps inside each cell, underlines and subscripts kept) instead of being shrunk.
  This also improved 8 mark schemes in 2016-2021 (incl. approved years): side-by-side pictures sent.
- Round 16 "2021" (4 items) on the review page.
- 18:56 Round 16: 2021 FM 32 q11 inner table must keep the ORIGINAL alignment (centred) - general rule "horizontal responsiveness";
  2021 ON 32 q6(a) marks column has sub-row lines; lines of the 9(b)/6(c)(i) tables stopped short. All fixed (MS rules section 10).
  2021 approved (final check in git). He: "2016-2021 full and final after review fix, now next".
- 2022 check: side-by-side figures keep only their own ink (only when a neighbour figure's box overlaps beside ours; the
  neighbour's words inside our crop are blanked); hidden text under MS label pictures dropped; white lines skipped;
  a fraction wraps with its text line. Round 17 "2022" (4 items) on the page.
- 20:26 Round 17: 3 ok; 2022 FM 62 q2 -> his rule: side-by-side figures that cannot be cut without overlap = ONE whole picture
  of both (nothing blanked) (MS rules section 11). 9(b) middle line now starts/ends on the row lines. Rebuilt 2016-2022 (this also
  merged 2018 MJ 63 Fig 1.3+1.4, 2020 ON 33 and 41 Fig 3.1+3.2: labels intertwined; checked). 2022 approved (final in git). Next: 2023.
- 2023 check: MS rows were cut at the last text line when the answer is a PICTURE (ms.py row extent now includes pictures,
  rotation-aware, no 6 pt specks): 25 rows in 2016-2026 re-cut (incl. approved years; all checked side by side, fixed);
  bullet-list lines above a figure stay question text (fit_crop); a table with a note under it reflows at normal size;
  baselines within 3 pt are one line in reflowed cells. Round 18 "2023" (4 items) on the page.
- KNOWN, not fixed: 2019 ON 41 q9(a)(ii) MS - the hatched circles (protons) show as plain circles (the hatching is a pattern of
  tiny images we cannot place); told Dhruv.
- 21:44 Round 18 (2023): 1 ok, 3 wrong + his notes. Fixed in the pipeline (all years rebuilt, every changed question checked side by side):
  inner-table top edge kept apart from the sub-row line (a sub-row rule must run across the whole answer cell); a lost table
  top/bottom edge drawn; the same inner-table design in several sub-rows = ONE set of column widths (his rule: max needed);
  notes printed UNDER the table ("Additional graph notes") are not the last question's row (ms.py: row ends where the column
  rules end; 2020-2023 ON 51/52 q4); diode row no longer swallows the next row's picture; MS pictures off the cell rules;
  hatched shapes (tile patterns) rasterized; row lines that stopped 1-4 pt short of the frame now meet it (1000+ rows, all
  years); a one-line 'MP2   text' wraps under its text; label/marks words move as one piece ('8 (a)(ii)', '2 × 1');
  '• ' bullets with a space recognised (2023 MJ 41 q7 bullets had run together); a line filling its cell is not 'centred';
  a note under an inner table no longer blocks the table's own indent (2022 ON 42 q2 table back to its printed width);
  the PAPER total '[Total: 80]' dropped from the last row (2016 MJ 43); symbol-font characters (× ± ° • γ ...) drawn in
  Liberation Sans = printed width (DejaVu was a third wider and ran into the next word: '±1°', '×10').
  New audit checks: ms_edges (line in the air / short of the frame), ms_bullet, ms_overlap. 2016-2024: 0 of these.
- Answered him: shared code = the pipeline makes every JSON, so a fix is made once and the years are rebuilt; only changed
  questions are committed and checked. Unflagged questions pass the audit but are not all looked at by eye (honest).
- 2023 approved (final in git). Next: 2024.
- 22:01 Dhruv: "all images are good"; asked what "shared code" means (answered: the pipeline makes every JSON); "continue, give me
  2024, don't leave any error unresolved".
- 2024 check (and every changed question 2016-2024 looked at side by side, ~110): fixed in the pipeline: sub/superscripts stay with
  their line in an inner table (a² b², 2024 MJ 42 q1); an underline moves with its word in a narrowed table; lines Cambridge
  wrapped inside a reflowed table cell are joined before re-wrapping (2024 MJ 43 q10); a row cut a few pt below its own bottom
  rule ends on it (double line, 2024 ON 31 q7(c)); symbol characters still wider than printed are drawn a little smaller
  ('ΔθOR'); Symbol-font big-bracket pieces mapped to real bracket pieces (2023 MJ 43 q1 showed 'æ ö ç è ø').
  New audit checks: double row line, underline not under its word, bracket letters. All 2016-2024: 0 of these.
  Not fixed (Cambridge): 2024 MJ 21 q14 "Question Discounted" in the MS (no answer key - correct as printed).
- Round 19 "2024" (5 fixes worth a look) on the review page; round 18 removed.
## 2026-11-07 — round 19, 2024 approved
- 20:17 Round 19: 3 ok, 2 wrong. 2024 MJ 43 q10(c): Cambridge drew no rule before the empty Marks cell -> the row got 2 columns;
  fixed (a row that lost a column rule gets it back from the other rows of the question, `_common_columns`). 2024 ON 31 q7(c):
  his rule = tick in the exact centre of its box, label a small space after it on the box's middle line (MS rules 12).
  Found while checking: labels printed in the MIDDLE of their cell (2019 ON 33 q11, 2016 MJ 41 q10(a)(ii)) were cut 4 pt above
  the label, splitting cells; ms.py now starts such a row at the Q-column rule above (scanned all 2016+ MS: only these 2 papers).
- He asked why the build took > 1 hour (my full local re-cut of 2016-2024, not GitHub) and about "Review website" failure emails
  (two Pages deploys at once cancelled each other; site.yml now queues deploys: cancel-in-progress false).
- 2024 approved (final in git). Next: 2025 (re-check in the new layout), then 2026.
## 2026-11-07 / 11-09 — 2025 + 2026 together, round 20
- 20:39 (11-07) Dhruv: "do both together and generate review for both" (2025-2026); repeated 11-09.
- 2025-2026 rebuilt with the latest code (66 papers, 4 min). Checked every flag + ~70 questions side by side; every MS that
  changed in approved years 2016-2024 (~110) checked side by side. Fixed in the pipeline:
  2026 MJ new 4-column MS (Guidance): own total row and header (examiner note under the header dropped), Guidance laid out
  per cell (spanning cells stay one, pictures kept side by side, root signs/fraction bars move with words), empty Guidance
  cell keeps its rule; colour-emoji ticks (2025 FM 42 q6) kept as pictures; a PDF run spanning two baselines split into
  words (2026 MJ 41 q7); fractions stay on their line (baselines within 1.5 pt one line; sub/superscripts follow their
  word; no-space words never split); text set out in columns without rules inside a cell (2019 FM 42 q11 gamma/beta pairs);
  Guidance paragraphs split at bold keywords and blank lines.
- Round 20 "2025-2026" (7 items, 2 marked doubtful: small inner table 2026 MJ 43 q5, bracket list 2026 MJ 32 q3) on the page;
  round 19 removed.
## 2026-11-09 — round 20 closed, 2025-2026 final
- 14:05 Round 20: 1 ok, 6 wrong. His asks: a consistent guideline for the Guidance column (column widths in proportion,
  pictures: readable size, move to their own line rather than shrink) - written as MS rules 13; ticks drawn as real ticks;
  normal font size for inner tables; Guidance lined up with its Answer line; fractions/roots in Guidance tidy.
  All fixed in the pipeline (ticks: dingbat + colour emoji -> ✓/✗/✔; touching pictures (>= 50 pt) = one picture; >= 60 %
  or own full-width line; inner table may use the whole Answer cell with slimmer padding before any shrink; brace lists
  re-wrapped at normal size with the brace stretched; Guidance anchored to Answer lines; a word printed across the row's
  bottom line makes the row grow). Every changed MS 2016-2026 checked side by side (one bug of mine found and fixed: small
  pieces of one drawing were merged, 2025 ON 43 q7). 2025-2026 final (approvals kept: cuts unchanged).
- He asked to track usage per year (tokens and weekly %): PROGRESS.md has a usage table; I can count tokens, he reads the
  weekly % in Settings > Usage.
- Older years: he did not answer which range -> I took 2013-2015 (already built, nearest the current syllabus); 2002-2012
  left for later (only a few papers built). His answer: old mark schemes go into our table (yes).
- 2013-2015 rebuilt and checked (~30 side by side + every flag). Fixed: answer '92' read as a label; plain-font and combined
  labels ('(iii)(iv)(v)'); Cambridge letter slip fixed from the question paper; braces/underlines stay with their part's row;
  brace joining two parts = one row; symbols in re-encoded fonts read by shape ('R' -> '='); marks column ('[1]', 'B1 [4]',
  'max. B2'); Q column widens for long labels (MS rules 14). Memory: a full-page 8x render took 3 GB (machine ran out and the
  build hung) -> rendered in strips, pixel-identical; 2016 MJ - 2026 unchanged (checked), golden 0 changed.
- Round 21 "2013-2015" (8 items) on the page; round 20 removed.
- 18:26 Round 21: 5 ok, 3 wrong (braces odd / over the row line; no [] in marks; '[5]' is a part total). Fixed for all
  old-layout MS (2013-2016 FM). 2013-2015 approved (96 papers, final in git). 2013 - 2026 ALL FINAL.
- He: usage today 15 % of the weekly limit (12:30 - 18:26). Asked how to use less and to prepare a new chat:
  docs/NEXT_CHAT.md written (start prompt + how to work cheaply).
## 2026-11-09 evening - new chat, 2002-2012 (Dhruv: "option A": 2002-2012 in 3-year batches, then cleanup + MongoDB push)
- Workflow agreed: 3-year build on GitHub, I check every flag, one short review round, fixes, approve, push; use usage only where it pays.
- Batch 1 (2002-2004) built on GitHub, then fixed locally (see PROGRESS.md "2002-2012"). Found: GitHub build had read old paper numbers wrongly.
  All 25 papers match their mark totals, 0 blocking checks. Old-layout mark schemes still to be put in our table (question to Dhruv).
## 2026-11-11 - questions on batch 1
- New chat: not after every batch by rule; when a chat gets long (about one 3-year batch per chat).
- Review round for each batch goes on the SAME review page (review/portal.json review_url), a new button per round.
- F/C column = target grade of each mark in old core Paper 2 mark schemes. Dhruv: add it to our table for those years
  (MS_TABLE_RULES 15). Batch 1 round waits for the old mark schemes to be in our table.
- Dhruv: no target-grade (F/C) column, remove it (done). Round 22 published for 2002-2004; finish review + fixes in this
  chat, then a new chat for batch 2.


- Round 22 answers: part totals shown twice, codes in the Answer column, 'TOTAL' text; 2003 ON 03 q11 MS numbering is
  Cambridge's slip. All fixed as rule 16; batch 1 approved. Dhruv: keep a list of error patterns so no mistake repeats
  (docs/ERROR_PATTERNS.md) and a step doc for new chats (docs/PLAYBOOK.md). Then do 2005-2007 here, new chat after.
\n
- Batch 2 (2005-2007) built and fixed; round 23 published (same review page). After it: fix, approve, new chat.
- Round 23 done; fixes = ERROR_PATTERNS 23-30; 2005-2007 approved. Dhruv asked: are old MS text or pictures? Text (re-typeset in our table, same as all years); only 2002 ON MS are page scans. Next: 2008-2010 in this chat.
- Batch 3 (2008-2010) built and fixed; round 24 (50 items) published. Then new chat for 2011-2012 + cleanup.

- Round 24 done (25 wrong). Dhruv: A1/B1/C1 looked like another font, sizes inconsistent; old MS labels wrong and subpart answers lumped together. Asked me to split rows by reading the question (subject knowledge), do this check before every round, update docs so it doesn't repeat, then next years if confident. Done: ms_map.json + ms_align.py (PLAYBOOK 5b, ERROR_PATTERNS 38-41, MS_TABLE_RULES 17), width fix, stacked codes. Round 25 (46 items) published.
- Round 25 done (20 wrong): MS rows out of the paper's order, some labels/splits, a ± bar in the wrong row, gaps
  inside rows, '(ecf NO)' notes wrapping, stacked codes leaving a gap, 2008 MJ 05 q2 marks missing. Dhruv: separate
  parts where it can be done, otherwise a combined label is fine. Fixed in the pipeline (ERROR_PATTERNS 42-49,
  MS_TABLE_RULES 18, PLAYBOOK 5b grid checklist); 2002-2010 rebuilt; 2008-2010 approved. Not split (one mark covers
  both parts): 2010 MJ 61 q1 (a)(i)(iii)/(ii)(iv), 2010 ON 62 q1 (a)(i)(ii), (b)(i)(ii), (c)(i)(ii).
- Dhruv asked for the next-chat prompt and docs written like a skill/guidelines for agents (our vision, not only
  steps). Added docs/AGENT_GUIDE.md (vision, what "done" means, how he works, how to decide, where things are);
  CLAUDE.md, PLAYBOOK, CONTEXT, NEXT_CHAT point to it; PROGRESS old-batch notes tidied. Next chat: 2011-2012.

## 2026-11-11 - batch 4 (2011-2012), round 26
- 58 papers built on GitHub, checked locally: 0 blocking. Two blocking coverage problems were a real cut
  bug: a fraction's numerator and bar are drawn above their own line, and the cut ran under them, so that
  ink sat in no piece (ERROR_PATTERNS 50). Fixed pre-2013; it also recovered 2 pt of lost ink in an
  approved paper (2004 ON 06 q5).
- 2011 MJ 52 and 61 had NO mark scheme at all: Cambridge prints the question number as '1.' and the old
  parser wanted a bare number (ERROR_PATTERNS 51). Both papers now have their tables.
- Rows by meaning: 65 questions mapped (+12 copied to the variants that stopped being duplicates, +5 for
  the two repaired papers): `ms_align list` empty for all four sessions, and a new check compares every
  mapped question's row labels with its map entry (ERROR_PATTERNS 52).
- Row order now follows sub-parts, not only letters (MS_TABLE_RULES 19). That corrected two approved
  papers (2005 MJ 05 q4, 2005 ON 05 q3); both are in round 26 so Dhruv sees the change.
- golden: 0 changed cuts. All of 2002-2010 rebuilt: only those 3 questions changed, all improvements.
- Round 26 published (50 items): the 20 round-25 items, the 3 approved-paper changes, and the 2011-2012
  mark schemes whose rows were split by reading the question. Waiting for Dhruv.

## 2026-11-12 - round 26 answers, fixes, 2011-2012 approved
- Dhruv: "review is done and if separation is hard then do like original ms but with our proper table layout and this
  paper 5 has more ms problems so do proper doc update and edge cases and error doc pattern doc pipeline and context
  and convo update and fix this round". Round 26: 50 items, 38 ok, 12 wrong.
- His points and what was done:
  - hard-to-separate practical tables (2009 ON 05 q2, 2011 ON 51 q4, 2012 ON 51 q2, 2011 MJ 52 q1, 2005 MJ 05 q4):
    Cambridge's grouping kept, our layout inside it - one row per marking point, label shown once, headings on top of
    the first marked line (MS_TABLE_RULES 20). 2011 ON 52 q4 done the same way without being asked (same pattern).
  - 2011 MJ 31 q5: brace + 'all 3 B1' -> one merged Marks cell over (a)(i)-(iii), brace and words gone (rule 21).
  - 2010 MJ 61 q1: four values -> (a)(i)-(iv) rows in order, 'and' dropped (rule 22).
  - 2011 ON 53 q1: "is that 3 mark for the whole (a)?" - yes: old papers print the block total after the last
    sub-part. The data now stores it on (a) (rule 23); the question still looks like the paper.
  - 2011 MJ 62 q4 stray line = the underline of 'correctly' left in the next row; 2012 ON 63 q4 numerators of 1/u
    in the row above; 2012 ON 21 q12 a stray '_'; 2012 MJ 23 q4 the cliff figure missing its top half (I had wrongly
    dismissed that crop warning - now: always compare a flagged crop with the page). All fixed in the pipeline.
- Also found: '≥' printed as a re-encoded '[' (2011 ON 51, 2009 MJ 02, 2010 ON 51) - fixed.
- 2002-2012 rebuilt; checks 0 blocking; ms_align empty; maps verified; golden 0. All 2002-2012 approved.
- Next: cleanup, then the MongoDB push.

## 2026-11-12 (later) - cleanup
- Dhruv: no MongoDB push yet; first cleanup in git and Cloudinary (check nothing needed is deleted), not pushing to
  Cloudinary while the data size is unknown; whole IGCSE Physics is done in its full form, with consistency; he gives the
  next plan after the cleanup.
- Git: data is lean (store 22k files, bank 12.7k, every store question has its bank record, no stale review records).
  Removed: 49 store files nothing refers to, pipeline/strip_svgs.py (one-off, done). History (.git ~950 MB) can only
  shrink by rewriting history + force-push - not done (CLAUDE.md: never force-push); asked Dhruv.
- Cloudinary listed (new workflow cloudinary.yml, read only): 38,299 old-format SVGs, 1.62 GB, Free plan at 219% of its
  credits. Asked Dhruv before deleting (the 66 papers in MongoDB point at them).
- Dhruv chose: delete all of Cloudinary's question_bank/ (done: 38,299 files, account empty) and leave the git
  history as it is. Next: Dhruv's plan.

## 2026-11-12 (evening) - maths 0607 plan
- Dhruv: next subject is maths, files on his desktop ("math", watermarks removed). Asked for a full plan before
  starting: same or other repo, what from physics helps, rules for what to rebuild, a cycle of GitHub build ->
  Claude -> Claude again -> his review round -> fix, build, approve; times per step (git, Claude 1, Claude 2,
  after-review fix and build; NOT his own time), tokens if possible, errors / repeat errors / solutions per batch;
  3 years per batch; one review link; docs upgraded after every batch without being told; a skill for this.
- Decisions (his answers): keep the pipeline change from touching physics, he asked whether to copy it - I said shared
  pipeline, subject table, physics frozen by the golden set, and maths fixes that could help physics written down for
  a later physics pass (docs/PHYSICS_LATER.md); 0607 is right; he will get 2019 May/June - remind him at that batch;
  maths text as LaTeX/KaTeX, a picture only when needed; same repo, PDFs in the same Releases; 3-year batches, each in a
  new chat; asked what a "4 session pilot" is (answered: a first small batch with one session of each layout family,
  where the maths rules are written, so the big batches are routine); approved the skill; asked to upgrade all docs,
  make the plan, upload the PDFs, get the pipeline ready, then give him the prompt for the new chat; docs must be easy
  so each chat starts without misunderstanding.
- Done: docs/MATHS_PLAN.md (decisions, physics safety, findings, pilot, batches M1-M4, LaTeX design, tracking, rebuild
  rules), docs/START_HERE.md (every chat reads it first), PLAYBOOK rewritten for any subject, CLAUDE.md/AGENT_GUIDE/
  CONTEXT/PROGRESS/NEXT_CHAT updated, pipeline/subjects.py + syllabus-aware tools, store-only uploads
  (pipeline/store_pdfs.sh), pipeline/batch_log.py (review/cycle/, docs/BATCH_LOG.md). Golden set extended to every
  physics era (26 papers): 0 changed cuts.
- Upload: copying file by file from his computer slowed to timeouts after 262 files; asked him to zip the rest.

## 2026-11-13 - maths PDFs stored
- Dhruv tried the GitHub website upload, his network dropped and nothing arrived; he asked me to upload myself.
  Copied the remaining 684 PDFs from his computer in batches of 15-25 (bigger batches time out) and stored them with
  pipeline/store_pdfs.sh in 4 more parts. Manifest: all 946 maths PDFs (2014-2026, 2019-MJ still missing).
- Dhruv asked for one more thing in Claude pass 2: a logic check (does each answer fit its question; solve it when in
  doubt) - added to PLAYBOOK 3b and START_HERE. inbox.py accepts sub-folders; store-* branches are kept by the Action.

## 2026-11-13 - maths pilot M0, first chat (pass 1 done; MS work continues in a new chat)
- Dhruv: MS layout for maths = 4 columns "as you said but make answer and partial mark same width ... so it looks
  balanced" (MS_TABLE_RULES 24). After pass 1 he chose "fix MS first, then round" over a round now.
- Built the 60 papers on GitHub (bank.yml, 9.6 min), then made the pipeline handle maths (ERROR_PATTERNS 64-70) and
  rebuilt locally 4 times. Physics: golden 0 changed cuts; store of physics papers byte-identical after `store.py dupes`.
- Analysis: slowest phase = Claude pass 1 (new subject rules, as planned for a pilot). The mark-scheme layout is the
  biggest open item: maths rows are full of fractions / brackets, which the physics re-wrap sends to the cell fallback;
  2019+ maths schemes are portrait tables (they went to the old 2013-2016 path). No repeat errors (all patterns new).
  Glyph shape matching (store_text.glyph_remap) was not reliable for equation-editor fonts: codes read by eye from a glyph
  sheet instead (script: render each (font, code) crop at 300 dpi into a grid, see ERROR_PATTERNS 64).
- What to change next: one MS pass on maths only (MATHS_PLAN 10), then the round; the 3-year batches need the MS work
  done first, otherwise every round is full of known layout problems (pattern 16).

## 2026-11-14 - maths pilot M0, second chat (round 27 fixed, round 28 published)
- Dhruv (round 27, 23 of 40 wrong): simple errors must be removed by my own 2 strict passes; sharp images; one font in
  question and MS; NOT TO SCALE inside the picture; exact steps after the GitHub build; update docs and skill with every
  new pattern without being asked; stop check loops early but not with limits so low that tasks get killed.
- Fixed as patterns 75-90 (all new, 0 repeats): ms_maths one font 11 pt + bold of nameless fonts, run split, re-flow,
  picture cells, 2014 dot lines, diagram crops (labels, NOT TO SCALE, merges), 4th-level MS labels, thin-space digits,
  nested fractions and question tables to the picture. Review images now 192 dpi. Golden: 0 changed cuts.
- Analysis: slowest phase = fix (about 3 h: new MS cell layout, many rebuilds of 60 papers at about 15 min each).
  Two errors the checks missed: nested fractions (KaTeX + char check pass flat but wrong LaTeX) and question tables read
  as text; both found only on a direct question. Changed: PLAYBOOK 2e reads the LaTeX of every stacked part against the
  page. Next: rebuild only the papers a fix touches (a list per pattern), not all 60, to cut the fix phase.

## 2026-11-14 (evening) - maths pilot M0, round 28 answered (25 of 34 wrong) and fixed
- Dhruv: Q column font looked wider and bold/normal mixed (want: same font, normal; header and Total bold, same font);
  fractions need space around them like their surroundings, the line vertically centred; a rendering error seen twice
  ('this is second time same type of error'); 'in physics you are unstoppable, here you are not solving the same error -
  check the pipeline and approach, where is it not working for maths'; tell him what was fixed and why it will not recur.
- Root cause analysis (the answer to his question): (1) my pre-round checks tested CONTENT only (every word present,
  nothing overlapping) - every round-28 fault was APPEARANCE (stretched guessed widths, ink touching rules, cut pictures,
  sans font, wrong bold/italic, wrong symbol shapes); (2) the maths MS is 2-D typeset in three PDF generations (2014
  nameless fonts, 2019-21 MathType, 2025 merged font) and I patched each complaint instead of each class; (3) my own look
  was a few grids of OUR table only, never ours beside the print; (4) three guesses of mine were wrong decisions
  (2025 = sans, guessed label widths, '15 lines = graph').
- Changed the approach: maths_check.py appearance checks (ms_stretch, ms_edge, ms_piccut, q_font, fig_cut, fig_text) on
  all 60 papers, and pipeline/ms_compare.py (ours beside the printed rows) looked at for every hit and every round item
  BEFORE a round. Fixes: ERROR_PATTERNS 91-121 (all new classes, each fixed for every paper). 4 full rebuilds.
- Analysis: slowest phase = fix again (the classes were found one layer at a time: each fix uncovered the next fault on
  the same sheet). What to change next: run maths_check + ms_compare on every paper of a batch in pass 1, not after
  Dhruv's round; keep the 'ours beside print' sheet as the gate.

## 2026-11-16 - maths pilot M0, third chat (rounds 28-29 fixed, ONE Claude check round, round 30 published)
- Dhruv (round 29, 21 of 39 wrong; fractions now good): stored figures under the question looked shrunk; make Claude's
  check ONE round (rules + checkboxes, side by side with the original only in doubt), improve checking; wants the
  ponytail plugin (Claude Code CLI only - he installs it himself; third-party, not reviewed). Decisions (asked): figures
  at the question's size; Answer column wider than Partial Marks (60:40); doubtful item matching the print = pass with
  the reason logged.
- Done: round-29 classes 130-138; `claude_check.py` (checklist + sheets), `ms_compare.py --zoom/--figs`, checks ms_mode
  and q_rule, ms_words dedup. The one check round read 66 doubtful + 8 random side by side and found 8 classes Dhruv
  would have marked wrong (139-147: grids erased in pasted graphs, table verticals dropped, heading twice over drawn
  graphs, a whole MS on the fallback layout, a big root sign as a picture, rotated table labels, a lost y-axis, dashed
  rules). Golden 0. Round 30: 40 items.
- Analysis: slowest = fixing picture/threshold rules one by one; repeats came from fixes too narrow for the class (136:
  one threshold for all pasted images; 135: heading rule only for pasted images). Rule now in PLAYBOOK 2.3: after every
  fix search ALL papers for the class, and zoom on doubtful details. A fallback layout escaped every check because the
  checks only ran on the maths layout - checks must fail loudly when their precondition is missing (ms_mode).

## 2026-11-16 (evening) - round 30 answered (14 of 40 wrong), round 31 published
- Dhruv: MS need not match the print exactly - take extra space, a step may start on a new line; asked about faint MS
  diagrams (chose: redraw graphs drawn as lines, darken screenshots); reminded: check each rebuild is needed, use vision
  in my round; asked to recheck 2014 MJ 62 marks (fixed: broken text layer joined, 40/40) and the 32 q9 band (he marked
  it ok: only hairline traces of the screenshot's band edges were left).
- Analysis: 7 of 14 wrong were one class (stray verticals) from my own round-29 axis rule; my new wrap/table rules
  broke fractions and a table twice before I looked at all cells - now PLAYBOOK 2.4: look at every cell a fix touches
  in all papers, and decide before each rebuild whether it is needed (MS-only fixes never run run.py).

## 2026-11-16 (night) - round 31 (36/40 ok), M0 approved
- 3 fixed (157-159); 2014 MJ 31 q15 'redraw MS image' = pasted screenshot, explained as a limit (160).
- One check round, checks 60/60, golden 0 -> approve.py all 60 M0 papers; rounds 28-31 closed. Next: M1 in a new chat.
- Pilot lesson for M1: the slowest part was mark-scheme cell layout (pictures vs tables vs graphs vs wrapped steps);
  the rules for those are now in MS_TABLE_RULES 24-30 and ERROR_PATTERNS 89-160, so M1 should mostly be routine.

## 2026-11-16/17 - M1 (2024 FM - 2026 MJ, 90 papers): build, ONE check round, round 32 published
- Dhruv decided (asked): 2026 MJ Guidance column = 5 columns (40:30:30); 'Throughout the modelling ...' note at the top
  of every modelling question.
- Done: GitHub build 11 min; new glyph codes (161); ms_align made maths-aware (164: it had listed every maths question
  since M0, so its 'empty' check never worked for maths); 20 classes fixed (161-180) before Dhruv's round; 7 approved M0
  questions changed by the fraction-bar / crop / table-gap / dotted-rule fixes and are re-shown in round 32.
- Analysis: slowest phase = the check round (sheets + zoom for ~210 doubtful items, many fixes affecting other cells:
  each needed a run of ms_rebuild over all 11 sessions to see what else moved). Repeats: picture-cell heading logic
  (169, 173, 177, 179, 180 are all 'what belongs to the picture vs our text'); the checks missed them because
  ms_words counts words, not duplicates drawn twice in a picture and as text. Next: a check for text drawn both as our
  text and inside a cell picture; keep ms_rebuild.py as the first tool after any ms_maths change.

## 2026-11-17 (evening) - round 32 fixed, round 33 published
- Built: MS screenshot graphs drawn from the question's function (ms_graphs.SPECS, 4 graphs); paper 5/6 tasks as ONE
  record (tasks.py: intro stem + every printed question with printed numbers + one MS, 75 tasks; per-question records
  stay for the checks); task heading without 'Section B'; MathType minus; re-flow never crosses a sub-row rule (25 q);
  rows grow in step at rules; text under a table moves with it; maths notices with part labels.
- Analysis: slowest = my own blast-radius loops (alignment tried 3 ways: 'everywhere' moved 79 questions and broke good
  rows, so it now runs only where a rule would be dropped). Lesson kept in PLAYBOOK: measure the blast radius with
  ms_rebuild (no write) before writing, view the biggest changes, never write wide changes blind.
- Local store.build differs from the Action (font 'symbol' vs 'serif'): question-side fixes go through the Action.
- Open: MongoDB shape for tasks; scope of drawing the other ~40 screenshot sketches (asked in round 33 message).

## 2026-11-17 (night) - round 33 fixed, M1 approved
- Round 33: 9 of 23 wrong (graph labels, task A grids passed as vector lines, scooter cut, subscript chain, (c) bold,
  sign spacing, formula-as-picture, MS picture taking the next line). Fixes = patterns 201-208.
- Found on the way: local ms_rebuild differs from the Action for some papers (font family: sans/serif headings) -
  never write a wide local ms_rebuild; env-free data passes (like the sign font pass) are fine. git checkout of review/
  also reverts batch log and round files - restore only store/ and bank/.
- M1 approved in git (111 papers). Next: PDF uploads for chem/bio/add math (Dhruv via GitHub Desktop, store-* branches).

## 2026-11-19 - M2 (2021 MJ - 2023 ON, 117 papers): the two-pass flow built and run
- Dhruv asked: build the two-pass flow (MATHS_PLAN 11) and run M2 with it; nothing I can decide reaches his round; target
  <= 2 wrong items; time and tokens as currency; measure blast radius first.
- Built: pipeline/reasons.py (one reasons file per batch, statuses, classes, sheets incl. stored-figure sheets, pass 2 diff
  with NOT FIXED / NEW / COLLATERAL, round items with calibration), bank.yml input 'reasons'. ms_sweep maths-aware, ms_align
  20 min -> 1 s.
- Found first: fontTools was never installed on GitHub (209): ms_maths fell back for ~880 approved maths questions and bold /
  symbol reading never ran there - the real cause of 'local differs from the Action'. All 11 approved sessions rebuilt on
  GitHub (R209 reasons file: ms_mode 882 -> 0). Second cause of local/Action differences: missing PDFs locally (211).
- Pass 1: 329 reasons in 231 questions; resolved as classes: 62 fixed (patterns 212-227), 263 passed with reasons, 4 known
  open (written down). 2023 MJ 33 had NO questions (212) and 2021 ON 61 was 57/60 (227) - both only visible through the
  reasons file (checks.py crashed on the empty paper).
- Analysis: slowest = reading 45 MS sheets + 7 figure sheets (all picture / table cells); second = finding the cause of
  wide-blast changes (1123 'changed' questions were mostly the missing-PDF effect; real collateral ~70, attributed fix by
  fix with a toggle script). Repeats: none of 181-208 came back; the table/picture classes (219, 222, 223) are the same
  family as 169-180 (what belongs to a cell picture vs our text) - still the weakest part of ms_maths.
- 2026-11-20 (same chat, round 34): pass 3 showed my diff tool re-judging verified items (fixed) and two crop regressions
  of my own (230); pass 4 showed 54 collateral questions from too-wide grouping rules (231 -> 232). Each pass-diff took
  ~10 min of my looking instead of a full re-check: the flow paid for itself. Round 34 has 13 items and no open decision.
  Lesson: test every new rule on the look-alikes the diff names BEFORE pushing (now in ERROR_PATTERNS 232).

## 2026-11-22 - M2 round 34 closed, M2 approved (116 of 117)
- Dhruv: 'Review is done' (6 of 13 wrong). Fixed as classes 234-239 (box rule, strip-shaded table, bracket gap, slanted-stroke
  crop, tree headings in the crop, blurred raster pictures redrawn), blast radius measured first (MS 4 questions, figures 15).
- Pass 2 on GitHub: all 52 collateral questions looked at on 10 sheets + 3 figure sheets (~35 min, the slowest phase). Found my
  own regression (a bracket extender run bridged two different brackets: pattern 240) by reading, not by a check - and a
  scan for its look-alikes found 3 older vector-wrap defects; 2 fixed, 3 open (written in PROGRESS NEXT).
- Repeat errors: the bracket class (236) came back as 240 because I tested the fix on the 2021 FM target only, not on the
  look-alikes (rows with brackets of two stacks). Change: every layout rule is scanned over ALL stored rows for its
  look-alikes before the push (now in ERROR_PATTERNS lesson). Slowest next time: reading collateral sheets - make the pass-2
  diff report class (bracket-only changes) auto-passed when the only change is added extender glyphs.
- Open decision for Dhruv: redraw all ~60 blurry raster MS pictures of M2 or keep the printed ones.

## 2026-11-23 - M3 (2018 MJ/ON, 2020 MJ/ON, 69 papers) on the shared account: two-pass flow, round 35
- Dhruv asked: M3 = 2018-MJ, 2018-ON, 2020-MJ, 2020-ON (2019-MJ skipped on purpose, NOT DONE, no reminders); check the 2020-MJ
  paper list first; two-pass flow, rare classes (< 5 q) log-and-skip, max 2 GitHub passes + 1 review round, usage budget
  (START_HERE 5), short messages, ask only real decisions.
- 2020-MJ: 15 papers (13, 33, 53 have neither QP nor MS in the manifest) - recorded, not a decision.
- Pass 1 (run 45217380443, 15 min): 182 reasons / 115 questions. The data classes first: three papers with wrong marks totals
  (white '[2]' text 241; Communication rows eating the row above 242) and part marks in the wrong part (245 - the paper total
  was right, only checks.piece saw it). Then labels (243, 244), crops (246-249), glyphs (250).
- Blast before the push saved two regressions: (a) my first legend-join rule pulled formula text into a crop (2024 ON 41
  q10b) and my arrowhead rule would have turned ~100 approved coordinate grids into pictures - fig_blast.py (new tool, old
  worktree vs new on all 0607 figures) showed both; both narrowed/reverted. (b) It also showed 245 corrects 4 approved
  papers (parts with 0 marks) - rebuilt in pass 2, re-shown in round 35, to re-approve.
- Known, not fixed (budget ~30 min per class reached): 5 MS cell pictures broken (251) and 2018 ON 61/63 MS rendering (252) -
  first task of the next chat, never in Dhruv's round.
- Pass 2 (run 45231218239, 13 min, also rebuilt 2019-ON, 2021-ON, 2022-MJ): 27 verified, 0 new, 3 'not fixed' were check
  wording (passed), 30 collateral = corrections of 245/242 or 2 pt Communication-rule shifts. Approved-session extras were only
  bracket extender glyphs (passed unlooked, START_HERE 5).
- The old review page (PCdP6...) is in Dhruv's own account and not reachable here: round 35 is on a NEW page in the shared
  account (https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8, db declared for feedback_r35). Docs point to it.
- Analysis: slowest = the figure classes (~1.5 h: each crop rule needed a blast run on 336 papers, 15 min on 2 CPUs) and
  reading 20 MS sheets. Repeats: the 'beside' side-cut of pattern 170 came back as 246 (its pixel test saw the line's own
  symbols and '[1]'); the fit_crop text rules of 225 came back as 249 (italic 'f ( )x' and a sentence with no part label).
  Lesson: `reasons.py set` overwrites any status - broad passes first, specific sets after (PLAYBOOK 1a).

## 2026-11-24 - Round 35 answers (M3), same chat
- Dhruv: 7 ok, 3 wrong: 2018 MJ 33 q5 'there should be image of graph', 2019 ON 61 q5 (brace broken; redraw the sketch
  from the function, same grid), 2020 ON 51 q2 (3 diagrams one picture; dotty paper whole). Also: 'don't write just pattern
  numbers in the round - how am I supposed to know' and 'update your side so the other account knows'.
- Asked him 2 questions: grids -> 'when you can draw them no need for image' (our drawn grids stay); rows -> 'when they are
  side by side or one above the other with no text between, whole; otherwise separate', dots: we draw them (vector dots).
- Fixed: brace (zero-length pieces restarted the fill), graph redraw spec, row merge + captions + lone square, dotty
  lattice drawn. Blast (fig_blast.py, all 0607): first dotty rule dropped real graphs (plotted points) - tightened to a
  real lattice; a mark '[2]' was pulled into a merged picture - excluded. 57 approved/other questions merge: applied to
  M3 now, approved papers on their next rebuild (Dhruv: 'for this right now').
- Docs for any account: MATHS_PLAN 12 (decisions), PLAYBOOK + skill text (plain-words rule), START_HERE/NEXT_CHAT links
  to the shared-account review page.
- Round 36 (same day): 7 ok, 1 wrong (2019 ON 61 graph: 'no need for function label if the original MS has none') -
  fixed with the existing 'label': False. Dhruv: the one-picture rule is good, some rows must stay separate - he will name
  them. Approved 62 M3 papers + 4 corrected approved papers; the 7 papers with known open MS pictures stay pending (same as
  2023 MJ 32). Closed rounds are now removed from the review page (his request).
- Round 37 (2026-11-24): Dhruv asked what is wrong in the 7 pending papers and to see it ('take photo'), redraw faint
  ones. Sent before/after photos. Fixed all 7 (patterns 257-262): rows cut too high over Venns, Venn letters lost, 4 graphs
  redrawn (faint sketch, plotted crosses, 2 blurry screenshots), root-sign cells kept as printed picture, formula list
  kept one per line, shrunken marks. The row fix also corrects 14 other mark schemes (approved ones re-shown). Golden 0.
- Dhruv: '2018 ON 63 6(d)(i) space between the first two lines is unnecessary; otherwise the Venns are done right?' -
  fixed (pattern 263, also 6(c)); Venns confirmed done.
- Dhruv: 'Yes approve M3 and this remaining' -> approved 16 papers; M3 complete. Pending only 0607_2023MJ_32 (M2).

## 2026-11-24 - M2 closed (own account)
- Pattern 240 fixed as one class (bracket glyph pieces kept as one line and one wrap piece); blast 60 questions, all looked
  at on 15 sheets (~15 min); 0607_2023MJ_32 approved: no maths paper pending. M3 was done meanwhile in the shared account.
- Time: ~1 h, of which ~30 min waiting on two full local blast runs (fix and baseline). Next time: run the baseline once
  per chat and keep its output, so each fix needs only one run.

## 2026-11-24 - screenshot-redraw batch (shared account)
- Dhruv: list every blurry MS screenshot of M2+M3 (count first), redraw in groups of ~15, keep what cannot be redrawn,
  rebuild with the round-35 rules, one review round (10 redraws, 5 calibration, 5 from R240_changed.txt).
- Count sent: 110 pictures in 84 questions. 96 redrawn, 11 kept. New spec kinds (Venn, bars, band, tags) - pattern 264.
- One full local rebuild (83 papers, ~10 min, GitHub dispatch not used); golden 0; approvals unchanged (hash = cut+marks).
- Slow part: reading each function from the question (~7 groups). Repeat error: a comment pasted mid-line broke a spec
  silently (old layout fallback) - now: grep 'failed' after every SPECS edit.
- Round 38 (2026-11-24): 13 ok, 7 wrong (fonts in drawings, y letter on a curve, graph over the next sub-row, tree
  fractions on branches, no label for 2022 ON 42 q11). Dhruv asked what 'vector kept whole' means (a column vector stays one
  piece: never top number on one line and bottom on the next, never cut across) and made a rule: redraw every faint
  picture, flag what cannot be redrawn (pattern 270). Remaining: 47 screenshots in M2/M3 - asked him.
- Dhruv's decision: redraw all the 47 M2/M3 screenshots that can be redrawn, and check M0 and M1 the same way (131 more) -> batch RD2 in a new chat.

## 2026-11-24 - picture batch RD2 (shared account)
- Dhruv: redraw every blurry / faint picture still flagged in M0-M3 (picture_checks), count by kind first, groups of ~15,
  real tables, shapes and dots on their grid, pies, plotted points, graphs from the question's function with the printed axes,
  no function label unless printed, real text widths, nothing overlapping or spilling; sketches with no clear data -> KEPT with
  a photo; one local rebuild, side by side once, golden, one review round (10 redraws + 5 calibration, plain words).
- Count sent first: 181 pictures (47 M2/M3, 134 M0/M1 - all mark scheme; 0 faint question pictures).
- Done: 180 redrawn, 1 kept (2025 FM 62 10(a) - a student's own triangle sketch; decision in round 39). New drawers in
  ms_graphs (table, plane/panels, pie, map, stacked graphs, alts, smooth curve, dots). Bug found side by side: a formula under a
  screenshot was swallowed by the redraw (fixed: pattern 272). Round 39: 16 items.
- Time: ~45 min active for ~180 pictures (about 15 s each); the slow part was reading data off hand-drawn MS pictures
  (Venns, grid shapes, parallelograms) and moving labels off lines. Repeat error: pattern 265 again (several spaces in one
  SVG text stretch it) - now numbers in tables / Venns are separate texts.
- Approvals unchanged (the approval hash covers cut + marks, not the MS drawing): approve.py not needed.
- RD2 fixes after round 39 (Dhruv: 'don't change grid from original, match it, flag if you cannot decide'): every graph now takes
  grid, aspect and tick size from the printed screenshot (RD2_LOOK); 8 graphs with a too-faint grid are flagged (RD2_GRID_UNSURE)
  and shown in round 40. Fixed the 8 wrong items (black square, no empty cell space, finer minor grid, tables at 11 pt, trees with
  the question's angles, root sign instead of a box, no grid in 2025 MJ 62 9(c)(i)). Question figure on triangle dot paper (2025 FM 52
  q2) was half a picture: extract.diagrams now knows triangle lattices (patterns 274-276). Side by side: ~40 graphs checked, spill
  check 0 real problems, golden 0, nothing under 0625-physics.

## 2026-11-25 - Chemistry 0620: analysis, plan, pilot C0 (own account)
- Dhruv: start IGCSE Chemistry 0620 with a pilot like maths; physics and maths frozen (golden 0, nothing under their folders,
  maths ms_rebuild unchanged for any shared change, else gate to 0620); analyse first, CHEM_PLAN.md, ask only real decisions,
  4-session pilot, two-pass flow, ONE review round.
- Analysis (2005 / 2015 / 2024 + MS of 2010, 2019-2023, 2026): same Cambridge templates as physics (Arial, Fig. captions,
  MCQ, practical/ATP, old text MS, 3-column MS 2016-2025, Guidance 2013-2015 and 2026). New: Periodic Table and
  qualitative-analysis notes pages, displayed formulae (letters as text, outlines or tiny images), one-digit old file names.
- Decisions (CHEM_PLAN 8): D1 Dhruv asked what physics does (plain Unicode sub/superscripts, not LaTeX) and said LaTeX may be
  needed in some cases -> Unicode by default, mhchem only where needed; D2 follow print; D3 Periodic Table stored once (a future
  practice-sheet tool gets an 'add periodic table' toggle); D4 pilot 2005-MJ 2015-MJ 2024-MJ 2026-MJ.
- Biggest finding: 12 shared-code places meant 'maths' as 'not physics' - a third subject would have run the maths path.
  Refactored to subjects.is_maths; proven byte-identical for maths (192 questions hashed) and physics (golden + git status).
- Pass 1: 2242 reasons, ~2000 of them maths-only checks (sans font, ms_maths mode, 'M1' marking-point labels) - passed and
  filtered from future chemistry passes. Real classes: 283, 282, 284, 281, 285, 286 (the big one: ~23 questions with displayed
  formulae in MS cells). Pass 2 found 287 (MS page without a header row) and showed my 286 rule missed 2024's image letters.
- Repeat: pattern 96 (empty line boxes) in my own new structure detector - the old lesson was in ERROR_PATTERNS but not in my
  head; also the reasons.py 'set overwrites any status' trap twice (restored by hand). Slowest: the MS structure class (~30 min).
- Process: both GitHub passes used; final fixes rebuilt locally (as M3). Round 41 on the own-account page (the shared page is
  not reachable from this account).

## 2026-11-26 - Chemistry C0 round 41 answers, fixes, round 42
- Dhruv: round 41 done (2 ok, 5 wrong). His notes: dots missing (2005); 2015 paper 2 is not MCQ - check the paper codes per
  year online; empty space in MS 7(a); redraw the faint structure 'properly like that'; thermometers should be pictures inside
  their own cells with the table as a table; drawn formulae as pictures and everything else as text; and a mark scheme he did
  not flag 'has no standard proportion in columns' - make it standard. Also: check everything I had left 'not fixed'.
- Answered: the thermometer table WAS laid out as text, but the thermometers were loose lines (not separate pictures) -> now one
  picture per cell drawing. Paper codes confirmed online (CHEM_PLAN 10).
- Fixed 13 classes (290-302). Found myself while checking: 2005 MS Marks column empty ('[1]' dropped as part totals),
  V2O5 subscripts in the Marks column, notes losing words. The first standard-width try broke every Guidance table (a sliver
  column became a phantom 5th column) - caught by looking at once. A Marks-column sum check found the empty column; it gives
  false hits on Guidance-heavy rows (hint only).
- All open C0 items fixed (MCQ option crops - caused by my own 285 rule; question text in option tables; label slips by order;
  practical marking points by M-number). Round 42 = 9 recheck items.

## 2026-11-26 (round 42, chemistry C0 finished)
- Round 42: 6 ok, 3 wrong. Fixed as classes: 303 tables of drawn letter outlines (2026 12 q3) are text, with drawn text typed
  once in chem_drawn_text.json; 304 thermometer tube walls (82 pt lines) were read as table rules - now also drawing pieces,
  so every thermometer/syringe cell is one picture with its numbers; 305 2026 52 q1 had correct row mapping but the print's
  label slips in the Q column - the paper's label is now shown.
- Side effect checked by eye: 6 MCQ tables that were pictures are now text tables (better); new cell pictures in 2024 63,
  2026 62/63, 2005 06 correct. A local rebuild of single golden papers empties same_as (stubs become full): not a code
  change; restored.
- C0 approved (56 papers). Pilot complete.
- 2026-11-26 Round 40 closed (14 ok, 4 wrong). Dhruv: every MS tree must have the question tree's structure (one he marked right
  still had other angles). All 7 trees now measured from the question (tree_geom.py); area numbers bold (2023 MJ 63 q4); 5(c)
  overflow explained and fixed as a class (8 more rows fixed); 2025 ON 62 2(d)/2(e) layout (sketch size, sub-row rules); dot paper
  always one whole picture per patch (4 papers rebuilt). Patterns 306-309. Round 43 published (16 items).
- 2026-11-27 Round 43 closed (10 ok, 6 wrong). Trees centred, decimals at the middle of each branch like the question, picture
  cells as tall as their drawing; 2021 MJ 62 5(a)(i) redrawn with wider columns (specs now reach plain tables); 2023 MJ 63 area
  number moved; 2025 ON 62 2(d) table border closed for that question only (Dhruv allowed it). Patterns 310-311. Round 44 (8 items).
- 2026-11-27 Round 44 closed (3 ok, 5 wrong - all small placement: fractions over the branch middle like the decimals, tree
  space below, one area number). Fixed (pattern 312), carried as recheck items into M4's first round. Dhruv: batch good ->
  move to the next batch. RD2 closed; next maths batch M4 in a new chat.

## 2026-11-27 - Chemistry C1 built and checked, round 45
- Dhruv: C1 (CHEM_PLAN 6), first the Marks-column sum check into chemistry pass 1 as a hint; full cycle; freeze checks incl. a
  maths layout hash.
- Done: ms_marksum hint (pipeline/ms_marksum.py, in reasons pass 1 for chemistry): 9 hits, 2 real (rows lost, 313), the rest
  Cambridge MS slips (marks differ from the QP) - a useful hint. Pass 1: only 83 reasons for 70 papers (C0 had 2242 for 56):
  the pilot classes hold. 7 new classes (313-319). New check by eye + a word-overlap script found overlapping text in 2 C1 and 3
  approved C0 questions (319); 2 C0 ones did not converge in 4 tries -> known, approved files left as they were.
- Analysis: slowest phase = Claude's check (~88 min) - the answer-overrun class took 4 attempts (reading order of words across
  columns). fig_blast does not see MCQ figures; a bank-json harness did (write it into fig_blast next time). The maths layout
  hash (old vs new code IN THE SAME REPO: a git worktree has no raw/ and gives false differences) = 0 of 4014.
- Round 45 published (10 items).
- Round 45 (same day): 3 wrong - empty Marks cell (my calibration rule was wrong: 320), Guidance not level with M3 (321, also in
  56 approved pilot questions), extra space after my own overrun fix (319). Found myself while fixing: my 319 fix had turned the
  2025 MJ 63 stop-clock boxes black (V path commands) - pushed and missed because I only looked at the 53 twin. C1 approved.
  Dhruv: this (own) account's review page is the chemistry page; the shared account does maths (M4 running there now).

## 2026-11-27 - Maths M4 built and checked, round 46 (shared account)
- Dhruv: M4 full cycle in this chat (it first waited for C1 to finish; Dhruv: 'continue here'). Asked why it took 3-4 hours.
- Analysis: ~1 h 50 min was waiting for the two GitHub passes (57 + 53 min for 124 papers); a 50-min local rebuild of all 124 papers
  after pass 2; the rest was classes in a layout never met before (2015-2017 MS: labels apart, 'Part Marks', part B from 1, codes
  '1FT'/'FT1'/'1dep', alternative methods). Slowest phase: Claude's check (fix -> blast -> fix). Repeat/own errors: pattern 330 (my
  321 rule fired on the marking-principles page of every 2018+ MS - pushed, caught by the blast before any approved paper was
  rebuilt); a wrong MS_RELABEL guess for 2016 ON 31 (reverted after looking at the next page); Venn redraws that exposed hidden dots
  (333). Lessons: check papers-5/6 totals locally before a GitHub pass; run the full MS blast after EVERY ms.py change; look at the
  next MS page before calling a label a Cambridge slip.
- Round 46 (19 items) published on the shared page. 2014 ON paper 5 stays pending (known 334).

## 2026-11-28 - Maths M4 round 46 fixed, M4 approved (same chat, shared account)
- Dhruv: review done; asked whether modelling/investigation parts are one record (intro + every connected question): yes, one
  task record per part, as built in M0 (e.g. 2016 ON 61 B = q8-q11 with the 'B MODELLING ... (20 marks)' intro).
- Round 46: 8 wrong, fixed as classes (336-341): tree in the wrong row (tile rule), task Q-column width, the missing intro picture
  ('there should be 3 images': intro pictures were never figures in ANY paper 5/6), redraws (tree, inequality graphs, model
  graphs, Venn, stars), consistent crosses. Approved 121 of 124 + re-approved 5 earlier papers after looking at what changed.
- Found by myself in the final check: 5 maths papers (3 of them M4) whose store build had FAILED in the GitHub passes (MuPDF limit
  on tile-heavy pages) - their later questions were never stored, so neither my check round nor round 46 saw them; fixed and
  checked by eye (all fine). Duplicate-paper task records pointed at deleted figures. Two tile pictures had lost letters/arrows.
- Own errors: I stopped a redundant store run and briefly feared a half-written paper (checked: every referenced file exists);
  my first intro-figure merge loop did nothing (fitz Rect '|=' is not in place) - caught by the before/after diff.
- Lessons: read review/queue.json 'store build failed' before every check round; check what a class fix changes in APPROVED
  papers (cut hash) before approving; a new figure source needs a contact sheet of every crop, not a sample.

## 2026-11-28 - Maths M4 finish: 2014 ON paper 5 (separate chat, shared account)
- Dhruv: fix the 3 MS rows of 2014 ON 51 as classes, blast after every ms.py change, no approved paper may change, approve 51/52/53.
- Found: all 6 questions of 51 were on the old wrap path because the narrow table's outer borders counted as column rules (334's
  workaround only in ms_layout); moved them to the maths layout (ms_maths.columns) instead of patching the wrap path - one class,
  consistent with every other paper 5. Also: the unlabelled communication row of 51 was inside 6(c) (column-layout reader lacked
  COMMX). That fix also changes APPROVED 2014 ON 63 (7(b) held 'Communication in 2(c)'): asked Dhruv with options - he chose to fix
  63 too; re-approved after looking at exactly what changed (7(b) 2 -> 1 mark, paper communication +1, totals unchanged).
- Time: ~1 h 15 min, mostly the two blasts (461 MS old vs new) and the run.py rebuild. No GitHub pass needed (4 papers, local run).
- Own detours: first patched ms_layout's wrap path (worked, but the wrong layer) - reverted for the ms_maths fix; ms_rebuild
  without --write rewrote 3 figure PNGs of 2014 MJ 22 (restored with git checkout; noted).

## 2026-11-28 - Chemistry C2a built and checked, round 47 (own account)
- Dhruv: C2a = 2022-ON 2023-FM 2023-MJ 2023-ON with the full cycle; 2023-ON 51 still not uploaded -> recorded as not done (58
  papers). Pre-check of M4's shared ms.py change over C0+C1: only the known 2026-MJ/p41/q04 moves.
- Pass 1 took 8 min on GitHub (chemistry builds fast); 51 reasons. Classes 342-346 + 348 (see ERROR_PATTERNS 'Chemistry C2a').
- Analysis: the biggest find was NOT in the reasons: chlorine printed 'C 2l' in 42 mark schemes (incl. approved C0/C1) and a
  stray space in editable 'BaCl 2' - both missed in C0/C1 because sheets are read at a size where the letter order does not show.
  Own mistakes caught before pushing: an lstrip rule that ate real spaces; a BEL fix in layout.norm that moved 5 practical graph
  crops (diffed store/ after the local rebuild and reverted); a contact sheet with inline SVGs that drew figures broken (shared
  ids) - nearly read as a regression. Pattern number clash: the maths chat took 347 at the same time -> my BEL pattern is 348.
  Slowest phase: Claude's check (~52 min), mostly the Cl/editable classes found by zooming.
- Round 47 published (10 items).

## 2026-11-28 (evening) - C2a round 47 closed and approved; C2b started (own account, same chat)
- Dhruv: round 47 done -> do next batch. 9/10 ok; wrong: 2023 ON 12 q34 'All options separate images' -> class 349.
- Checking 349's changes found 350 (SVG matrix precision) - pictures that were approved in C1 looked broken next to the PDF.
  Lesson: compare a changed approved figure to the PRINT, not only old vs new; rasterise with rsvg to rule out the viewer.
- Own slip: run.py started with an empty computed list -> rebuilt everything until stopped; restored with git (guard noted).


## 2026-11-28 (chemistry chat, continued) - C2b build + check, round 48 out
- C2a approved (58 papers). C2b: pass 1 + pass 2, fixes 351-357. Two SYSTEMIC classes found late: 355 (pre-2023 papers had no
  figures at all - uncaptioned drawings were never cut) and 357 (control codes drew whole lines as letter pictures with a ghost
  letter, approved sessions too). Both slipped through C0-C2a because the checks looked at content, not at the figure count or
  letter shapes: added both checks to ERROR_PATTERNS.
- Slowest phase: the 355 diagram crops (4 rounds of contact sheets over 210 diagrams: tables, bullet lines, marks, side labels).
- Round 48 (23 items) published; approvals of C2b and the re-touched sessions wait for it.
## 2026-11-28 - Maths leftovers ML (same chat as M4 finish, shared account)
- Dhruv: M3b? -> no 2019 MJ PDFs. Then 'do the raster redraws and pattern 240 and the other known leftovers in this chat'.
- My slip: I told him the raster redraws / pattern 240 were open, from a stale PROGRESS line - both were done 2026-11-24. Said so
  at once, corrected the line, and did the real known leftovers (patterns 358-363).
- Not fixed, said in the message: 5 small crop/figure items (363 STILL KNOWN) and the 6 model sketches still KEPT.
- Round 49 (9 items: 8 fixes + 1 choice: 10 pt Partial Marks as printed) on the shared page.
- Time: ~5 h, most of it waiting: run.py of 23 papers (~1 h on 2 CPUs), MS / layout / figure blasts. Own detours: a layout blast
  with the old pipeline in /tmp read no PDFs (all pictures fell back) - symlinked raw/ and re-ran.
- A chemistry chat pushed to shared files (store.py, extract.py, ms_layout.py, run.py) during this work: merged by hand.

## 2026-11-29 (chemistry chat, continued) - C2b approved
- Rounds 48 (23 items, 4 wrong) and 50 (page r49; 11 items, 2 wrong) closed. Fixes 364-367: QA notes as data sheet (singular
  headings), no gap between touching units (tables whole), sideways diagram growth, MS rows count letter images + vertical bonds,
  MS structures left-aligned (Dhruv's rule). C2b (66) + 2005 MJ 05, 2015 MJ 51-53 approved.
- Repeat cause: chemistry pre-2023 papers differ from 2023+ in layout (no captions, BEL codes, singular QA headings, letter images)
  - each found late. Next batches (C3+, all pre-2023) start with the pre-2023 checks listed in PROGRESS.
- Clash with the maths chat on pattern and round numbers (358-363, round 49): renumbered mine; NEXT_CHAT now says to check first.

## 2026-12-01 - Maths round 49 answers (same chat, shared account)
- Dhruv: 'Review is done'. 4 ok, 5 wrong (labels like the print for shared graphs, redraw distorted graphs and the dotted grids,
  2014 ON 63 stub still there, images missing in the page's Editable tab).
- Found my own slip from 11-28: a bulk 'git checkout' of modified figure files reverted run.py's real rebuilds (~100 files in
  24 papers) - the reason 2014 ON 63's stub was still there. Rebuilt the 24 papers; rule written in 368.
- Round 52 (5 items) published on the shared page. Time ~1 h 15 min (most of it the 24-paper run.py).
- 2026-12-01 (later): Dhruv 'fix the real open problem, ask if you need me'; sketches: 'All 7'. Fixed the 3 unsplit
  questions (370), the missing dot grids (371), redrew the 7 model sketches (372), store_view charset. Blasts clean,
  golden 0, re-approved. Round 53 (9 items) published on the shared page.
- 2026-12-01: round 53 closed (8 ok; 1 wrong: 5(a) model graph). Dhruv also could not find the cropped figures: the Figures
  tab was off-screen on his phone. Fixed both (373); round 54 (1 item) published.
- 2026-12-01: round 54 ok (closed). Dhruv: pause maths M3b (2019 MJ later); continue chemistry C3a in this chat.
- 2026-12-01: Dhruv: pause maths M3b; 'check chemistry and continue it here' (other chat's subscription is over); 2020 MJ gaps:
  'start without them'. C3a built and checked (fixes 374-380), round 55 (20 items) on the shared page. Lessons: push the batch
  record before pass 1; store.build reads a de-rotated page (test store fixes through store.build); chemistry MS blasts need
  run.cleaned(); fig_blast differs run to run on a few 2024-2026 papers (compare two old runs before blaming a change).
- 2026-12-01: round 55 done (12 ok, 8 wrong). Dhruv: MS structures look faint - draw them ourselves, exactly like the original
  but clear (font, size, colour, angles, proportions), check previous batches too, make a plan, update docs. Analysis: 101 MS
  pictures (~70 structures), and ~90 question-side text-letter drawings lost from the editable copy. Plan = CHEM_PLAN 14.
- 2026-12-01: Dhruv: question-side drawings = exact cuts of the print; redraw the 4 MS dot-and-cross diagrams; MS apparatus sketches stay as printed.
- 2026-12-01 (structures chat 2, shared account): Dhruv: finish the structures plan, one round, approve, then C3b. Done: specs
  (free layouts, dot-and-cross), question-side exact cuts (47), answer-dot glyphs, a cache bug that made phantom diagrams in
  local multi-paper runs. Round 56 (24 items) published. Slow parts: S2 detector tuning (6 blasts: Rect '|=' bug, table / vessel /
  label rules), and a 'git clean' of store/ that deleted new figures (one extra rebuild). Lesson written (383, tool lessons).
- 2026-12-03: Dhruv: round 56 done; asked how MS pictures are chosen ('some reactions as image, some not') - rule now:
  text if it can be text, our drawing for structures, crop only apparatus / graphs (389). Fixed his 4 round-56 notes.
  C3a approved. Lesson: local rebuild of all papers re-encodes / re-fits some approved crops (2025 ON 62, 2015 MJ 61, 2005 MJ
  01): restore unintended changes per question before pushing.

## 2026-12-03 - Chemistry C3b (shared account)
- Dhruv: continue C3b at step 1b; MS pictures by rule 389. Done: 30 specs (split pieces -> one spec with 'cover'), fixes 390-395.
- Found 397 (my compare of approved questions changed by pass 2): every MCQ tick table rebuilt since C2b was empty. Asked:
  Dhruv chose 'C3b only now' - the other approved sessions are rebuilt later with the owed C0/C1 rebuild (PROGRESS).
- Round 57 (23 items) published. Slow / costly: three blasts for the label rule (fig_blast run twice to rule out noise),
  part-blast keys collided once (rerun), the first 397 fix made TAB a glyph (one extra GitHub run). Lesson: test a store_text
  change on a paper with TABs and ticks locally (run.py, then revert) before dispatching.
- 2026-12-03 (later): Dhruv: round 57 done (4 wrong: arrows font size, nuclide notation, space under structures, compound C not
  a picture). All fixed as classes (398-401); C3b approved. The Action failed to store 2 papers once (transient, pattern 340
  class) - checked the queue after the run, which is now a fixed step.
- 2026-12-03 (end): Dhruv: 'complete still owed task and incomplete things before going to new batch'. Owed rebuild of all
  built chemistry sessions done (C0/C1 345/346/348 + ticks 397); found and fixed on the way: duplicate figures (402), label /
  box rules (403-407), the Action's paper.json read race (408), SymbolMT degree signs (409), ArialMT ellipsis (410). 62
  changed approved questions compared old vs new; approvals refreshed. Slip: dispatched 'sessions=2026-MJ' without '0620/' -
  the Action rebuilt FROZEN physics 2026-MJ; reverted exactly (no diff), golden 0, MongoDB sync off. Lesson: always
  '0620/<session>' in a dispatch (written in PROGRESS and the skill file).

## 2026-12-03/04 - chemistry C4a (shared account, page 8YDJDKJCXfURh5QFLnpTw8, round 58)
- Dhruv: C4a full cycle; listed 7 'still not fixed' known items (no wrong data) - kept known under the budget rule.
- Pass 1 + pass 2 (2 dispatches). Found: 2017 FM ruled portrait MS on the old text path (411), bond path as cell rule (412),
  '1(d)ii' (413), inner-table row shift (414), raw control codes in the editable copy in ~950 questions and MCQ key in
  options (415/416; approved sessions owed a rebuild), 8 MS pictures spec'd (covalent dot-and-cross support added).
- Round 58: 15 items, 6 wrong - empty bands in MS rows (418, applied to all chemistry: 282 layouts), small low arrow (419),
  'make the faint dot-and-cross your own clean drawing' (done), 'is the graph grid an image?' (no: the paper's vector lines).
- Slow parts: first control-char scan missed codes (json.dumps escapes them); the gap-closing rule needed 4 rounds of blast
  to stop collateral (picture rows, inner tables, guidance columns, superscripts).
- C4a approved 2026-12-04.

## 2026-12-04 - chemistry C4b (shared account, page 8YDJDKJCXfURh5QFLnpTw8, round 59)
- Dhruv: C4b full cycle, watch 2015 FM 32 q5 (clean in store). Found: every 2015 FM / ON PDF is an FPDF re-render; 2015 ON
  qp_61 is blank (asked). Fixes 420-428; biggest silent one: 2016 MJ 31-33 romans at x 106 (~100 parts merged, totals right,
  so no check fired) - found only by looking at a sheet's Q column.
- Slow / costly: my first dispatch put '0620/' in the reasons input (pass 1 collected 0 papers; rerun locally, 4 min); blast
  setup errors (old tree raw link, key paths) cost one rerun; my bare-number MS rule hit 2020+ 'Generic marking principles'
  pages - caught by the MS blast, narrowed. A bulk tick of the check list was refused: tick only what was looked at.
- Round 59 (23 items) published.
- (later) Dhruv: round 59 done; asked about MS 'total + individual marks' lines. Survey of every chemistry MS: only 2016 MJ
  (151 rows). He chose: drop the total, marks beside answers; 'max N' for the 8 OR / max rows. Fixed with the 6 wrong round
  items (427, 430-433), rebuilt, C4b approved (43). 2015 ON 61 owed (Dhruv uploads later).


## 2026-12-04 - chemistry C5 (shared account, page 8YDJDKJCXfURh5QFLnpTw8, round 60)
- Dhruv: C5 full cycle; watch 432, old MS layouts, 2015 ON 61 (not uploaded - still owed).
- Every C5 MS is the old text layout: one big class (434: empty Marks cells, digits/(1) taken as marks, 'max 2 [2]', header
  strike, braces for straight rules, arrows, label slips via ms_map). Others: 435 tick glyph names, 436 graph/structure crops,
  437 MCQ option split, 438 store MCQ option cells with raw tick codes (44 MCQs, approved ones too), 439.
- Slow / costly: fig_blast needed all 638 QPs fetched (~25 min); my first figure rules were too wide (atom rows read as names,
  table header as x title, margin strip as y title) - caught by the blast, tightened in 3 reruns; pass 2 ran before the last
  tightening, so 12 papers were rebuilt locally (only intended diffs, checked).
- Round 60 (27 items) published; waiting for Dhruv.


## 2026-12-05 - chemistry C5 round 60 closed (shared account)
- Dhruv: 'review is done'. Round 60: 10 ok, 17 wrong - the 5 calibration items were all wrong (stray 'Use' of the examiner
  column in 2012 pieces: my passes never noticed it).
- Fixed as classes 440-443 (ERROR_PATTERNS). The question-side fix (search uncaptioned drawings in old paper 2) added pictures to
  329 pages; every one looked at. First rules were too wide three times (approved 2015-2020 tables of drawings became pictures,
  2005 tests table sliced, practical tables cut) - each gated back to the batch years after a blast showed it.
- Slow / costly: 8 full figure blasts (~10 min each) and 4 local rebuilds of 80+ papers; store_view crops the MS right column
  (checked token positions instead). Lesson: gate a new figure rule to the batch's years from the start; run the blast on
  approved years first.
- C5 approved (90); 33 approved papers re-approved after inspecting each diff. Owed: hatching tiles grow 3 crops; 2017 ON 61 axis
  title; 2015 ON 33 6(e); 2015 ON 61.

## 2026-12-06 - chemistry C6 (shared account, round 61)
- Dhruv: 'continue' (after the pause). C5 had finished and pushed; started C6.
- Tool gaps first: May/June 2009 one-digit downloads hold two variants; 2009 ON paper 2 was never listed (session_papers
  dedupe). Both fixed without touching physics/maths listings.
- Classes 444-450 (ERROR_PATTERNS). The question-number fix (446) was blasted over every 0620 question paper's boundaries
  (only the target changed after a font test); figure rules blasted on cleaned PDFs (fig_blast's raw reading misled).
- 10 mark schemes are not in the repo: asked Dhruv to upload. Round 61: fixes, approved-paper changes, 5 calibration.

## 2026-12-06 - chemistry C6 round 61 closed, C7 started (shared account)
- Dhruv: 'review is done and fix that ... start new batch ... check c5 is it finished or i interrupted it'. C5 was finished:
  90 approved, only 2015 ON 61 pending (needs its qp upload).
- Round 61: 8 wrong -> classes 451-454. The bold fix (453) touches every old MS 2010-2016 (462 questions, bold flags only);
  the named-set rule (454) also restored structures lost in approved 2005-2022 papers (2011 MJ 21 q4 E, 2011 MJ 22 F, 2016 ON
  31 / 2017 MJ 32 alloy diagrams that kept only their names). First version joined table cells (bond rects of zero height);
  fixed before any push.
- Slow: run.py session selectors without a paper number match nothing (lost ~10 min); 3 full blasts (~10 min each); waiting
  for the 26-session rebuild (~75 min). My reasons input 'r61 C6' failed the Action's last step (logged).
- C6 approved (62) + 80 re-approved. C7 setup: 2008 combined paper-3 files (455). C7 pass 1 dispatched.

## 2026-12-07 - missing past papers fetched from the web (shared account)
- Dhruv: find the missing PDFs online, check they are genuine (MS must match the QP), upload them.
- The workspace cannot reach the sites; the built-in browser on Dhruv's PC fetched them into his Downloads (one folder grant),
  staged here. PapaCambridge: 2011 ON files all zero bytes, 2015 qp_61 image-only. gceguide.cc: gambling redirect (left).
  PMT: genuine Distiller originals with a 'PMT' corner stamp -> clean.strip_text_stamp (456).
- 2010 MJ ms_23 / ms_53 are not published anywhere: the papers are copies of 22 / 52 (already stored as stubs) - approved.

## 2026-12-07 - chemistry C7 (shared account, round 62)
- Dhruv: 'C7: re-run pass 1 with 2007 ON 06, resolve as classes, pass 2, Claude check of every page, round 62'.
- 138 reasons were nearly all ONE cause: 2005-2008 print their own layouts (labels inside practical tests tables, romans
  under the number, 'Question N' mark scheme, total lines, fitting ruled tables). Fixed as class 457, gated < 2009.
- Found in the check of every sheet: physics' MS_RELABEL bare keys leaked into chemistry (2006 ON 06 q4), unruled table
  columns squeezed, stem marks empty -> same class. Local builds add 'patch' glyphs the Action does not: official builds on
  GitHub only (pass 2 + one run 3).
- Slow: two local full rebuilds (~15 min each) before the first GitHub pass; one-paper fix after run 3 (double count).
- Round 62 (18 items) published on the shared page. Approved 2005-MJ changed by the gated rules: in the round.
- (same day) Round 62 answered: 7 wrong -> class 458, run 4 clean, C7 approved. Dhruv: 'start next batch here'.
  C8 decision (asked): scanned mark schemes get NO mark scheme, like physics Nov 2002 (keys / totals read by eye).
- 2026-12-08 C8 (2002-ON .. 2004-ON): pass-1 classes fixed (459: dot-image answer lines, examiner rule/boxes, symbol-font
  arrows and Type 3 labels kept out of the barcode rule, page printed 15 pt left, path split only for small symbols, MS
  label/total/part-mark variants, MS_SPLIT/MS_RELABEL entries). GitHub was down ~10 h (Actions outage: a ghost run stays
  'queued' and push.sh waits on it - SKIP_WAIT=1 when nothing really runs). Claude check of every page found 4 more classes
  (vertical lines lost in a path split, examiner boxes, left-shifted page, slanted rule). Round 63 published (25 items).
- 2026-12-08 C8 round 63: Dhruv 'review is done' (17 ok, 8 wrong: grey/double arrows, empty bands under parts, page
  printed left, polymer glyphs as text, table double edges, MS columns, '2 max'). All fixed as one class (460, gated
  chemistry < 2005). First fix for the double row rule (drop it at the cut) lost the rule instead - seen in the print
  check, replaced by keeping the rule with the part above. Pass 2: 0 not fixed, 0 new. C8 approved (25). All chemistry
  batches done. Slow phase: the GitHub outage (~10 h) earlier; ghost queued run blocks push.sh -> SKIP_WAIT=1.
- 2026-12-08 C8 close: Dhruv on the 2003 MJ 06 q5 grid: 'do what you think is good, we will close chem for now'. Grid moved
  to 5(a)(i), the part that asks to draw on it (gated rule, only that question changed). Chemistry closed.
- 2026-12-08 new direction (Dhruv): (1) topics: get every 0625 syllabus version, official unit / topic names, tag
  questions (a question can span topics), a current-syllabus filter like Revision Village (off-syllabus old questions
  left out) - plan first, keep it in the docs, he confirms the list; keywords later (clickable, lists questions) -
  topics first or together was left to Claude: topics first, keyword candidates harvested in the same pass
  (TOPICS_PLAN 7). (2) AS / A level physics or maths in parallel with the topic work, PDFs on his laptop. Done:
  syllabi via a new GitHub workflow 'Syllabus' (the session shell cannot reach Cambridge): 3 content eras (<=2015,
  2016-2022, 2023-2029 current; 2026 and 2029 booklets = 2023 content). Two-track rules in START_HERE / CLAUDE.md.


## 2026-12-09 - 9702 pipeline chat 1 (analysis, refactor, pilot A0)
- Dhruv's decisions (ALEVEL_PLAN 7): D1 one course 9702 divided by paper code with AS / A Level boxes - nothing to decide in
  the pipeline now (paper code + `level` stored); D2 build old Paper 6 Options with the option tagged; D3 leave the 3 scanned
  QPs out; D4 Unicode + LaTeX only where needed.
- Done: look at every paper type / era; IGCSE-path refactor (subjects.board_exam, freeze proven by old vs new builds);
  9702 types / totals / data sheets; chemistry rules shared by name; pilot A0 58 papers 58 exact after pass 2; round 64.
- Analysis: 90 % of the 1017 pass-1 reasons were checker noise from 0625 assumptions (Marks column of codes, 4-column 2026
  MS, label y) -> tools made 9702-aware first, then the real classes were clear. Slow part: question-side crop classes
  (469-471) - 30 min tried, left known. Missing PDFs: s02 / w02 ms_1 (2002 MCQ keys), s26 ms_21; inbox 'et' files of
  w09 33/34 not filed (not needed).
- (same chat, after round 64) Dhruv's 10 wrong items: dotted leaders in old MS, examiner boxes / circle in pieces, faint
  dotted graph grid, missing practical part marks, graph grid not in the figures tab, small type in 2026 MS cells, the 1(c)
  tick table, planning MS cells. All fixed as 9702-gated classes (475-479, 476b), three GitHub rebuilds, freeze proven each
  time (old vs new local builds 0 diffs, golden 0). 56 / 58 A0 papers approved. Lesson: the cleaned PDF (clean.py) drops the
  examiner rule and words - detect page furniture on the cleaned copy, not on the raw PDF.

## 2026-12-09 - 9702 pipeline chat 2 (Task 1 + batch A1, shared account)
- Dhruv: fix the 2 unapproved pilot papers as classes (2009-ON 31 part marks 19/20; 2005-ON 03 old practical MS not shown, check
  all 2002-2006 papers 3 / 5), then A1 with the full cycle; show the 2 papers and each round-64 fix once in A1's round.
- Done: 481 (mark at a long line end; one reader for the 2002-2006 practical-test MS - layouts differ by session: 'Part (b) (ii)'
  only in 2005-ON / 2006-ON 03; 16 text MS give 25 / 30 except 2003-MJ 05 (print starts mid-part); mid-sentence 'total' kept).
  A1: 95/95 exact; my own 477 (graph grids, round 64) also cut every captioned printed graph as an extra 'grid' (also in approved
  A0) -> 482; same-line label cuts (484); planning D-rows on the next page (485); MCQ option crops known (486, 4 papers held).
- Slow: 482 needed 3 rebuilds - the Action's find_figures result differed from the local build; fixed by reading the caption
  from the page. Tried option-crop clamps (483) without effect, reverted after ~20 min. Round 65 published (26 items).

## 2026-12-10 - 9702 pipeline chat 2, day 2 (round 65 read)
- Dhruv's round 65: 17 ok, 9 wrong - mostly 2026 four-column MS (Q label per page, underlines, tick, small cells, tick
  table, label slip, '4 max'), old-paper roots / brackets, grid looked cut / off-centre, roots 'bold' (T not italic).
- Fixed as classes 487-490 (9702-gated, golden 0). Two tries reverted: word split by glyph style (noisy classifier made
  random letters italic in 164 questions - caught in the collateral check) and the first italic rule (flipped bold numbers).
  A forced re-wrap broke long superscripts - guarded. Found 491 (already in approved A0) - known.
- 3 GitHub rebuilds today (all 9702; merged-font sessions again; MS rewrites by ms_rebuild). A1 approved 88/95.
  Round 66 published (11 items). 2005 grids: kept as printed, asked Dhruv.


## 2026-12-11 - 9702 pipeline chat 2, day 3 (round 66 read)
- Dhruv's round 66: 7 ok, 4 wrong - centre every grid ('don't check for every one'), 2025 ON 31 1(c) first row small,
  2026 MJ 44 1(c) tick table still poor ('make it good, all info preserved'). Asked: fix, then give the A2 prompt.
- Fixed as classes 492-494 (9702-gated, golden 0). Grid centring is store-only: built locally for the 62 papers with grids,
  JSON diff old vs new showed only the grid fields (after store dupes restored same_as / stubs); verify compares a moved
  grid at its printed place (store._ungrid) - checked: no repair on any grid unit. MS fixes only change their 2 targets
  (ms_rebuild over all 9702 sessions). No GitHub run needed.
- Approved: the 7 held round-65 papers + 2026-MJ 38 / 53 (approval lost in a rebuild for a 2-3 pt answer-space change,
  missed on day 2). Left: 4 MCQ papers (486).

## 2026-12-11 - 9702 pipeline chat 3 (Task 1 + batch A2, shared account)
- Dhruv: fix 486 as a class and approve the 4 MCQ papers; 491 if it fits; then A2 (2021-2023) full cycle, show the round-66
  fixes and the 486 fix once in A2's round.
- Done: 486 (option pictures re-grown by fit_crop; question + fraction options in one crop -> option-band split) - 4 papers
  approved, A1 95/95; 491 (Guidance with tall brackets copied as printed, ~81 %). A2: pass 1 170 reasons, pass 2 clean after
  fixes 486c / 495 / 496 / 497. Round 67 published (7 fixes, 3 shown-once, 5 calibration).
- Slow / repeat: my first band rule (486b) was too narrow (5 more in A2) and the wider one first DROPPED diagrams above the
  option row (caught in pass 2's collateral list) and turned plain options into pictures - fixed before the round. A store
  verify run wrote repair pictures into the working tree twice (local-build noise, reverted). The 2-row enlargement (499) took
  ~25 min without finding the cause -> known.
- 2026-12-13 (same chat): Dhruv "review is done": round 67 = 8 ok, 7 wrong (brackets, '(table)' bracket, small Guidance /
  empty space, tick table, scanned picture, LaTeX options, question line inside a picture). Fixed as classes 501-507, two
  GitHub rebuilds of all 9702, round 68 (7 rechecks + 1 collateral) published.
- Slow / repeat: the blank-led-cell shift moved words without their underlines and sent 2026 MJ 33/37 1(d)(iii) to the cell
  fallback - caught only by comparing row modes old/new (make that the first blast check). The first rebuild dispatch used
  reasons 'pass3' (not a command) - only the reasons step failed; omit reasons for a plain rebuild. The bank blast found the
  editable fraction gaps (507) that the store renders could not show - always KaTeX-check all bank formulas after a bank change.
- 2026-12-14 (same chat): round 68 = 6 ok, 2 wrong: 2022 FM 42 4(b)(iii) 'redraw it on the question image' -> the answer
  drawn on the vector Fig. 4.2 (alevel_draw + alevel_ms_draws.json, arrow direction checked by physics, 508); 2026 MJ 44
  1(c) empty band -> cell layouts trim their bottom (509, 7 more rows shorter, all match print). A2 117/117 approved.
  Dhruv asked for the next batch's prompt (NEXT_CHAT, A3).

## 2026-12-14 - 9702 pipeline chat 4 (batch A3, shared account)
- Dhruv: A3 = 2018-FM .. 2020-ON full cycle; watch the A2 classes (506 LaTeX options, 503 brackets, 504 tick tables, 509 empty
  bands, 505/508 scanned MS pictures - list every scanned answer picture so he can choose redraws). Known 498-500.
- Done: pass 1 (163 reasons, 10 min on GitHub), all reasons resolved as classes: fixes 510 / 511 / 512, 151 passed with
  reasons, 4 known (513 / 514). Pass 2 clean (verified 8, 0 new; 5 collateral = the other 512 targets, checked). 100/100
  exact totals, golden 0. Round 69 (6 fixes + 5 calibration). No scanned answer pictures in any A3 mark scheme.
- Slow / repeat: 506 came back (512: four separate reasons the LaTeX reader gave up on - Unicode minus in a Symbol span,
  double-drawn root, PUA bracket pieces, options-only crop). The 513 row (bracket pictures + 1/2) took ~15 min without a fix
  -> known (same family as 500). Pass 1's checks do not flag picture options: the 512 search was by reading every picture
  option with alevel_tex - do that search in every MCQ batch.
- 2026-12-14 (same chat): round 69 = 7 ok, 4 'wrong': 2018 FM 33 empty box + circle at the right -> fix 516 (margin mark
  boxes, only that paper in all 9702); (C1)/(A1) brackets in 2019 ON 22 / 2020 ON 23 -> asked: Dhruv KEEPS the brackets;
  2020 MJ 21 5(c)(i) was a question ('is it just line or image?'): the two terminals are part of the question's vector page
  picture (lines), not a separate figure. GitHub rebuild of 2018-FM (run 49257305202): only 2018 FM 33 q1/q2 changed, both
  clean. A3 100/100 approved.

## 2026-12-14 - 9702 pipeline chat 5 (batch A4, shared account)
- Dhruv: A4 = 2015-FM .. 2017-ON full cycle; watch the A2/A3 classes (LaTeX options, brackets, tick tables, empty bands, margin
  boxes, scanned MS pictures); (C1)/(A1) stay. There is no 9702 2015 FM: A4 = 8 sessions, 112 papers.
- Done: pass 1 (299 reasons, 10 min). The 2015-16 portrait mark schemes were the big new class: every practical limitations /
  improvements table and every planning analysis table was jumbled (re-wrapped word by word) -> 517 (rigid ruled tables,
  9702 2010-2016 only), with 518 / 521 / 522 / 523 / 526 found while reading the sheets (2016 MJ 5x and 2016 FM 52 question 2
  had LOST their mark schemes into question 1 - checks.py totals cannot see that, only the sheets). MCQ picture options read
  with alevel_tex: one new case (520, Greek in a Symbol span). No scanned answer pictures in A4. Pass 2 clean (verified 104,
  collateral = the 2015-16 rows the reflow touches, sampled). Freeze: golden 0, old vs new local build of 0625 / 0620 / 0607 = 0
  diffs. Round 70 published (9 fixes, 5 calibration, 1 question: planning Marks column).
- Slow / repeat: the layout fix took several tries (units have their own left edge: pieces of one table over a page break; a
  marks-only last column; underlines taken as fraction bars) - each found by looking at sheets before pushing. A broad
  `reasons.py set` after pass 2 overwrote 90 'verified' statuses (restored by hand) - set pass-2 classes with --match on the
  NEW details only. Next time: in an old-layout batch, sheet EVERY question 2 of practical / planning papers first.
- 2026-12-15 round 70 back: "this batch has so many errors" - 11 wrong / 4 ok; 2 of my 5 calibration passes wrong (2015-16
  planning). Dhruv's rule, stated plainly: we don't copy the printed MS layout - take its data and basic layout and put it in
  OUR way (2017+ look); a printed table inside an answer is the whole cell (its edges = our cell edges). Fixed as classes
  527-530 (one flatten pass for printed planning tables, whole-cell limitations tables, list marks, page breaks), re-read all
  73 practical / planning MS of 2015-16, official rebuild matched the local writes, round 71 published (16 items).
  Lesson: my pass-1 "= print" passes on old-layout tables were wrong in kind - for 2010-2016 portrait MS, "as printed" is not
  the target; our 2017+ layout is.
- 2026-12-15 round 71 back: 10 wrong / 6 ok. Dhruv: "first check how this practical paper is different from our pipeline ...
  ask me if needed ... make no mistake / you are not learning from each iteration". Asked 4 questions; answers: planning
  'like 2017-19' (heading = bold sub-row, every point a sub-row + divider + mark beside it), wide limitations table full font
  re-wrapped, values table small in our style, 'Uncertainties in Question 2' working under its own part ([U3] dropped).
  Fixed as classes 531-552 (sub-row split with its never-cut rules, marks top-aligned, superscripts / '5 points' never
  marks, glyph brackets scale, guidance stays with its point, page-break merge never takes a marked point).
  Honest reflection (Dhruv asked): I was not learning between rounds because I (1) looked at reduced 2/3 sheets where the
  faults are invisible, (2) fixed the items he named instead of first deriving the target layout from the approved 2017-19
  papers and checking every 2010-2016 practical / planning MS against it, (3) let one fix break other papers without
  re-rendering them all - this round 4 fixes broke others (column tables, one-column tables, guidance, marks) and were only
  caught because I re-rendered all 60 after each change. The chat is also very long (two compactions): detail is lost, so
  the rules now live in ERROR_PATTERNS 531-552 / MS_TABLE_RULES and A5 should start in a fresh chat.

## 2026-12-16 - 9702 pipeline chat 6 (A4 round 72 fixes, shared account)
- Dhruv (r72 + this chat): 'use extra line in ms, don't squeeze it in the same row ... our ms has its own layout, we take the data
  from the original ms and put it in our table, so space and line breaks will differ - don't copy the printed line breaks; ask
  for every part: should it move to the next line, should empty space go; never break an equation partially; make it readable.
  Most of the time is going in MS errors - make no mistake and learn.'
- Done: rendered all 62 distinct 2015-16 practical / planning MS (left half, 3/4) and listed the classes first: printed breaks
  kept (text short of the cell edge), formulas / graph-option stacks scaled and overlapping, 10 pt lines, empty bands, bracket
  pieces clipped, Verdana I as a bare stroke, pi wider in our font. One class pass (555-562, gated papers 3 / 5 2010-16; store
  'gi' for 9702 2010-17), then 9 render passes of all 62 with a token-level diff each time. Regressions caught inside the round
  (not by Dhruv): lists after '/' split, sentences not joined, '(d2 - d1)' torn in a table cell, '10.0 <= d <= 25.0 mm' ranges
  joined, serif leaking into labels / Total via templates (field-level diff of all 169 changed files). Golden 0, freeze 0,
  GitHub rebuild = local. Round 73 published (13 items).
- Lesson: judge each printed line by its role (continues / new statement / formula), not by its printed position; and diff the
  data of every changed file, not only the pictures of the targets - the template leak was invisible on the 62 renders.
- 2026-12-16 (same chat) round 73 back: 12 ok / 1 wrong (2015 MJ 51 2(d)(ii) '1/2 looks weird and broken') -> 563 (the '2'
  drawn twice, the long fraction bar taken for its underline). A4 approved (112). Dhruv: 'now you understand - MS layout is
  ours, data / images from the original put in the proper way; that is where we got stuck; this is what we want for the
  upcoming batches' -> written as ALEVEL_PLAN section 8 (+ MS_TABLE_RULES, skill doc). Started A5a (2012-2014).
- 2026-12-16 (same chat) A5a started: pass 1 on GitHub, then - following the r72/r73 lesson - every distinct 2012-14 practical /
  planning MS (86) rendered BEFORE resolving reasons. 2012-14 bring new print habits (justified lines, '[n]' marks, 'P1' codes,
  marks at the END of a point, unbordered letter columns); classes 564-573. Checkpoint pushed; review of the remaining pairs,
  the other reason classes, pass 2 and the round continue in the next chat (context budget).

## 2026-12-17 - 9702 pipeline chat 7 (A5a continued, shared account)
- Dhruv's prompt: continue A5a (the 4 steps in PROGRESS), ALEVEL_PLAN 8 first, full cycle, then A5b. No new decisions asked.
- Done: all 86 distinct 2012-14 practical / planning MS rendered and read one by one (r31-r35, left half 3/4), every change
  re-rendered + a token / marks diff of every changed file; classes 574-598. Worst finds: 6 Marks columns with the wrong total
  (12/20, 16/20 x3, 21/20, 0/15 - a planning q1 that had fallen to the printed copy), torn 2012 planning formulas (the pre09
  note closer), a root sign taken for a brace, re-encoded symbols ('Y' / '[' / 'R' / '#' drawn as <=, >=, =), and on the
  question side 'Space for working' kept as text in 362 old MCQ questions (also in the approved 2009 ON). All 174 reasons
  resolved (142 passed, 30 fixed, 2 known). The A4 practical / planning MS re-wrap slightly with the shared fixes (33, no text /
  mark change): re-show.
- Lesson: the Marks-sum script found totals the pictures had passed - it now runs with every render pass (skill doc). A fix
  attempt that broke label detection (moving the planning working left) was reverted at once and written as known, not chased.
- 2026-12-17 (same chat) round 74 back: 15 ok / 5 wrong. Dhruv: '1/2 looks small', '|b| does not look good', 'what is that
  Section B for', '2f looks messed up - two edges above, broken below', 'pi square - that 2 looks odd, check others too'.
  Fixed as classes 600-604 with a blast over 2010-16 (50 questions read old vs new); calibration 2013 ON 41 q8 was one I had
  written down as 'known, cosmetic' - a stray heading is wrong content, not cosmetic. A5a approved (102).

## 2026-12-17 - 9702 pipeline chat 8 (A5b 2010-2011, shared account)
- Dhruv's prompt: A5b full cycle (ALEVEL_PLAN 8 first), round 75 with the 6 round-74 rechecks, approve, docs; then A6. No
  decisions asked.
- Done: all 58 distinct 2010-11 practical / planning MS rendered and read one by one; the first pass found 22 classes
  (605-626). Worst: 2011 MJ 52 q2 planning table fallen apart (rows printed tight to their rules), 8-12 marks missing from
  every 2010 practical q2 (limitations heads '(4)' / '[4]' read differently than 2012-16), tables printed with no or odd
  labels ('(f)(i),(ii)', '(i) Problems', nothing - MS_SPLIT now works for 9702), torn formulas, theory 'B1' codes dropped as
  side notes. Re-check after fixes by row-hash image diff (only changed bands read) + data diffs. Blast 2012-16: 20 approved
  questions change (read; mostly improvements). Golden 0, freeze 0 via two git worktrees (old vs new code). Pass 2 = local.
  All 121 reasons resolved. Round 75 (22 items) on the shared page.
- Mistake caught: a broad `git checkout -- store bank` to reset the 2012-16 blast would have wiped the A5b local build too (the
  auto-mode guard stopped it) - re-running the rebuild with the corrected code converges instead; restore only named files.
- Lesson: each print era has its own forms of the same table (head '(4)' vs '4 max' vs '[4]', label forms); list the forms in
  the batch before fixing, and treat the Marks-sum script hits as real until each is explained.
- (same chat, after round 75) Dhruv: 11 of 22 wrong; 3 decisions asked with options (2011 MJ 35 marks -> follow the question
  paper; blank range signs -> fill in; bigger ½ -> all years). Fixed as classes 627-633 (+ grid centring on the question side),
  blast of every 9702 session read as old-vs-new row-hash diff sheets (2010-16: 143, 2017-26: 236 questions besides the 608
  code-width-only ones), golden 0, freeze 0 (old vs new worktrees). A5b approved (68) + 238 changed approved papers re-approved.
  A6 GitHub pass 1 dispatched (run 50035365173).
- Lessons: a picture-level complaint ('different font') can be the SVG textLength stretching a word to the PRINTED width - check
  w against our font's width; a fix that grows a glyph must respect the cell's room (one size per cell); data slips of
  Cambridge's own file (missing [1], blank glyphs) are asked once with options and stored as data (alevel_ms_fix.json).


## 2026-12-18 - 9702 pipeline chat 9 (A6 2007-2009, shared account)
- Dhruv's prompt: A6 full cycle (ALEVEL_PLAN 8 first), round 76, approve incl. 2009 ON re-approval, docs. No decisions asked.
- Done: all 42 distinct 2007-09 practical / planning MS rendered and read one by one (r1-r9). Pass 1 had them on the generic
  pre-2009 path: rows in the wrong place, tables re-wrapped word by word, 17 wrong Marks columns, 2009 MJ 05 with no mark scheme,
  2009 ON 51/52 (approved in A0) almost empty. One gate change (2010-16 rules from 2007) fixed most; era classes 634-652 the rest.
  Question side: 2007 MJ 01 had only 26 of 40 questions (q27 number printed 6 pt left). Theory blast (83 q) read old vs new.
  Golden 0, freeze 0 (old vs new code on one 0625 / 0620 / 0607 paper). Pass 2 = local; 0 open reasons. Round 76: 20 items.
- Not approved yet (round first). Open: 2009 MJ 31 2(d) 'Special case' line garbled (kept out of the round and approval).
- Lessons: a new era of an old layout - widen the proven rules as ONE change, render all, then list the era's own forms (heads
  '[4]' / '(max 4 marks)' / 'Max 4 | Max 4' / printed [8]; labels repeated per point; headings at the number column). A broad
  'reasons.py set' after pass 2 turned 2 'verified' into 'passed' (known; use --rid / --match). A syntax error from a replace that
  cut a comment made one ms_rebuild silently do nothing - check CHANGED counts after every rebuild.

## 2026-12-19 - 9702 pipeline chat 10 (A6 round 76, shared account)
- Dhruv: 'review is done'. Round 76: 9 ok, 11 wrong. Decisions (AskUserQuestion): question tables -> real text tables in ALL
  9702 years (approved ones rebuilt and shown again); skill headings at the top of their own row.
- Fixed as classes 653-660: mark boxes (clean + store, 2007-09 papers 3/5 only), 'total' sentence word (also 10 approved
  2010-12 questions), headings / label climb / row rules, 'Max 4 Max 4' row, planning tabs (q1 only), '+ 4He' join, blank
  control codes, 2007 ON 01 q11 options. Renders r11-r13 of all 42 practical / planning MS, marksum, golden 0, freeze 0.
- Caught by marksum: the planning-tab rule also hit paper 5 q2 (2009 ON 52: values moved, 'Unit of g' lost) - limited to q1.
- Caught by render: the lone-heading de-indent moved every 'Total' row left - 'Total' excluded.
- Open: question tables (next chat, all years), 2009 ON 33 2(h) head re-wrap, 2009 MJ 31 'Special case' (both not approved).

## 2026-12-20 - 9702 pipeline chat 11 (A6 close, A6 classes in all years, A7 start; shared account)
- Round 79 ok: 2008 ON 05 approved. Question tables -> text tables (7 questions), '½' line size 2010-19, split bars 2010+,
  2009 ON 33 / 2009 MJ 31 fixed (666-670). Round 80 (12 items) out.
- Caught by GitHub, not by my local blast: my local check rebuilt MS only (ms_rebuild) and 7 papers' questions; the
  grid change also touched MCQ option tables in other papers -> lesson: a store_options / store change needs a question-side
  blast (run.py of every session it can touch, or a grid() survey of every table) BEFORE the push, not only MS.
- Found: 10 approved practical papers drifted (current code trims the empty space after the last part) - in round 80.
- A7 not finished: pass 1 reasons classified, the practical-test MS need the 2007-16 rules + era forms (next chat).

## 2026-12-20 chat 12 (pipeline, 9702 round 81 + A7)
- Dhruv's prompt: round 81 (2009 MJ 31 stacked label + 2 '½' samples), approve 2009 MJ 31; A7: practical-test MS 2003-06 on
  the 2007-16 rules + era forms, render all, resolve every reason, pass 2, round, approve, docs. No decisions asked.
- Round 81: 2 ok, 1 wrong: 2009 MJ 32 1(d) 'that 1/2 on power looks very small, increase it' -> 672 (a script '½' 1.3x too,
  all years; 39 questions token-diffed). 2009 MJ 31 approved.
- A7: AL03 on (default); the renders listed ~15 print forms of 2003-06 (labels 2 pt under the first line, '3/2/1/0', 'marks in
  total', theta drawn as outlines, glyph-picture digits, bullets, (g1) labels, subscripts at full size, Times widths, lists
  without full stops joined, double spacing) -> one pre-pass + era join / cut rules (673). The marks script then found two
  READER bugs the layout could not show: 2005 MJ 05 q2's scheme in 1(g) (q1 30 / q2 0 marks) and 2003 MJ 05 'Measurements'
  (3 marks) cut as page header (674). Theory 2002-06 via marksum: 2004 ON 04 part totals (675), 28 paper-6 questions with
  the next option's heading, squeezed leader words (676). 276 reasons: 249 passed, 18 fixed, 9 known. Golden 0, freeze 0.
- Lessons: run ms_marksum on the THEORY papers of an old batch too (it found 2004 ON 04 and the Option headings); a data
  fix line must include the code column ('B3 Method ...') - check the fix took effect by printing the row's line; a rule
  keyed on 'bold' failed because the token was not bold - print the token first.
- Known (not in the round): 2003 ON 06 q6 [4] at the page foot (paper held), '(ii)1' sub-labels (3 q), 2004 MJ 06 'max 4'
  after an in-text code (2 q).
- 2026-12-21 (same chat): round 82 = 10 ok, 7 wrong -> 677-682. Caught by marksum: the first planning-gap fix moved the
  '[2]' mark of the 'A1' line into the text (2005 MJ / ON 05 q2 8-9 of 10) - fixed with its own function. Caught by the
  re-render: 2004 MJ 05 first lines 4 pt right (10 -> 11 pt grow from the code), 2004 ON 05 q2 A3-B2 in A2's cell (paper
  id '05' tested as '0'), 2003 MJ 03 '±1' tiny (fitz length bug after '±'). Lesson: fitz.get_text_length is wrong for
  some non-Latin strings - sum per char. Pass 3 next (store.py question-side fixes), then round 83.
- 2026-12-21: round 83 = 8 ok. A7 approved (55 papers) + 2009 ON 31 re-approved; 2003 ON 06 held for its q6 [4].
- 2026-12-21: known A7 items fixed (683-686). The re-render found an approved question garbled (2004 ON 06 q3 '3.1 × 10^19':
  Symbol '×' moved with the superscripts) - approved after rounds that never showed it. Lesson: after a fix, render every
  question it changed, also in approved papers, not only the round items. Round 84 next.
- 2026-12-22: round 84 = 7 ok, 3 wrong -> 688-690 (2003 ON 04 figures redrawn as vector, Ω, footer code, Total size,
  [4] crop). Asked Dhruv 2 questions: '[n]' alone under the answer line -> keep as printed; redraw 25 raster figures ->
  'all'. My question was wrong: only 7 are blurry (2003 ON 04), 18 are sharp shaded drawings - told him, redrew the 7.
  Lesson: look at the pictures before describing them in a question. A footer-bottom change shrank pieces (2003 MJ 04
  q5 lost a work band) - caught by diffing unit heights after run.py, reverted to a token filter. Round 85.
- 2026-12-22: rounds 85-87. Redrawn figures were cut off in the Figures section ('pt' sizes, 691); Fig. 1.2 redrawn
  twice (traced, then 3D) and still not liked -> the printed picture back (Dhruv's word). 2003 ON 04 approved: A7 done.
