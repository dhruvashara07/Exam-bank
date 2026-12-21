# Error patterns (do not repeat these)
Every mistake Dhruv found, or Claude found itself, as a pattern + the check that now catches it. Read before every batch.
Add a line whenever a review round or a check finds something new. Format: what went wrong -> fix -> how it is checked now.

## Build / GitHub
1. GitHub `bank.yml` checks step passed ids without `0625/` -> checked nothing. -> Always run `checks.py 0625/<ses>/<p>`
   locally after a GitHub build.
2. Old PDFs exist under two names (qp_3 and qp_03) -> every paper built twice. -> `session_papers.py` keeps the 2-digit one.
3. The golden check compares what is on disk: without the golden PDFs fetched, `run.py` silently does nothing.
   -> `raw_store.py fetch <golden ids>` first, then rebuild them, then `golden.py check` (0 changed cuts).

## Question papers (pre-2009)
4. Paper numbers mean other things before 2009 (1 MCQ, 2 core, 3 extended, 5 practical, 6 ATP): read as MCQ.
   -> `extract.OLD_PAPER_TYPES`. Check: every paper's marks = its total.
5. No total printed on old covers -> take 'MAXIMUM MARK' from the mark scheme (pre-2009 only, to leave approved years alone).
6. 2002 ON practical: answer booklet pages inside the PDF; 'Question 1' headings. -> dropped / read.
7. 'For Examiner's Use' column drawn as a thin line in the page picture (no vector) -> slivers in every piece.
   -> `clean.strip_examiner_rule_drawn`.
8. Invisible text (OCR layer) read as a figure caption -> bogus figure. -> captions need ink under them.
9. CMYK pictures show black in browsers -> `render.fix_cmyk_images`.
10. Figure crop stopped at a text line printed BESIDE the figure -> cut-off figure. -> band top ignores beside-text.

## Mark schemes (round 22: 20 of 33 items wrong, all mark-scheme layout)
11. Part totals shown twice (sub-totals + our Total row). -> rule 16; sweep: no bare number / [n] / M2 in Marks of a
    question with codes.
12. Mark codes left in the Answer column (fixed 0.82 threshold). -> codes column found per question. Sweep: no code
    token left of the Marks column.
13. 'TOTAL n' / '1.' left in practical answers. -> dropped.
14. F/C removal by redaction moved the next word ('8 F B1' -> 'B1' beside 8). -> never use apply_redactions on text;
    paint + hide list. Check: after any cleaning of text, compare word positions before/after.
15. My contact sheets drew the raw pieces, not our table (`ms_p`) -> I checked the wrong picture. -> check mark
    schemes with `store.review_svgs` (what the review page and students get), e.g. pipeline/ms_grid.py.
16. A new layout era (old MS) went to review before being put in our table -> Dhruv reviewed known problems.
    -> before a round: the MS sweep (PLAYBOOK step 5) must be clean, and look at one MS of each paper type.

## Batch 2 (2005-2007), found by Claude before the round
17. Practical marks only in the mark scheme as '[1]' per point + '[Total: 10]' -> marks 0. -> per-question
    '[Total: n]' (run.py ms_qtotals), else the summed '[1]'s.
18. A scale line ('-10 0 10 ... 110 C') or padded labels ('C       D') counted as the sentence above a figure ->
    crop cut at the top. -> not prose (extract.find_figures); pre-2009 figures may reach into the prose line's descent.
19. F/C column at x 482 (2006) outside the 380-480 window -> F/C shown. -> window 380-500; sweep shows no lone F/C.
20. Repeated column heads at a page top ('QU. SCHEME MARK') inside a row; '[TOTAL: 10]' in caps -> dropped (pre09).
21. Letters printed in the roman column (2005 ON 03 q11 at x 133) -> the question had no mark-scheme rows.
    -> pre-2009 letters a-h accepted up to the roman column. Sweep: 'no table' hit = look.
22. Run labels '(a)–(e)' (practical) -> one row labelled 1(a)–(e).
Known small leftover: in-text codes at the far right of an answer line ('120 gets C1 C1 A0') can land in Marks.

## Round 23 (2005-2007): 11 of 36 wrong
23. Old column rules (straight thin vertical lines) taken as braces -> '{' at the start of answers. -> pre-2009 braces
    must be curves; straight vertical rules dropped.
24. '[total: 9]' in lower case left in the answer. -> any case.
25. 'B1 x 4' printed as three words -> '4' dropped as a part total, 'x' left in the answer. -> merged to 'B1×4' first.
26. '(ii)' printed twice in the MS -> second became (b)(ii). -> pre-2009: the next roman of the same letter.
27. Parts Cambridge did not label ('sound ticked' = 7(b)) or printed together ('(b) & (c)'): by eye -> ms.MS_SPLIT.
    MS letters for paper romans (2006 ON 06 q4 (b)(c)(d) = (b)(i)(ii)(iii)) -> ms.MS_RELABEL.
28. A label alone on its line ('(a)–(g)') left an empty band at the top of the row. -> answer starts at the top.
29. Captions 'Fig. 2.1a' / 'Fig. 2.1b' not read as captions -> figure missing. Ids now fig2-1a / fig2-1b.
30. Paper prints one [Total] for two questions (2007 MJ 03 q10+q11) -> extract.TOTAL_SLIPS (no flag).

## Batch 3 (2008-2010), found by Claude before the round
31. 2008-2009 downloads hold 0625/31 + /32 in one qp_3.pdf (also split into qp_31, qp_32) -> built 3 times.
    -> session_papers skips the combined original.
32. 2008 notes page names 'Question/Answer/Mark' -> the table parser was chosen and found nothing (no MS for paper 2).
    -> fall back to the column parser when the table parser finds no rows.
33. A tall figure beside a column of text (2008 MJ 02 Fig 4.1) was cut: crops may grow only 80 pt. -> pre-2009, all
    prose beside the figure: grow up to 400 pt.
34. Table 15 pt below its caption (2010 MJ 52) was not seen as a table -> tiny crop. -> window 18 pt.
35. A sentence ending with its mark '[2]' inside a graph's band was cut into the figure (2010 ON 32). -> prose.
36. Old printed MS layouts run to 2012, not 2008: rule 16 now for all years < 2013; codes printed '[B1]' (2008).
37. Stub questions (same as another variant) have no own table: the sweep skips them.
Known: 2010 MJ 13, 23, 53 have no mark scheme file at all. MCQ labels cut at the right in 2010 ON 11 q34 /
12 q31 / 13 q35 (same figure) and 2008 MJ 02 Fig 4.1 spotlight: in round 24.

## Round 24 (2008-2010): 25 of 50 wrong - most: MS rows not matching the paper's parts
38. Old mark schemes label rows their own way (whole question '1', '(a)–(e)', '1(b)' for (b)(i)-(iv), slips like
    5(c) for 5(b)(ii)) or put several parts in one row. -> rows assigned BY MEANING: read each paper part and each
    MS line and map them in pipeline/ms_map.json ([MS line start, label], optional split inside a line).
    Check before every round: `python3 pipeline/ms_align.py list <sessions>` must print nothing
    (it flags labels not in the paper, marked parts without a row, and rows on a parent part).
    A row labelled with the bare question number is a note for all parts (kept).
39. Codes and labels drawn stretched (a width stored for '[B1]', or a guessed width for 'f', 't', 'r'): the SVG
    draws text at its stored width -> 'different font'. -> real widths (codes 6.73/char, Arial widths for labels,
    pre-2013 only; 2013-2016 labels still use the old guess until their layout is rebuilt).
40. 'B1 + B1' on one line widened the Marks column -> codes stacked one under the other.
41. A question number in the corner of a tall figure crop -> crop starts below it.

42. Old practical schemes print parts out of order ('(c) units' or 'Table' first, '(e)' before '(b)–(d)') and we kept
    the printed order. -> rows sorted into the question paper's part order (pre-2013; a note row keeps its place).
43. A map that gives the same label to rows that are not next to each other ('evidence' after (d)) or labels like
    '4(c)(d)' / '4(c)–(e)' for a step with no marks -> label each line with the part where its marks are earned
    (the table/answer part, not the instruction step); general table lines go with the last part they cover.
44. Short bars ('±' printed as '+' over a bar, underlines) went into the row below (y split 12 pt above the next
    line) -> a short bar goes with the line it sits under.
45. Old schemes double-space some lines: a gap inside a row -> gaps over 15.5 pt closed when nothing is drawn there.
46. Notes printed far right ('(ecf NO)', '(too different, wtte)') wrapped onto their own line -> moved beside the
    line (gap 8 pt), with their underline. '[M2]' beside a brace -> '(max 2)' at the end of its line.
47. Stacked codes ('B1, B1') pushed the next line down -> they hang into the lines below when those have no marks.
48. 2008 '[1]' marks in the same column as '[M1]' codes were dropped as part totals -> kept (right edge = codes').
49. One line with one mark for two parts, split ('e1 ... and e2 ...'): the mark goes where Dhruv expects it
    (map option 'marks_first'); a mark that covers two parts and cannot be split keeps the combined label.

## Batch 4 (2011-2012), found by Claude before round 26
50. A fraction printed inside a line ('R = V/I', '1/u') draws its numerator and bar ABOVE the line's text
    top. The cut between two parts ran under them, so that ink was in no piece at all (coverage, blocking:
    2011 MJ 51 p8, 2012 ON 63 p13). -> `extract.lift_over_thin_ink`: the cut moves up to the first white
    row, so a line keeps the ink hanging over it (pre-2013). Also '(d) (i)' on one line: the two cuts are
    now always merged to the higher one, instead of leaving a 3 pt sliver that is dropped with its ink.
51. 2011 MJ 52 and 61 print the question number as '1.' (with a dot). The old-layout parser only accepted
    a bare number, so it found no rows and those two papers had NO mark scheme at all - and nothing failed,
    because marks come from the question paper. -> `ms.py` accepts '1.'. Check: a paper with no `ms_p` in
    any question is a bug, not a scan (`ms_sweep` 'no table').
52. ms_map prefixes are matched against the text OUR table shows, not against the printed line: marks read
    '[1]' not '1', mark codes (B1, M1) have moved to the Marks column, the rest of a printed label
    ('& (ii)', ', (b)') is stripped, and a line of only sub/superscripts ('3', '240 240') is dropped.
    -> `ms_layout._mnorm` ignores those differences; never take a prefix from a sub/superscript-only line,
    and never cut a prefix in the middle of a word or code. Check: `ms_align.py verify` - every mapped
    question's row labels must equal the labels in its map entry (ms_align list alone does not catch a
    prefix that matched the wrong line).
53. Mapped rows were sorted by the letter only, so a mark scheme printing '(ii)' before '(i)' kept the wrong
    order inside a part. -> `ms_layout` sorts by every part of the paper, sub-parts included (round 26).
    This also corrected two approved papers (2005 MJ 05 q4, 2005 ON 05 q3).
54. Rebuilding single papers with `store.build` and no `store.py dupes <session>` afterwards empties every
    `same_as` list (614 files changed in approved years). -> always run `dupes` for each session touched.

## Round 26 (2011-2012 + round-25 re-checks), Dhruv 2026-11-12: 37 ok, 13 wrong
55. Splitting a printed group by meaning when the lines do not each mark one part (trace marks, table marks over
    readings and repeats, 'Both sets of temperatures') = guessing; Dhruv: keep Cambridge's grouping, our layout
    (MS_TABLE_RULES 20). Sign: you need a label across letters ('2(b)(c)', '4(e)(h)') -> keep the group.
    (2011 ON 51 q4, 2012 ON 51 q2, 2011 MJ 52 q1, 2009 ON 05 q2, 2011 ON 52 q4, 2005 MJ 05 q4)
56. A figure crop warning was dismissed after looking at the stored figure alone: it showed a whole-looking
    picture (a woman, a basket, a cliff) but the man at the top of the cliff was gone (2012 MJ 22/23 q4). Cause:
    the questions printed BESIDE the figure counted as prose above it, so the crop started under them. The
    pre-2009 rule for text beside a figure now holds to 2012; a label whose line was read together with that text
    ('basket of') is taken whole. ALWAYS compare a flagged crop with the page.
57. An underline under several words ('neatly and correctly') went to the next row when a row started on the
    line below: it is now owned by the words it is under (2011 MJ 62 q4(b)(v) 'line').
58. A fraction's numerators ('1  1' of 1/u, 1/v) and a superscript ('3' of cm3) are a text line of their own just
    above their line; when a mapped row started at that line they stayed in the row above (2012 ON 63 q4: '1 1'
    left in (a)(iii), the fractions in (b) without numerators). They now join the line below them (pre-2013).
59. A stray '_' printed at the end of a mark scheme became a row line (2012 ON 21 q12(c)(ii)) -> dropped.
60. '≥' printed with a re-encoded '[' in a symbol subset (2011 ON 51 'distance [ 5.0cm'): the glyph check now
    covers brackets too (pre-2013).
61. 'all 3  B1' + brace: one mark for three parts - shown as one merged Marks cell (MS_TABLE_RULES 21).
62. The paper's '[3]' after (a)(iv) is the block total of (a): stored on (a) now (MS_TABLE_RULES 23).
63. Map prefixes and printed order: entries of an '@original' map are still matched in printed order; a heading
    line ('trace:', 'Table:') starts the row of the first marked line under it, so its entry is the heading.

## Maths 0607 pilot M0 (2014 MJ, 2019 ON, 2021 FM, 2025 MJ), found by Claude in pass 1
64. Equation-editor fonts re-encode symbols: MathType 'MM*' fonts (2014-2024) and 2025 'AllAndNone' print × as '#',
    ÷ as "'", ≠ as '!', ≤/≥ as 'G'/'H', π as 'r', ∪/∩ as ','/'+'. The store drew '#' in the PRINT layout too (2025 MJ 21 q5).
    -> `store_text.MATHS_GLYPHS` (read by eye from a glyph sheet of every code) and `MATHS_WIDE` (2025: the same code is a
    digit or a symbol, told apart by its width: '2' 0.83 em = '>'), maths only. Shape matching (glyph_remap) was tried and
    is NOT reliable for these (≠ read as √). Check: maths_tex character check + store verify. New font in a later batch:
    make the glyph sheet again (/tmp script in CONVERSATION_LOG M0 entry) and add the codes.
65. Page 2 'Formula List' / 'List of formulas' is no question (coverage error on every paper); 'Answer all the questions.'
    / 'Calculators must not be used in this paper.' on the first question page was ink outside every piece.
    -> `extract.is_formula_page` (skipped like a blank page, kept as paper.formula_list), `layout.page_bounds` (maths only).
66. Investigation / modelling papers (5, 6): the introduction before Q1 and the 'B MODELLING' / 'Section B' text before the
    first question of part B belong to no question (it was lost, or glued to the last part of part A).
    -> `extract.maths_paper_parts`: paper.json `intros` (section, before, segments); store paper.json has their layout +
    LaTeX; every question of a section has `intro` = its index. Coverage counts them.
67. 2014-2024 investigation papers print no [n] per part: marks found 0. -> marks from the mark scheme (`run.py`, maths
    investigation only). Their 'Communication: seen in ...' rows are paper marks: the rows printed under them name earlier
    parts (criteria) and were taken as extra rows of those parts (2019 ON 51: 3(c) got 2+1). -> `ms.fold_communication`
    (paper.json `communication`); numbers in the 'Partial Marks' column (fractions, tables) are not marks
    (`structured_rows_table` PX). Checks: marks + communication = cover total.
68. Maths diagrams have no 'Fig.' caption (a triangle 'NOT TO SCALE', axes, grids), so no figure was cut and the
    website text would read the diagram's labels as text. -> `extract.diagrams` (maths only): clusters of drawings/images
    with their short labels, ruled tables of text excluded (they stay text + rules), grown to all ink (light grey grids
    too: `_grow_light`). Ids `..._diagram<n>`. Check: checks.py crop warnings - compare each with the page (pattern 56).
69. Mark schemes 2018+ have a 4th column 'Partial Marks' (M1 for ..., B1 for ...): the header was not recognised and rows
    with a drawn symbol had no 4-column frame to fall back to (2025 MJ 21 q3: partial marks inside the Answer cell).
    -> header name 'Partial Marks', Answer and Partial Marks the same width (Dhruv, MS_TABLE_RULES 24), 4-column default
    from the printed rules when no row can be re-wrapped.
70. 2014 maths mark schemes are portrait tables ruled into 4 columns with no header row; labels '2', '(a)', '(i)' sit
    apart and only on a question's first row. -> `ms_layout._maths_ruled`: our full label per row, our header, re-laid out
    like the landscape era (FORCE_WRAP). NOT finished in M0: rows with fractions / column vectors / long notes (2014 MJ 41
    q10, 21 q2) still break; see PROGRESS.
71. Maths mark-scheme rows full of fractions / brackets / graphs broke in the physics re-wrap (fallbacks, old paths).
    -> `pipeline/ms_maths.py`: per printed cell, lines by vertical overlap, unbreakable chunks, rows grow (Dhruv).
72. 2019 ON 11-13 schemes: header words not found -> default column limits read answers as labels; numbers of answer
    tables counted as marks. -> maths: the table's own column rules decide Q / Marks / Partial Marks columns (ms.py).
73. 2014 paper 6: part B numbers its questions from 1 again (paper and mark scheme) -> part B was glued to the last
    question of part A. -> they continue our numbering (extract.boundaries, ms 'B' token).
74. Diagram crops: tick labels beside an axis, sideways axis titles and long labels of tree diagrams were cut off; bar
    charts were taken for tables of text. -> labels taken again after growing; tables need column rules top to bottom.

## Round 27 (maths M0), Dhruv 2026-11-13: 17 ok, 23 wrong - most were simple and should have been caught by Claude
75. Process: pass 2 looked at a sample of mark-scheme tables and never ran `store.py verify` or a MS content check.
    -> PLAYBOOK 2a-2f / 3a: automatic checks against the PDF on every paper + full contact sheets before any round.
76. Dot answer lines ('.......') missing in the rebuilt question (2014 MJ 11 q11, 21 q5, 33 q3, 42 q6): 2014 dots
    are hidden ('hide') like physics working space -> the print view must keep answer lines. Check 2a.
77. Mark-scheme fractions / vectors broken in ms_maths rows: stacked pieces split into different lines or chunks
    (2014 MJ 21 q5, 22 q4, 31 q3 '1/8' '7/25', 33 q3, 62 q2; 2019 ON 43 q6 vector arrows over OA/AB). Small (raised)
    pieces must join the chunk under/over them; drawn arrows join the letters under them.
78. Mark-scheme pictures (Venn diagrams, sketches) broken in ms_maths: a shaded region drawn as a black triangle,
    a picture scaled into a strip (2019 ON 42 q8, 2021 FM 32 q9, 2019 ON 52 q3). Pictures/drawings of a cell move as ONE
    block with their clip; never split by line bands.
79. Stray short lines in Marks / Partial Marks cells (2014 MJ 11 q11(b)(ii), q12(c)): pieces of printed row rules.
80. Fonts not consistent in our MS (serif answers, sans header and bold sans marks, small 2014 text). Dhruv: ONE font
    for question and mark scheme, same size, bold/italic only where printed (MS_TABLE_RULES 25).
81. Diagram labels left outside the picture (2014 MJ 11/13 q12) and two overlapping crops of one diagram (2021 FM 62 q9,
    2025 MJ 43 q16, 53 q3, 62 q6 '2 images', 'image 2 has a line'): crops must be merged / not cut through text.
82. 'NOT TO SCALE' (2025 MJ 23 q17, 43 q6): Dhruv's rule: it is part of the diagram -> always inside the picture.
83. A MS row missing: 2021 FM 42 q4(b)(iii) has a row in the printed scheme -> parse check per part (2b).
84. Digits of a number printed with thin spaces ('0.003 094 8') drawn with a gap too wide (2025 MJ 21 q2, q3).
85. Question tables (2019 ON 61 q3(b)) and 2019 ON 52 q3 render problems in the rebuilt question -> 2a.
Fixes made in the same chat (2026-11-13, before the re-check round):
- 76: 2014 dotted answer lines are rows of tiny pictures -> drawn as dots (store, maths); 2014 nameless 'TT..o00' fonts
  are Times -> serif by the font's serif flag (the rebuilt 2014 questions were in a sans font).
- 77: ms_maths bands: a drawing-only band (fraction bar, vector arrow) and a band of small raised text join their
  neighbours; MT Extra arrows ('JJG') are drawn glyphs; mark scheme scaled so its normal text is 11 pt.
- 78: ms_maths picture cells: curves/sketches/shaded areas (> 30 pt) and pages with a broken text layer are kept as the
  printed picture of the cell (axis labels with it); ruled inner tables stay text.
- 79: row-edge rule pieces and long lines in Marks / Partial Marks with nothing written over them dropped.
- 80: one font: the question paper's family for the whole table (header, labels, marks, Total), 11 pt.
- 81/82: diagram crops: 'NOT TO SCALE' always taken (up to 200 pt away), sentences on a crop's edge cut off, a line of a
  part label is question text, crops touching across a part boundary merged, light grids (< 253) grown.
- 83: '4(b)(iii)(a)' (a 4th level) read as a row of 4(b)(iii) with its full label (ms.SUB4, maths).
- 84: digits grouped by thin spaces -> '\,' in LaTeX.
- New tool `pipeline/maths_check.py` (ms_words, ms_overflow, ms_overlap, ms_font, fig_overlap, not_to_scale) - PLAYBOOK 2b-2d.
Known open: 2025 MJ 53 q3 (the part boundary cuts through the pyramid diagram); 2014 MJ 43 q3(b) inequality signs of
the 2014 symbol font not read in the mark scheme; 2014 MJ 62 p4 kept as pictures (broken text layer); 6 questions still on
the old MS paths (2014 MJ 22 q2, 43 q9, 2019 ON 11/12 q8, 23 q3, 62 q5).
86. 2014 maths fonts are nameless subsets ('TT1F0CAo00'): bold labels, marks and codes (M1, B1, FT) were drawn regular
    (store verify: 2-8 % ink missing in 2014 MS rows). -> `store_text.nameless_bold`: a font is bold when its printed
    letter widths match Times Bold better than Times Roman (cached per document). Found by PLAYBOOK 2a (store verify),
    not by Dhruv: the strict checks work.
87. Equation editors put the operators of one formula ('−', '×') in ONE text run, far apart: the run was drawn as a
    stretched word over the digits (maths_check ms_overlap '−×' / '2'). -> maths: a run is split at a gap > 1.5 pt.
88. A long mark-scheme answer printed over several lines (the printed Answer column is wider than ours) was wrapped
    line by line: ragged lines ('previous / numerator.'). -> `ms_maths._cell` joins text-only lines with the same indent,
    a normal gap and a full previous line into one paragraph and re-flows it in our column (MS_TABLE_RULES 26).
89. Nested / continued fractions (n/(1 + n/(1 + n))) were turned into flat LaTeX that passed KaTeX AND the character
    check: both checks test form, not meaning. -> `maths_tex`: a shorter fraction bar inside an outer one with text over
    both = 'nested fraction' -> the part is shown as the printed picture. Found only because Dhruv asked how the sequence
    was treated: PLAYBOOK 2c now asks to compare the LaTeX of every part with a stacked layout against the page.
90. Ruled tables inside question text were read as one jumbled LaTeX line. -> `maths_tex`: >= 3 column rules and >= 3 row
    rules in a unit = 'table' -> printed picture (105 parts in M0). Printed layout (store units) was never affected.

### Round 28 (25 of 34 wrong) - why the strict checks missed them: they tested CONTENT (every word present, nothing
### overlapping), never APPEARANCE (font, width, spacing, cut pictures). maths_check.py now has appearance checks.
91. Q labels, header and Total of the maths MS were given GUESSED widths (0.5-0.55 x size x letters) and the renderer
    stretches text to its width: '5(a)' 22.6 pt for 17.7 pt -> a 'wider font'. -> `ms_maths.text_width` (real Times /
    Helvetica metrics) for every word we make; labels normal weight, header and Total bold (Dhruv). Check: ms_stretch.
92. Rows were cut at the top of their first text line and no space was added above tall maths: fractions touched the
    row's top rule or the line above. -> `ms_maths._pushes`: 4 pt above a row's highest ink, 3 pt above and below a line
    with stacked maths, applied across all columns at that height (labels and marks stay level with the fraction's
    middle, as printed). Check: ms_edge (ink closer than 2 pt to a row rule).
93. A MS row ended 6 pt under its last text line or image: vector drawings (Venn diagram, sketch) were not counted, the
    bottom of the drawing was cut (2019 ON 42 q8). -> ms.py (maths): drawings in the row (not table rules / shading) count.
94. 'Graph = 15 straight lines' (round 27) also counted root signs and brackets: a long answer full of square roots
    became a half picture with loose words in the Marks column (2025 MJ 61 q4). -> a grid needs >= 3 long vertical and
    >= 3 long horizontal rules; text on the same line as a drawing goes into the picture with it.
95. A printed picture lying over its own heading ('Correct diagram', 2021 FM 32 q9) was copied with the half-hidden text
    and a light grey band. -> the picture starts under the heading (heading = our text); near-white (> 232) = paper.
96. Straight lines have EMPTY boxes in PyMuPDF and `Rect |= empty` does nothing: grids and axes never widened a diagram
    crop (2014 MJ 11 q12: dots without their grid and 'Diagram 1-4'). -> line boxes get 0.3 pt each side. Check: fig_cut.
97. A diagram crop took the part's question line ('(ii) Sketch the model ...', '(b) Shade P∩Q′', 'So N(6, 4) = ...'):
    pieces of the line were each < 22 characters. -> whole printed lines are judged; a line starting with a part label,
    or a line above / below the drawing and off to its side, is question text. Check: fig_text.
98. A box of words (arc / circumference / ... 2014 MJ 11 q4) was cut as a picture. -> a cluster made only of the box's
    edges with words inside stays text + rules.
99. 2025 'AllAndNone' (one font holding regular, bold and italic Times) was read as SANS, and the one-font rule then put
    the whole 2025 mark scheme in sans too; bold labels '(a)' came out regular (glyph_styles was tuned on physics sans).
    -> maths: AllAndNone = serif; `store_text.maths_styles` reads bold / italic from Times letter widths + slant.
    Check: q_font (any sans word in a maths question).
100. 2014 nameless fonts: italic x, y, their drawn upright. -> `store_text.nameless_style` (regular / bold / italic /
    bold italic by letter widths against the four Times fonts).
101. Recurring-decimal dots are letters of equation fonts (MMEtc 'o', MT Extra code 5 and 'i'): written as the letter
    'o' squeezed to 1.8 pt they drew a blob over the digit (2019 ON 61 q3). -> kept as drawn glyphs (exact shape and
    place); EuclidMathTwo '-' = '≤'. Symbol sweep of all M0 equation fonts: no other unmapped letter left.
102. Graphs in MS cells drawn from many short straight pieces with dashed grids were not seen as drawings (no curve
    over 30 pt, no long grid lines): laid out as faint loose lines, axis numbers lost (2014 MJ 42 q2, 2019 ON 41 q11).
    -> `_picture_cell`: axes (a long vertical line crossing a long horizontal one) = a graph = picture.
103. A MS row starts 4 pt above its label, but maths prints things higher: a numerator ('144' over '233', 2014 MJ 52
    q1(b)(ii)), a rotated table label ('All pos', 2021 FM 52 q3), a table's top band (2014 MJ 62 q1) went into the row
    above. -> ms.py `_lift` (maths, both row finders): while a word or drawing crosses a row's top cut, the cut moves
    up above it (not above the previous label's line).
104. The round-27 re-flow joined separate answer lines ('... -1.241' + '[x =] 1.13 ...', 2019 ON 42 q12). -> only a line
    that goes on with a sentence (starts with a lower-case word, not 'or' / 'and') is joined.
105. The 'heading under a pasted picture' rule (pattern 95) cut the top edge of a DRAWN Venn box (2021 FM 42 q9). -> only
    for pasted pictures (images); and the whole heading line is our text (only its first word was kept).
106. Cell shading printed as many thin grey strips counted piece by piece (< 400 pt2 each): the table was laid out as
    items and the strips landed in the wrong cells (2019 ON 51 q1(b)(ii)). -> shading area is added up.
107. A long answer that wraps in our narrower column moved only its own column: the Marks / Partial Marks lines stayed
    beside the wrong answer line (2025 MJ 61 q4). -> two passes: each column's growth by printed height, then every
    column is laid out with the largest growth at each height.
108. 2014 nameless SYMBOL subsets re-use letter codes: '<' printed as <=, '.' as >, 'Y' as <=, 'I' as >= (2014 MJ 43 q6,
    q3(b)). Glyph names lie (the <= glyph is named 'less'). -> `store_text.symbol_subset`: a nameless font with a
    character far off every Times width (a '.' as wide as a '>') is a symbol font; its one-letter spans are kept drawn.
109. fit_crop (store) took a part's question line into a diagram crop again: maths part lines are indented under their
    label, so they never counted as sentences ('(ii) Sketch ...', 2021 FM 62 q9). -> fit_crop(maths=True): a line
    starting with a part label, or a full sentence, or a line above/below the drawing and off to its side, stays out.
110. A diagram crop grew down through a ruled table under it (2019 ON 62 q3). -> crops stop at tables / boxes of words.
111. A rounded box of text (curved corners, 2021 FM 62 q6) was cut as a picture. -> straight sides + small corner arcs
    = a box (pattern 98).
112. The next section's title ('MODELLING ...' 2021, 'Modelling: ...' 2025) went into the last MS row. -> it ends the
    table like a 'Question' header.
113. A printed line hanging right ('+ 8[corners]') kept its indent and crossed our column rule; two printed lines joined
    by a tall root sign were wrapped piece by piece and drawn on top of each other (2025 MJ 21 q15). -> the line moves
    left to end at our edge; joined lines are one block (scaled if wider than the column).
114. Long text lines just under a drawing went into its cell picture (2025 MJ 61 q1: a table and its notes shrank into
    one small picture). -> words longer than 6 letters join a picture only inside the drawing's own height.
115. Symbols (x, <=, ÷, °, π) were drawn in sans in maths papers. -> maths: Liberation Serif when it has the symbol.
116. Check false alarms fixed: ms_stretch only for words WE make (printed words keep printed widths); ms_piccut and
    fig_cut ignore a straight table rule beside the edge.
117. A ruled table 15 pt under a diagram joined the diagram's cluster (drawings within 20 pt), so the table test never saw
    it alone and the crop took the table (2019 ON 62 q3). -> ruled tables (>= 3 rules with the same ends, vertical rules,
    text in most rows - not a grid) are found BEFORE clustering and kept as text + rules.
118. An empty answer box beside a formula was cut as a diagram (2025 MJ 61 q5). -> an empty box < 40 pt tall is no diagram.
119. An equation line under a graph ('f(x) = (3x + 2)/...', 2019 ON 43 q12) was half inside the crop. -> a line with '='
    fully above / below the drawing is question text (extract and fit_crop).
120. Broken text layer (2014 MJ 62 p4): words outside the drawing's height were laid out as text OVER the cell picture,
    and the picture's top was clamped to the graph (the formula above it was lost). -> broken page: the whole cell is
    the picture, from its first ink.
121. Graphs traced in short pieces with no long axis line (2014 MJ 42 q2, 43 q6). -> 20+ pieces touching no text, or 5+
    slanted pieces longer than 8 pt, spread over 60 x 30 pt = a drawing (root-sign ticks are 2.7 x 5 pt, beside text).
122. A row lifted over the table header ended at the header (it counted as 'a new table below'): the first row of a page
    lost all its content (2025 MJ 61 q1(a)). -> a header above the row's label never ends the row; the first row's lift
    stops at the table top.
123. Main column rules drawn in 6 pt pieces: the lift climbed up them into the row above (2021 FM 52 q4(c)(ii) took
    4(c)(i)'s lines). -> verticals at an x where the page's verticals add up to > 30 % of the page height are main
    column rules and never lift a cut; an inner table's border does (2021 FM 52 q3(b): its top row came back).
124. Pasted pictures (images) were not seen by the lift. -> images count.
125. Notes under a table went into its picture because a root sign in them counted as part of the drawing. -> a cell
    picture takes the main clusters of drawings (>= 30 % of the largest); small marks standing apart stay text.
126. A rotated label ('All' left of 'pos', no text item) was cut at the picture's left edge. -> cell pictures grow
    sideways while ink is cut, inside the cell.
127. The header's grey shading pokes 2 pt into the first row of a page: its area made the cell a 'shaded' picture with
    the text drawn twice (2019 ON 63 q6(b)(i)). -> anything lying wholly in a row's top / bottom 3 pt is the neighbour's.
128. 2025 'AllAndNone' also re-uses letter codes for symbols ('+' printed as the cap sign, 'l' as a prime: 'P + Ql' for
    P∩Q′, 2025 MJ 43 q16). -> a glyph that is not its character's usual glyph AND matches no Times width (> 0.02 em off)
    is a symbol: kept drawn (digits and . , excluded).
129. A drawn glyph's cut (its character box) holds the ink under it too, and one cut was reused for every same glyph
    of the paper: a recurring dot cut over '0' drew '0' over '3' -> theta (2019 ON 61 q3 MS). -> maths: one cut per place.

### Round 29 (21 of 39 wrong; fractions now right)
130. 2014 prints a full-width rule between questions: kept at the end of every question. -> store (maths): a rule
    > 85 % of the width in the last 10 pt of a block is dropped.
131. A short underline in the Marks column (printed total line) drawn as a stray line. -> the Marks column holds no
    drawing (MS_TABLE_RULES 28).
132. The question number '12' went into a diagram crop through the sideways-label passes (they skip _label_like). ->
    a 1-2 digit line at the left margin (x < 62) is never a label (extract and fit_crop).
133. 2014 MJ 22 q2: grids drawn in the answer have tall lines too, the column finder found 5 'rules' and gave up -> old
    layout with stray '}' and no grids. -> when not 2-3, keep only the full-height rules.
134. Tables in MS cells were pictures (Dhruv: 'lines and box and text, as in physics'); laid out line by line they fell
    apart (shading strips, dotted rows). -> `_has_table` (>= 2 row rules running most of the width): every item inside
    the table's rules is one rigid block (`_emit_block`); boxes around numbers are no table.
135. A pasted graph covering its own heading ('Correct sketch' drawn twice, 2021 FM 62 q9(d)(ii)). -> a text line in the
    top 30 % of a pasted picture is the heading: our text, the picture starts under it.
136. A light grey band of a pasted screenshot and the cell's row rule were kept in the picture (2021 FM 32 q9). ->
    pasted pictures: lighter than 230 = paper; the picture region stops at the row / cell rule (never pixel-stripping:
    that took the Venn box too).
137. Review page: stored figures under the question were drawn at 96 dpi beside a 192 dpi question ('shrunk'). ->
    review_assets.fig_img at the question's scale.
138. (process) Two Claude passes doubled the time without catching appearance faults. -> ONE round: rules on all papers
    (claude_check.py checklist) + side by side only for doubtful items, each passed with a reason or fixed as a class.

### Round 30 - found in Claude's ONE check round (before Dhruv's round)
139. Pasted screenshots: the global 'lighter than 229 = paper' cut (136) erased graph grids and pale curves (2014 MJ 31
    q15, 33 q15). -> pasted pictures keep everything darker than 252; a light tone is paper only when it is a BAND
    (>= 10 rows/cols of one tone), a SMOOTH area (5x5 window spread <= 4) or the background tone that reaches the
    picture's edges (`ms_maths._erase_bands`). Shading inside a Venn box never reaches the edges (2025 MJ 11 q16).
140. Table lines in a cell: the rule 'thin vertical taller than half the row = a column rule' removed every vertical of a
    tall table row (2014 MJ 62 q3). -> >= 3 thin verticals with the same span inside the Answer column are the table's
    own (`grid_v`); rules are drawn over the shading.
141. A heading above a DRAWN graph ('Correct sketch') went half into the picture and half into our text -> drawn twice
    (2019 ON 41 q11, 43 q3, 43 q12, 2025 MJ 31 q18). -> a text line (> 8 chars) ending above the drawing's top, or our
    text over the top 30 % of it, is the heading: our text, the picture starts under it.
142. Column finder summed the lengths of a graph's grid line drawn 3 times over itself: it out-measured the table rules
    and the whole mark scheme fell back to the general layout (2014 MJ 43 q9) - no check looked, as every maths check
    needed the maths layout. -> covered height = UNION of the pieces; new check `ms_mode` (any fallback is a hit).
143. A tall nested root sign (sqrt of a fraction, 33 pt) counted as a 'sketch' -> Partial Marks cell became a cut
    picture (2025 MJ 21 q15). -> `_root_sign`: a bar along the top of the path is a root, never a sketch.
144. Rotated row labels ('1 neg') boxed as level text: split from their table, '3 neg' under it (2021 FM 52 q3). ->
    rotated text gets its real (vertical) box; rotated labels beside a table and whole unruled table rows right
    against it go into the table's rigid block.
145. The y-axis of a sketch standing near the column rule taken for a column rule (2025 MJ 61 q5(a)(v)). -> a vertical
    in the Answer column met by a horizontal axis inside its height is an axis.
146. A rule printed as 12 pt dashes (2014 MJ 62 p4): each dash too short for the row-rule tests -> stray lines and
    partial-marks pictures. -> pieces on one line are judged by the whole run.
147. (check) ms_words counted text printed twice on top of itself twice (tick labels of 2014 graphs): false 'missing'.
    -> the check dedups by position, like the layout.
148. (open) 2014 MJ 62: marks found 39 of 40 - q6(f)(ii) [1] is not read (QP pages 9-10 have no text for the mark
    brackets). Paper not approved until fixed.

### Round 30 (14 of 40 wrong) + round-31 Claude check
149. Stray verticals in Partial Marks (2014 MJ 11/12/13/42): the sketch-axis rule (145) took column-rule pieces for axes.
    -> axis rule only inside the Answer column (already fixed before the round-30 images were cut; verified 0 across all papers).
150. Shrunk text (2014 MJ 12 q9(c), 42 q1(e)): printed lines joined by a tall sign / a superscript were scaled as one
    block. -> (Dhruv: 'take the extra space, a whole step may start on a new line') bands split unless a fraction bar /
    stack / root joins them; a piece wider than the column wraps between parts that do not overlap in x; several
    fraction bars drawn as ONE path are split into bars; a line ending mid-step ('÷ their', '=') joins the next.
151. Boxed formula / small answer boxes as pictures (2014 MJ 62 q3, 2019 ON 53 q1) -> extract: a box around a short
    formula = text + box lines; only small empty boxes on equation lines = no diagram.
152. Two drawings side by side at one height = ONE picture (2014 MJ 43 q13).
153. Word 'double' table border drew two top edges (2021 FM 52 q4) -> corner pieces dropped, column rules reach the rule.
154. 2014 MJ 62 marks 39/40 (148): the broken text layer prints words as overlapping pieces ('(i'+'ii)', '1F'+'FT') ->
    pieces that overlap are joined; paper now 40/40.
155. Faint mark-scheme graphs (Dhruv: redraw + darken): graphs drawn as lines are redrawn by us (curves of tiny strokes
    joined into one polyline, curves darker / thicker, grey grids stay light); pasted screenshots: thin ink x 2.4
    contrast, shading keeps its tone; shaded-area sketches stay the printed picture.
156. (found in the check) a graph's grid + numbers looked like a table (coloured curve / polyline / tiny strokes =
    graph); table-rule search used fraction bars far above the grid -> grid = its verticals; rows against a table join
    it only if their cells line up with its columns and hold no words.

### Round 31 (36 of 40 ok) - M0 approved
157. A table placed at its printed height ran into OUR re-flowed text above it (2025 MJ 62 q4(b)) -> the table starts
    under our text as placed.
158. A chart's thin black frame darkened like a curve: a black box 2 pt from the y-axis (2019 ON 41 q11) -> a frame
    on the outer edges of a gridded graph is drawn light grey like the grid.
159. A Word double border's short corner pieces were outside the table-rule search (2021 FM 52 q4, 2025 MJ 62 q4(a))
    -> all rule pieces inside the grid's box (+10 pt) belong to the table.
160. (limit, not a bug) Pasted screenshot graphs (2014 MJ 31 q15 ...) are pixels only: contrast raised, never redrawn.

### M1 Claude check (2024 FM - 2026 MJ, 90 papers)
161. New equation-font codes in 2024-2026 papers: MMBinary j/k (∪ ∩), MMEtc c/g (° ⋯), EuclidMathTwo and Calibri
    F084/F085 (≤ ≥) -> MATHS_GLYPHS; maths_tex knows ⋯ ⩽ ⩾. New font: make a glyph sheet (crop each unknown code).
162. Paper-6 notice without 'task' ('The modelling starts on the next page.', 2024 MJ 61) -> layout regex.
163. MS label typo '9a)(ii)' (2024 MJ 43) -> label_text reads it as 9(a)(ii).
164. ms_align list read labels only at y == 14.0 (maths labels sit at 13.97 or lower) -> every maths question was
    listed; maths: the top Q-column word; a 4th-level label belongs to its part. (Was open since M0.)
165. 2026 MJ mark schemes: 5th column Guidance -> 5 columns, Answer : Partial : Guidance = 40 : 30 : 30 (Dhruv);
    gated by 'Guidance' in the stored MS header.
166. A fraction bar took only the numerator band; the denominator stayed its own line and another column's growth
    pushed it away -> a band ending in a bar takes the band under it (inside the bar's width).
167. Lines of one cell overlapped or ran past the row bottom when other columns' growth and the cell's own wrap met
    -> each line starts under the line placed above it (+ its printed gap); bottom = last placed ink.
168. Two fraction bars 0.06 pt apart in height (Answer and Partial Marks) joined into one rule over the Marks column
    and were dropped -> a rule run never takes a piece left of it. Also in approved M0 (2014 MJ 41 q11, 52/53 q4,
    2019 ON 42 q10, 2025 MJ 13 q7, 21 q22, 43 q17): re-shown.
169. Diagram label pieces ('Q', 'S', '65') over pasted pictures taken as a heading -> empty picture crop, crash;
    a heading line needs 4+ letters; empty crops are skipped.
170. Diagram crops: a sentence BESIDE the drawing moved the top through it (2025 ON 51 q4, half a grid lost) -> cut
    at the side (pixel test); vector pieces above (rider over scooter) chain in; axis titles up to 7 words and labels
    touching the edge are taken in (7 approved M0 crops gained their axis title / last label: re-shown).
171. A note across the table (a merged row 'For all parts accept ...', or a band inside a row 'In parts (a)(ii)(b)
    and (a)(ii)(c) ...') was cut into our columns or lost -> one full-width cell; column rules stop at a band; the
    next section's title row is never a note.
172. 4th-level labels printed without the number '(a)(ii)(b)' (2024 MJ 41 q2) -> ms.NONUM4.
173. A picture cell that fell back to text laid its heading out twice (2026 MJ 21 q7/q10, 23 q7: every word twice)
    -> the heading placement is undone when no picture is made.
174. Section-wide note 'Throughout the modelling allow ...' (2026 MJ paper 6) was glued to one question's end and
    the next's top -> ms.section_notes cuts it out and puts it on top of EVERY later question (Dhruv), one cell.
175. 2024-2025 section titles 'Modelling DELIVERIES BY SCOOTER', 'Modelling Waste Plastic', a bare 'Modelling' were
    not titles -> shown as the last row of the question before; header regex takes title words.
176. Dotted table rules printed as runs of 1 pt wide pictures were lost (2024 MJ 53 q4(a); also approved 2021 FM
    52/62: re-shown) -> 2+ thin pictures in a run = one dotted line of ours (mark schemes only).
177. A picture cell under a heading started at the drawing's top: a numerator / labels printed above the pasted piece
    were cut (2024 ON 41 q5(a)) -> the picture starts at its own first ink under the heading; a heading needs 4+
    letters (a numerator line is never a heading).
178. Every row of a table inside a cell got the fraction margin: a big gap under long tables (2024 ON 62 q1(b); also
    approved 2025 MJ 61 q1/q2: re-shown) -> table rows (2+ cell rules) are not 'tall' lines.
179. Items under a sub-row rule inside a picture cell were outside the crop and lost (2024 ON 61 q2(d) formula,
    2025 FM 62 q12 pasted '≤'); a power on the heading line was cut ('k²') -> items the crop leaves out are laid
    out as text / pictures; small raised text joins the heading line.
180. A text line under a sketch went half into the picture (short words) and half to our text: drawn twice (2025 ON
    63 q1 'Correct sketch passing through', 2025 FM 42 q9) -> the whole line goes to our text.
    Open: a small pasted symbol ('≠' image) inside a text line still makes the cell a picture and doubles the line
    (2025 FM 62 q5(b)(ii)) - sent to Dhruv's round as a recheck.

### Round 32 (M1: 12 of 30 ok; 14 of the 18 wrong should have been caught by me - START_HERE 2c)
181. Unit pictures were rendered WITH the page text: words under a clipped image's box were drawn twice and looked
    bold (2025 ON 61 q4 first line, 51 q4) -> pictures are rendered from a text-free copy of the page (maths).
182. Merged-font (AllAndNone) bold read from the page render mixed neighbouring ink: bold '(c)' missed, regular glyphs
    bold -> stroke weight from the font program's outline; a character's most used shape is regular (maths).
183. 'Question 11 is printed on the next page.' stayed in the question (38 questions, M0 too) -> page_bounds + checks.
184. Mark-scheme label slip '15(d)' for the paper's 15(c) -> one orphan row goes to the one free leaf at its level.
185. (repeat of 171, my own fix) a note band at the row's top got our rule over the row border: double edge.
186. Tables in MS cells: Dhruv 'make similar but proper' - rule pieces snap to one grid and join (no step at a shaded
    cell), a missing outer edge is drawn, stubs above the table dropped (2025 MJ 61 q2, 2014 MJ 31 q5). MS_TABLE_RULES 32.
187. Sub-row rules inside a row were dropped: answer lines no longer lined up with their marks (2025 ON 23 q15 'line
    between A1 and M1', 2026 MJ 62 q6) -> redrawn between the placed lines when every column is aligned there.
188. Steps with fractions never re-flowed; wrapped rows took the fraction's height ('7.5 oe' alone, 'of x' far below)
    -> re-flow allows bars / roots; rows aligned on baselines, each row as tall as its own pieces.
189. Calibri F084 (invisible, opacity 0, glyph 0) was mapped to '≤' (pattern 161): a second ≤ drawn -> dropped.
190. (repeat, left OPEN in round 32 - never again) a small pasted symbol in a text line made the cell a picture and
    the line was drawn twice (2025 FM 62 q5) -> a picture <= 24 x 90 pt inside a text line is a piece of the line.
191. A labelled rectangle beside a diagram (same band as NOT TO SCALE) was left out of the crop and redrawn as lines
    (2025 ON 23 q15) -> short-label / empty boxes on a NOT TO SCALE band join the diagram.
192. MS graphs printed as calculator screenshots (colour, blurry) -> drawn again from the function the question gives
    (pipeline/ms_graphs.py SPECS: function, window, ticks as on the question's axes; black curves, light grid, function
    in a box top right, 2nd curve dashed). New screenshot graph: add a SPECS line (the check sheet shows it).
193. MathType minus (MMTimesRoman '-') read as a hyphen left a gap ('5- 1/2x') -> mapped to '−' (store_text).
194. Re-flow joined lines across a printed sub-row rule ('... or better' + next sub-row '32.8 km/h' in one cell,
    2024 FM 62 q9(c); 25 questions) -> never join across a rule (ms_maths re-flow, CTX subrules).
195. A column that wraps more than printed (5-column Guidance) left no room for the sub-row rule: the rule was dropped
    -> the row under the rule moves down so the rule fits (2026 MJ 63 q6(b)).
198. A rule that would run through a line (a mark '1' beside the table above its '18', 2026 MJ 62 q6 - Dhruv round 32
    'all lines align with their answer'): the columns under the rule move down to their printed offsets (not to the
    same top: a centred cell stays lower), only where the rule would otherwise be dropped (everywhere broke good rows).
    Text around a table and the table itself now count for rules (placed_all).
199. Text under a table in a cell did not move down with the table (2024 ON 63 q6: a rule ran through 'or') -> it
    starts under the table as placed.
200. Maths notices 'Question 4(b) / 10(c)(i) and (ii) is/are printed on the next page' (6 papers, found by checks).
196. A task heading with no section letter ('Modelling   Helix', 2026 MJ 63) was not found: no intro, no task record
    -> extract.TASK_HEAD + 'You are advised' on the next lines; letter by order.
197. Paper 5/6 tasks as ONE record (Dhruv round 32): pipeline/tasks.py writes task_<S>.json (id ..._t<S>): intro as
    stem, every printed question as a part (printed numbers kept: renumber skips qnum/mslabel for type 'task'), one
    MS (header, section note once, one Total). Per-question records stay for the checks and point to it ('task').

## Round 33 (Dhruv, 2026-11-17: 9 of 23 wrong)
201. Graph labels in drawn MS graphs: small (7 pt), fractions as fractions, placed where no curve, axis or tick number
    is (ms_graphs); a label only where the printed graph has one.
202. 'y2 - y1' printed as one subscript chain (sign and second letter at subscript size): back to normal size, digits stay
    subscripts (ms_maths._sub_chain).
203. Signs in the 'symbol' face were drawn in DejaVu Sans, far wider than printed ('>' ran into '9'): signs use the
    paper's font, centred in their printed width (ms_maths OPS_SERIF).
204. A part label whose bold was not read ('(c)', 2025 ON 32 q15): bold + partlabel when it leads its part's first line.
205. An intro picture running on beside the first question (the scooter, 2024 FM 62 B) was cut at the question's top:
    its lower part joins the intro (store.paper_record).
206. Figure SVGs lost the width of every space (MuPDF redaction rewrites text runs: 'Reflectioninleftdiagonal'): each
    glyph goes back to its printed x (render._respace, maths only).
207. A formula with a root sign ('H1 = piD sqrt(1 + (h/t)^2)') was cut as a diagram: text + root sign (extract, maths).
208. An MS picture took the top of the text line under it, and tall-bracket pieces went into the picture: the picture
    stops above our text, bracket pieces and their line stay text (2026 MJ 63 q9).
Passed with reason: 2024 FM 62 task A empty magic squares are vector drawings (lines), already crisp - Dhruv: 'your call'.

## M2 (2026-11-19) - found while building the two-pass flow
209. fontTools was not in requirements.txt: on GitHub every `from fontTools ...` failed and was swallowed - ms_maths fell
    back to the physics layout ('wrap'/'scale'/'cell': Partial Marks inside Answer, codes in the Answer column) for 1682
    questions in the LAST M1 Action run, and bold / symbol-font reading (patterns 182, 108) never ran on GitHub. The M1
    approval committed that Action output: ~880 approved maths questions (M0 + M1) were in the fallback layout. This was
    also the real cause of 'local store.build differs from the Action (font family)'. -> fonttools pinned in
    requirements; run.py imports it; ImportError is never caught (ms_layout, store_units, store_text). Check: reasons.py
    ms_mode class must be 0 after every GitHub build; any 'No module named' in the Action log = stop.
210. (checks) ms_sweep tested 'code left of x 470' (physics columns): in maths every 'M1 for ...' of Partial Marks was a
    hit -> maths uses the table's own Answer / Marks edges. ms_align globbed the whole bank per question (20+ min for 11
    sessions) -> direct path (1 s).
211. (tool) Local ms_rebuild without the session's printed PDFs: every picture cell silently fell back, so the local result
    differed from the Action (164 'changes' of 253 were this, not my fixes). -> ms_rebuild.py exits unless the PDFs are
    fetched. Measure blast radius only with the PDFs on disk.
212. 2023 MJ 33: 'Answer all the questions.' with Question 1 printed 13 pt under it - the notice cut (y1 + 3) took Q1's label:
    0 questions; checks.py then crashed and left 10 papers unchecked. -> page_bounds stops above a question number;
    checks.py reports an empty paper as blocking instead of crashing.
213. A formula wider than the Partial Marks column (one fraction with a long numerator, a long root) was clipped at the
    column edge in the re-flow paths. -> the unbreakable piece is scaled to fit (>= 60 %, MS_TABLE_RULES 30).
214. A 2x2 px image stretched under a formula line (invisible mask) made the cell a 'picture': the formula was half picture,
    half text (2022 ON 43 q5(c)). -> images of <= 16 pixels are no pictures (store, maths). Open: the '[...]' dots there.
215. Re-flow joined a new marking point ('B1 for ...', 'FT ...', 'If ...') to the line above: open_end() looked at the widest
    line of a joined paragraph (ending 'or') instead of its last line. -> last printed line; code-led lines never join.
216. A question whose MS is mostly a small printed table (8 pt) got a small median size and the whole scheme was scaled to
    ~15 pt (2023 MJ 53 q6, 2023 FM 52 q1/q2). -> the paper's most used MS size decides when the question's is < 90 % of it.
217. MS labels: '12(a)(i)' printed twice (the second = 12(a)(ii)) -> rows past the first leaf's marks go to the one free
    leaf when the marks match (run.py); '5(a)(iv)' wrapped over '(b)' in the Q column -> one label 5(a)(iv)(b) (ms.py).
218. A sub-row rule was redrawn through text laid out under a cell picture ('[on third roll] ...' struck through, 2021 MJ 51
    q7). -> a rule is never drawn through a word (no rule rather than one through content).
219. Tables in MS cells fell apart: rules starting at the cell's left edge were taken for sub-row rules, and a table whose
    rows are cell fills (no row rules) was taken for a shaded picture (2023 FM 62 q1/q2). -> one-ended rules crossed by
    >= 2 column rules are table rules; fills count as row lines; >= 4 column rules over the grid = a table.
220. A line running on past a table ('x = 2 and y = 3 or x = 3 and y = 2' under the bins table) was half pulled into the
    table block: its tail drawn at the cell's left ('x = 22', 2022 MJ 61 q3). -> a printed line that does not fit the
    table's width is a sentence, never a table row.
221. One 16 pt equation-font letter ('m' of m²) made every 11 pt line of the cell 'small raised text' that joined the line
    above: words moved paragraphs and a big gap opened (2021 ON 63 q1(c)). -> 'small' is measured against the cell's
    normal size (most used), not its largest letter.
222. Labels inside a Venn frame ('Sandwich', 'Fruit') were taken as a heading: moved out as text, the frame's top cut
    (2023 ON 12 q20). -> text inside a drawn frame is never a heading.
223. A table printed at the very top of its row lost its top edge (dropped as the row's rule) and kept rule stubs (2022 FM 52
    q4). -> an inner rule with the table's own column rules hanging under it is the table's edge.
224. 2026 MJ (5 columns): no Total row at all (_own_total accepted 3-4 columns) - in the M1 approval too. -> 5 columns:
    Total in the Marks column (MS_TABLE_RULES 8). 256 approved questions gain their Total row.
225. Diagram crops kept question text above / below the drawing: the tail of 'shade A∪B.', part lines '(a) A′∪B′',
    '11 (a) On the Venn diagram ...', the question number, 'f(x) = ... for ...' under a graph, '... shape is 7√3/4.'
    (9 crops). -> fit_crop (maths): a line above / below all drawing ink that is a part line, a question number at the
    margin, a 'f(x) = ... for' line or a sentence running past the crop is cut off; strokes on a text line (|..|, roots,
    bars) are text, not drawing.
226. New equation-font codes: MathematicalPi-Six N Z Q R (ℕ ℤ ℚ ℝ), MMRelation 1 ; (⊂ ⩽), MMEtc k (…), MMaEtc g (⋯) were
    drawn as plain sans letters (q_font). -> MATHS_GLYPHS + maths_tex.
227. Page furniture at a page top / bottom: 'The modelling task starts on the next page.' at y 61 (rule needed y > 100) and
    an answer line '..... [3]' printed 0.2 pt into the box of 'Question 12 is printed on the next page.' was cut off with
    it (2021 ON 61 marks 57/60). -> notice at any height; the line above it stays.
Known open (M2, written down after 2-3 tries): a tree diagram cut into two crops (2023 MJ 32 q11), a box of words taken into
the circle's crop (2023 MJ 11 q3), a rounded formula box kept as a picture (2022 ON 61 q6), the dotted '[...]' of 2022 ON
43 q5(c) lost. Status 'known' in M2_reasons.json - fixed first in the next chat, never sent to Dhruv as items.
228. (pass 2) Pattern 225's cut stopped at the f(x) line's text box: its own fraction bar / numerator ('1' over
    '(2x-3)(2x+1)') stayed in the graph crop (2023 ON 41 q2, 2024 ON 41 q9 - approved, re-shown). -> the cut passes the
    line's own strokes and the stacked pieces just above / below it.
229. (pass 2) Pattern 219's 'grid of >= 4 columns = table' also took boxes around numbers ('2 x 5 x [2] x [5]', 2019 ON
    51/52 q1) for a table; a fill-only table lost its row lines and its row-name column fell over it (2022 FM 62 q1).
    -> the grid rule needs cell fills; fill edges become row lines; text left of the first column rule joins the table.
Lesson (M2): the pass-2 diff caught my own collateral (229) BEFORE Dhruv's round - the flow works; my one-off visual check
of a fix must include one 'look-alike that must NOT change' (boxes, grids) next to the target.
230. (pass 3) Pattern 225's 'sentence running past the crop' joined every word on the row: an axis title plus the mark
    '[2]' (2022 MJ 32 q10 lost its x axis) and two tree labels ('0.80' + 'on time') counted as one sentence. -> only the
    line's own words, chained by word gaps < 12 pt; marks '[n]' never count.
231. Figure grouping (maths): a tree printed as two clusters (2023 MJ 32 q11) -> stacked crops with only short labels
    between are one picture; two grids each with their own 'Step' text beside them in one 10 pt cluster (2023 MJ 53 q3 /
    63 q3) -> split at the empty band, never re-merged; a drawn box of words under a circle (2023 MJ 11 q3) -> its words
    are no labels and the box is text + rules; a formula in a ROUNDED box (2022 ON 61 q6) -> text + box, no picture.
(tool) reasons.py pass 2 re-judged 'verified' picture / table reasons against the newest fingerprints: 19 false 'not
fixed' in pass 3 -> verified stays verified.
232. (pass 4) My first versions of the 231 rules were too wide - the pass-4 diff showed 34 + 20 collateral questions:
    the 'rounded box = text' rule dropped real diagrams (a number line, a triangle, cubes with NOT TO SCALE), the tree
    merge joined grid rows / diagram pairs, the word-box rule cut 'x cm' labels of a shape beside another shape, and the
    stacked split broke a circle from its label. -> rounded box: ONE line >= 15 chars between full-width top and bottom
    edges; word box: one drawn rectangle with only text in it; tree merge: a branch of one crop ends at a label and a
    branch of the other leaves just right of it (a NODE); split: side text >= 15 chars and both halves >= 40 pt.
    Re-tested on all 28 affected questions: targets right, every other crop back to its pre-M2 (approved) box.
    Lesson: a grouping rule is tested on its target AND on the 20+ look-alikes the diff names, before any push.
233. (round 34 prep) After the 231 split, the lower 'Step 2' grid's stored crop grew up into the upper grid's x axis
    (fit_crop grows over ink crossing its edge). -> maths: a stored crop never grows into a sibling figure of the same
    page. Blast radius measured on all 423 figures with a sibling: 3 change (the target + 2 circles, all right).

## Round 34 (Dhruv: 6 wrong of 13; my 4 fixes: 2 wrong, 4 changed approved: 2 wrong, 5 calibration: 2 wrong)
234. MS 'boxes around numbers' (2019 ON 51 q1(a)(ii), approved before, changed by M2) got a rule drawn under the x signs
    between the boxes: _has_table added the lengths of SEPARATE rule pieces (four boxes 11-16 pt apart) and called the sum
    a row rule; _clean_table then 'added the missing outer edge' because the boxes' outer verticals reached it.
    -> a row rule is only pieces that TOUCH (<= 1.5 pt); the missing outer top/bottom edge is added only when the grid has a
    real row rule across (>= 60 % of its width). Same blast measured on all 20 maths sessions: 4 questions changed.
235. MS table 2023 FM 62 q1(a) (cells shaded in strips: top / middle / bottom strip + the whole cell on top): every strip
    edge became a row line (double / triple rules), the 5.6 pt stubs of the column rules were left outside the table block
    as loose ticks above the header, and the right outer edge (printed against the column rule) was lost.
    -> fill-only row lines come from the WHOLE cell's edges only (strips inside a larger fill are ignored); a column rule
    printed in pieces is one rule (stubs <= 8 pt that touch it go with the block); the right outer edge is drawn like the
    left one, over the header row too.
236. A column vector's brackets (2021 FM 22 q2 answer cell): the printed pieces (top, extender, bottom) are 13 pt apart
    but our piece glyphs are 8.7 pt tall -> a visible gap each side of the extender. -> ms_layout._close_brackets adds
    extenders between pieces more than 1.2 glyph heights apart (touching brackets stay as they are).
237. Question side (maths): fit_crop's 'ink crosses the edge' test is a pixel test and misses a SLANTED stroke (ink above
    and below the edge sit at other x): 2022 FM 42 q10(c) tree lost its top branch. -> maths: a stroked drawing > 12 pt
    each way that crosses the crop's top / bottom edge counts as cut and is taken in (store.FIT_SLANT).
238. Question side (maths): the two COLUMN HEADINGS above a tree ('Wears a sweatshirt', 'Goes for a walk') were left out
    of the stored figure (2022 FM 42 q10). -> two short non-sentence lines on one baseline, >= 40 pt apart, nothing else
    between them and the crop, within 34 pt above it, are part of the picture (store.FIT_HEAD).
239. MS pictures that are blurred RASTER screenshots: a handwriting-style tree (2023 MJ 32 q11(a)) and a calculator graph
    (2023 MJ 63 q12(c)(iii)) look poor next to our text. -> ms_graphs.SPECS: new 'tree' spec (two stages, probabilities
    on the branches, drawn as lines + text like the question's tree) and options 'xlab' / 'xlow' for graphs. Only the two
    flagged ones are redrawn; ALL other raster screenshots of M2 (about 60 graphs / Venn pictures) are an open decision
    for Dhruv (a batch of its own, every redraw needs the function read by eye).
Lesson (round 34): the 6 wrong items were 3 classes I had passed as 'matches print' - (a) MS pictures that match the print
but look blurred (239), (b) a stray edge inside a few-cell group (234), (c) crop rules blind to slanted strokes (237).
The 'look-alike that must NOT change' list for 234/235: every MS table with only strips or boxes (blast run = 0 more).
Tool note: `ms_rebuild.py` WITHOUT --write still rewrites msimg_*.png (byte noise, ~300 files): `git restore` them before
the commit (never commit msimg PNGs from a local run).
240. Stacked column vectors torn apart when a mark-scheme line wraps ('B1 for translation of (-5 / y) or (x / -3)': the
    second vector's top on line 1, its bottom on line 2; 2025 ON 22 q10, 2026 MJ 22 q4) and, found in the round-34 pass
    check of my own bracket fix (236): an extender run drawn between the bottom piece of one bracket and the top of another
    at the same x (a line down the whole cell, 2023 ON 41 q1 1(d)(ii)). -> ms_layout._close_brackets bridges ONLY a
    top/extender piece to the bottom/extender piece right below it (<= 3 glyph heights); ms_maths._cell merges the bands a
    bracket column spans (BRK_). maths_check ignores the extender glyphs it adds. FIXED 2026-11-24 (2023 MJ 32 q8(c), 2026 MJ 11 q18(b),
    2026 MJ 22 q6): (a) ms_maths._lines_of joins the line of a bracket's top piece with the line of its lower pieces (the
    glyph boxes do not overlap); (b) _brk_join: a wrap piece never ends on an opening bracket or starts with a closing one
    (gap up to 2 x GAP). Blast: 60 questions in 2020-2026, all vectors now one block, all looked at side by side (fine).
Lesson (round 34 pass 2): a new layout rule needs the SCAN for its look-alikes before the push (here: stored rows whose
bracket tops have no matching bottom, rows with >= 5 extenders): that scan found the stray line and 6 more questions in 2 min.

## M3 (2018 MJ/ON, 2020 MJ/ON - 2026-11-23), GitHub pass 1: 182 reasons in 115 questions
241. 2018 ON 31: WHITE '[2]' / '[3]' text on the first line of a two-line answer ('Perimeter = ... cm' / 'Area = ... cm2 [2]')
    prints nothing but was read as a mark: marks 105 of 96. -> layout.visible_lines (maths) drops white mark brackets.
    Scan of all 0607 QPs: only this paper.
242. 2018 MJ 63 / 2018 ON 61: a 'Communication' row printed 6.5 pt under its full-width rule: the cut 4 pt above its text
    crossed the rule's column stubs and the lift climbed the sub-row column rules of the merged cell above - 'Justification',
    9(b) A1, 7(c)(iii) went into the communication row (marks 35/40, 38/40). -> ms.py (maths): a Communication cut never
    lifts above the rule it sits under. Also corrected approved 2019 ON 61 q5(c)(ii) (27 pt of it was in the C row).
243. 2020 ON 41 q2: labels printed without the number ('(a)(ii)') were accepted only after a page with rows; Q1 and Q2 share
    the first table page -> 7 rows lost. -> maths: accepted when a numbered label is above them on the same page.
244. MS label typos '(12b)' (2018 ON 22) and '1(ii)' after 1(b)(i) (2018 ON 42) -> label_text / the current letter (maths).
    Typos '6a)(i)', '3(b(ii)', '6b(ii)', '7c(ii)' were already read right (ms_words only: passed).
245. 2018 MJ 32 q14 / 33 q5: a whole answer line 'B ( ...... , ...... ) [2]' printed level with the next part's label: its
    mark went to the part below (part marks wrong, paper total right - only checks.piece saw it). -> the 'lone mark' cut
    rule (extract.raw_segments) takes answer lines ending in a mark (maths). Blast: 4 approved papers had the same
    defect and are corrected (2019 ON 43 q11, 2021 ON 42 q2, 2022 MJ 31 q3, 2022 MJ 42 q10).
246. fit_crop (maths) 'sentence BESIDE the drawing': a part's question line overlapping the crop top ('(iv) On the Venn
    diagram below, shade the region G'∩B') counted as beside because its own symbols / its '[1]' at the right looked like
    drawing ink: the crop lost its left half (2020 MJ 31 q11 Venn, 2018 MJ 63 q8 axes, 2020 ON 11 q8 chart). -> a line
    led by a part label is never beside; words are blanked before the beside pixel test.
247. A mapping diagram's 5 arrows are 20.7 pt apart; the 10 pt cluster rule joined only two (2018 ON 11 q15 lost rows).
    -> extract.diagrams (maths): a column of the same thin shape (same x, < 30 pt apart) is one cluster.
248. Hatched bars: hatch lines are long diagonals clipped by the bar; their whole boxes reached 80 pt into the next part
    (2020 ON 11 q8: the chart crop took q7's last line and the stem; part (a) got a text-only 'diagram'). -> extract.
    clipped_drawings (boxes cut to their clip path) in extract.diagrams and fit_crop (maths); a chart's small legend
    cluster beside it joins it.
249. Question text under a drawing not cut: 'f ( )x = x3 - ...' (italic pieces broke the f(x) regex, 2020 MJ 43 q4) and a
    full sentence with no part label ('On the grid, translate the triangle by the vector (4, -2).', 2020 ON 12 q15).
    -> fit_crop q_ test: 'f ( )x =' and a sentence of >= 6 lower-case words ending in '.'.
250. New equation-font codes: MMGreekItalic i a (θ α), MMEtc h (⋮), MMNegate 'Y' (the slash over a separate '=': kept as a
    drawn glyph) - drawn as sans letters before (q_font). Arial 'U' (universal set), Helvetica answer dots and the 96 pt
    Arial 'VRIEND' (a symmetry question) match the print: passed.
251. KNOWN OPEN (M3, 5 questions, written after the ~30 min budget): MS cell pictures broken in ms_maths - (a) a Venn picture
    with a light frame split into a frame strip + circles (2018 MJ 33 q8(b)(i), 2020 MJ 31 q11(a)(i)); (b) Venn letters that
    are tiny pasted images lost and the drawing drawn twice (2020 ON 33 q8(b)); (c) a partial-marks sketch lost (2020 ON 43
    q8(a)(iii)); (d) plotted crosses (4 strokes of 1.5 pt each) lost from a redrawn graph (2020 ON 62 q6(a)) - not dropped by
    _chain; look at the store's MS row lines first (store.py drawings for docname 'ms'). Status 'known' in M3_reasons.json.
252. KNOWN OPEN (M3): 2018 ON 61 MS - root-sign bars drawn through the text (7(a), 7(b)(i)) and bold bleeding into the next
    letters ('C op|portunity', 'Co|rrect': ms_overlap); 2018 ON 63 q6(d)(i) - four formula lines re-flowed into one
    paragraph (lines starting 'sin', 'cos' counted as a sentence going on).
Lesson (M3): a figure rule that looks fine on its target can change ~100 approved crops (an 'arrowhead = graph, not table'
rule turned every numbered coordinate grid into a picture): the full-batch figure blast (old vs new crop of every 0607
figure, pipeline/fig_blast.py) caught it before any push - run it for every extract/fit_crop change.

## Round 35 (Dhruv, 2026-11-24): 7 ok, 3 wrong (2 of them my calibration passes)
253. MS brace '}' drawn as one filled outline with ZERO-LENGTH lines and flat curve pieces inside: each one restarted the
    sub-path, so the fill fell apart into wedges (2019 ON 61 5(a)(i)). -> store_units.drawing_d (maths): such pieces keep
    the current sub-path. 27 pages of 0607 have such outlines; approved ones change only path joins (draw the same as print).
254. MS screenshot graph 2019 ON 61 5(a)(ii) redrawn from the question's model y = 12 - 1.8 cos t (ms_graphs.SPECS, grid as
    the screenshot: t every 20, y every 2 to 14).
255. Diagrams side by side / one above the other with no text between them are ONE picture, captions under them inside
    whole (never a '[2]' mark or answer dots); a one-square diagram joins its row (2020 ON 51 q1, q2). Dhruv's rule,
    round 35. Blast: 57 questions merge (all 0607); applied to M3 now, approved papers only on a later rebuild.
256. Dotty paper (>= 40 round dots on a grid) is drawn with the shapes on it - no crop of a part of it (2020 ON 51 q2(a)).
    A first version counted any 12 small dots and dropped real graph pictures (plotted points): the blast caught it.
Calibration lesson: I had passed 2020 ON 51 q2 as 'matches print' - a row of 3 separate crops matched the print but is
not what Dhruv wants (one picture). 2018 MJ 33 q5: the graph is drawn exactly (lines + text); Dhruv: drawn is fine.

## Round 37 work (2026-11-24): the 7 pending M3 papers fixed (Dhruv: 'show me what is wrong, redraw faint ones')
257. MS rows cut too high over a Venn of 1-pt image tiles: the Communication row-line floor now holds for every maths label
    (only when the cut was lifted more than 6 pt) - 2018 MJ 33 q8(b)(i), 2020 MJ 31 q11(a)(i), 2020 ON 33 q8(b), 2020 ON 43 q8
    and 14 other mark schemes (2018 MJ 42, 2019 ON 23, 2021 MJ 32, 2022 MJ 53/61, 2022 ON 63, 2023 MJ 63, 2023 ON 11, 2025 ON
    51/53/61 ...). Closes 251 (a)/(b) and 252's Venn part.
258. Venn letters pasted as narrow images (< 8 pt wide) were dropped: maths keeps images >= 4 pt wide when >= 20 pt tall (store.py).
259. Faint / screenshot MS graphs redrawn (ms_graphs.SPECS, no function label): 2020 ON 43 8(a)(iii) (column 3, vector),
    2020 ON 62 6(a) (12 plotted crosses, drawn over the line), 2018 ON 61 5(b)(i) and 6(c) (blurry screenshots with broken
    grid). A spec now also works for a vector picture ('vector': True) and for the partial-marks column ('col': 3).
260. A cell whose PDF text is unusable (root sign with no drawing of its bar, doubled bold letters) is kept as its printed
    picture by name: ms_maths.PRINTED_CELLS (2018 ON 61 7(a), 7(b)(i)).
261. A list of formulas is not re-flowed into one paragraph: a line ending with ':' or with 'oe' followed by a line with '='
    starts a new line (2018 ON 63 q6(d)(i)).
262. A white background box wider than our column made the text 'too wide' and shrank marks / partial marks to 70-88 %
    (2020 MJ 31 q11(a)(i) '2'): wide white boxes are not ink in a text cell (6 questions had it).
263. A blank line under a re-flowed sentence (the next line kept its printed place: 2018 ON 63 6(c), 6(d)(i), Dhruv round
    37): space a re-flow saves now moves the next lines up, unless the line lines up with another column (a line there at
    the same height) or a sub-row rule lies between; a wrap in the Partial Marks column beside it does not hold it down.
    Sample rebuild (2014 MJ 41, 2022 FM 62, 2024 FM 62, 2026 MJ 12, 2023 ON 11, 2025 ON 53): 13 questions tighter, no overlap.

## Screenshot-redraw batch (2026-11-24, decided 2026-11-22): every blurry MS picture of M2 + M3 drawn again
264. 110 blurry pictures in 84 questions (83 graphs, 12 data plots, 12 Venns, 3 trees; 95 other screenshots - tables, shape
    grids, dot patterns, pie charts - out of scope). 96 redrawn with ms_graphs.SPECS (each read from the question by eye,
    the question's own axes and ticks, no label unless the screenshot prints one). New spec kinds: 'venn' (2 or 3 circles,
    'shade' = a set expression, 'nums' per region, 'names' words go in the box corners, a list = several Venns, 'stack'
    = one above the other, 'cap' caption), 'bars' (bar chart), 'band' (region between two curves shaded), 'tags' (text
    on the drawing: 'a = 2.5'), 'vlines' (x = 95), 'h': 1.0 (the picture keeps its own height: text under it in the
    cell), tree probabilities 'a/b' drawn as fractions. Text under a redrawn graph now grows the row (it ran into the
    next row: 2021 MJ 62 q3(b)). A spec whose line breaks Python makes the whole MS fall back to the old layout (KeyError
    'x' after a comment pasted mid-line): always run ms_rebuild.py without --write and grep 'failed' after editing SPECS.
    KEPT as printed (no axes in the question / the function is the candidate's own / hand-drawn data plot with a fitted
    curve): 2021 MJ 41 q6(c), 2021 MJ 41 q11(b), 2022 ON 62 q6(b), 2023 ON 61 q10, 2020 ON 41 q3(b), 2022 MJ 41 q9(b)(i)
    (already clear), data plots 2021 MJ 62 q8(c)(i), 2022 MJ 62 q8(b), 2022 MJ 63 q10(f), 2022 ON 32 q7(c), 2020 MJ 63
    q6(a)(i); 2020 MJ 31 q11 Venns (Dhruv ok, round 37).
    Approval hashes cover the cut and marks, not the MS drawing: the 83 rebuilt papers stayed approved (all 227 changed
    questions looked at side by side: 96 redraws, 81 MS spacing/row moves from patterns 257/263, 41 round-35 figure
    merges - all match print).

## Round 38 (Dhruv, 2026-11-24): 13 ok, 7 wrong - all fixed
265. Text in a redrawn picture looked like another font: the drawing guessed widths (0.5 em per letter) and the SVG
    stretches each text to its width (textLength) - Venn numbers '1 5', 'a = 2.5' tags, function labels. Now the real
    width (ms_graphs._w; characters outside Latin-1 such as '–' measured 0.55 em: the font table measured '–3' as 1/4 em).
266. The y-axis letter sat on the window's top edge, on a curve that starts at the top (2021 MJ 62 q9 'p', 2023 MJ 41 q3):
    now beside the arrow tip above the window (top padding 12 pt). Curve tags ('a = 2.5') placed in clear space next to
    their own curve.
267. A redrawn graph taller than the printed picture ran over the next sub-row (2021 MJ 63 q7(d)): everything under it in
    the row now moves down by the extra height (CTX pic_grow; the drawing's own pieces carry _g and stay).
268. Tree probabilities as fractions sat on their branch (2021 ON 31 q7): each fraction's corner is placed clear of the
    line at its right edge (above the upper branch, below the lower one), layout like the question's tree.
269. Function label only where Dhruv wants it: 2022 ON 42 q11 none (the printed corner label is not needed there).
270. RULE (Dhruv round 38): every faint or blurry picture is redrawn; what cannot be redrawn reliably is FLAGGED for his
    decision. pipeline/maths_check.py picture_checks -> reasons 'ms_screenshot' (a raster image in a mark-scheme cell,
    >= 50 x 35 pt, no ms_graphs spec), 'ms_faint' (ink mostly light grey, not shading), 'fig_faint' (question picture
    with curves / slanted lines whose ink is light; empty answer grids and tables are never flagged). ms_graphs.KEPT holds
    the pictures he decided to keep as printed. Found at once: 3 faint graphs (2018 ON 41 q3(a), 2018 ON 61 q7(b)(ii),
    2023 MJ 62 q6(b)(iii)) - redrawn. Open: 47 screenshots in M2/M3 (tables, grid shapes, dot patterns, pie charts,
    hand sketches, data plots) and 131 in the other 0607 batches - his decision.

## Picture batch RD2 (2026-11-24): every flagged blurry MS picture of all 0607 batches (M0-M3) drawn again
271. 181 flagged pictures in 149 questions (maths_check picture_checks: 179 ms_screenshot + 2 ms_faint, no fig_faint): 107 graphs,
    19 shapes on grids, 14 Venns, 11 data plots / bar charts, 10 tables, 9 dot patterns, 3 trees, 2 pie charts, 2 mapping
    diagrams, 4 sketches. 180 redrawn with ms_graphs.SPECS, 1 kept (ms_graphs.KEPT: 2025 FM 62 10(a), a student's own
    triangle sketch - Dhruv decides in round 39). New drawers: 'table' (rows, '*' bold answer, '~' grey given value, '_'
    italic, 'span' merged header, 'nohl' no rule under a merged cell, 'noframe'/'hlines'/'vlines' for stem-and-leaf,
    numbers split by 3 spaces drawn as separate texts), 'plane' / 'panels' (squared paper, dotty paper 'dots', triangle
    lattice 'iso' and turned 'isov', axes, polygons with fill/dash, unit cells, circles, angle arcs, crosses, text; panels side
    by side with 'seps' or 'stack' one above the other with OR), 'pie', 'map', 'graphs' (two graphs stacked in one cell),
    'alts' (several screenshots under one label: the k-th picture of the label takes alts[k], per column), 'smooth' (a
    monotone curve through data points: cumulative frequency) and 'dots' (points as dots, not crosses). maths_check reads some
    labels as a number in the cell ('48', '0', '3', '10'): those specs are copied under that key too.
    Fitted curves where the question gives a sketch and no formula (2022 MJ 41 9(b)(i) j(x), 2024 MJ 31 7(d) f(x)): round 39
    calibration items.
272. The redraw replaced the WHOLE picture cluster: a quadratic-formula line printed under a screenshot whose fraction bar and
    root sign joined the cluster vanished (2024 ON 61 2(d)). -> ms_maths: the drawing replaces the pasted image's box only;
    text, lines and glyphs outside it are laid out under the drawing. Look-alike scan: rows changed outside the spec'd labels
    = 3 (all the redraw rows themselves).
273. Graph drawer details found side by side: y numbers wider than 22 pt ('146000', '1.2585') spilled out of the cell (left
    room now from the widest number); curves ran through tick numbers (white ground under each); '–1' printed twice at the
    origin of x0 = y0 = -1 windows (the y one dropped); function labels placed over an axis (axes sampled as points to keep
    clear); dense x ticks over a curve -> 'xlow'. Text in tables / Venns as separate tokens: an SVG text with several spaces
    collapses them and stretches to its width (pattern 265 again).
Repeat check: pattern 264's rule 'grep failed after every SPECS edit' caught one broken spec (a comment pasted into a line).
274. Graph look not matched to the printed screenshot (Dhruv round 39: 'don't change grid from original'). A grid, a square
    versus wide aspect and small tick numbers were chosen by eye. Now measured on the printed screenshot (grid line spacing,
    major lines, aspect) and stored per graph in ms_graphs.RD2_LOOK (ar, grid, gmaj, ts); no grid when the original has none.
    Where the printed grid is too faint to count, the graph is listed in RD2_GRID_UNSURE and shown to Dhruv for a yes/no.
275. Dot paper cut as half a picture (Dhruv round 39, 2025 FM 52 q2): extract.diagrams() only knew square dot paper
    (>= 40 round dots on a grid). Triangle paper (every other row moved half a step, 4.8 pt dots, 12-90 dots) was not a lattice,
    so the shaded shape was cut as a picture while the dots around it stayed dots. A TRIANGLE lattice rule now exists (one dot
    size, same step along every row, rows moved half a step, 3+ rows) - shapes on it stay drawn with the dots. Blast radius
    (fig_blast, 336 papers): only 2022 ON 51, 2024 ON 51 and 2024 ON 61 (house of cards / trapezium dot paper, ~20 figures) would
    change on a later re-extract; they are approved and NOT rebuilt now - look at them side by side before they are.
276. Row growth counted twice under a taller drawing (2022 MJ 33 q3, 'empty space below the cell'): the cell height now
    shrinks to the drawing's real bottom and the later rows are shifted once (ms_maths pic_bots).

## Chemistry 0620 - analysis and pilot C0 set-up (2026-11-25)
277. A third subject would have taken the MATHS path: 12 places decided 'maths' as 'syllabus != 0625' / 'not is_physics' /
    '/0607/' in the path (layout, ms, store_text, store_units, render, checks, ms_layout, review_round, ms_align, ms_sweep,
    extract.paper_meta). -> all ask `subjects.is_maths()` / `maths_path()`; chemistry-only code asks `subjects.is_chem()`.
    Never write 'not physics' for maths again. Proof: golden 0 changed cuts, nothing tracked under 0625 changed, ms_rebuild
    over all 23 maths sessions = 0 changed questions.
278. Chemistry 2002-2009 is stored only as one-digit names (qp_1, ms_5); the pipeline needs qp_01 (old = pv starts with 0).
    -> session_papers prints 0620/2005-MJ/01 (non-physics only); raw_store.fetch fetches the one-digit original for it and
    writes the qp_01 copy with old_papers.main(syl) (now syllabus-aware). Combined files (ms_1-2-3-5-6, 2003-2004) are NOT
    split yet - batch C8.
279. Periodic Table (last page of MCQ / theory papers) and 'Notes for use in qualitative analysis' (practical papers, 1-2
    pages) are no questions. -> extract.data_page_kind (chemistry only: >= 60 element names / the notes headings): skipped like
    a blank page, meta.data_sheet; store writes each DIFFERENT sheet once to store/.../0620-chemistry/data_sheets/ (keyed by its
    text, ~1 MB SVG) and paper.json points to it (Dhruv D3). Coverage counts it.

## Chemistry C0 pass 1 (2026-11-25, GitHub run 45545804757: 56 papers, 2242 reasons, 50 papers exact totals at once)
280. (tool) ms_align read chemistry labels only at y == 14.0; they sit at 13.96-13.98 (as maths, pattern 164): 151 false
    hits. -> chemistry uses the top Q-column word like maths. 23 questions left (Cambridge label slips / practical rows).
281. MS label slip at another LEVEL: '8(c)(iii)' printed for the paper's 8(d) (2024 MJ 33). -> run.py (chemistry): the one
    orphan row goes to the one free part when it follows the rows of the part just before it.
282. Guidance tables (2015, 2026 MJ): a row whose Guidance cell is empty was cut at the Marks|Guidance rule (_tighten took the
    FIRST rule right of the text) and kept 'as printed' with 3 columns: frames of different widths, marks drifting. ->
    chemistry: the OUTER border (ms_layout._tighten, MP.CHEM). Physics 2026 may have the same: PHYSICS_LATER.
283. 2015 covers print only 'Paper 2' (no 'Core'): paper 2 read as MCQ (marks 7/40, 'answer key not found'); 2015 ATP total
    60 (MS 'maximum raw mark 60') taken as the standard 40. -> chemistry < 2016 uses the old numbering; chemistry reads
    'MAXIMUM (RAW) MARK' from the MS in any year when the cover has no total.
284. 2024 MJ 41: Q1's table starts under a notes paragraph on MS page 5 -> no mark scheme for Q1/Q2. -> the maths rule
    'a table can start lower on a page' now also for chemistry (ms._table_area).
285. Displayed formulae in MCQ / theory figures lost their END atom ('H—' / '—H'): the letter overlaps the crop by <= 15 %, so
    it was neither 'half inside' nor 'near' (needs 0 overlap). -> fit_crop(chem=True): the maths 'just touching' clause.
    Blast: 12 of 459 C0 figures grow ~6 pt (one atom), all the target class.
286. Displayed formulae INSIDE mark-scheme cells (2015 / 2024 / 2026: ~41 questions in C0): atom letters are filled glyph
    outlines and bonds thin lines (or straight lines with EMPTY boxes - pattern 96 again), laid out piece by piece: letters
    squeezed, words over the drawing, whole formulae lost. -> store._chem_structures (chemistry MS): a cluster of >= 4
    letter shapes (or >= 2 + bonds, 5+ pieces, <= 17 pt apart) = ONE vector picture (figures/msfml_*.svg, an 'image' the
    layout moves whole). Open: a cell with a structure + a long line beside it falls to the 'cell' layout and is shrunk
    (2026 MJ 41 7(c)(iii) Answer) - counted in pass 2.
    2024 MS draws the atom letters as tiny pasted IMAGES (like maths 258): they count as letter shapes too.
287. 2015 MS page 9 continues the table with NO header row: the page was skipped (2015 MJ 21: 6(b) and all of Q7 had no mark
    scheme; found in pass 2 once paper 2 was read as theory). -> chemistry: a page with labels and no header row starts its
    table under the page header box ('Page 9 | Mark Scheme | Syllabus | Paper'). Blast over all C0 MS: only 2015 21 (+ 284).
288. A band holding pictures was never re-wrapped (`pure = not PP`) and was SHRUNK to fit (25 rows / 23 C0 questions with a
    displayed formula + a long line, e.g. 2026 MJ 41 7(c)(iii)): Dhruv's rule is normal size always. -> chemistry: pictures
    on lines of their own let the text re-wrap; each picture moves down with the lines above it (ms_layout pic_own).
289. Practical MS (2026 MJ 51/52) numbers marking points 1(a)(i)-(iv) under a part the paper does not split: rows matched no
    part. -> chemistry: a row one level below an existing LEAF part belongs to that part (run.py).
Known (C0, all <= 3 questions, written down under the budget rule): MCQ question line / statements inside the options-table
picture (2026 MJ 12 q3, 2015 MJ 11 q1); extra marking points (iii)/(iv) under a split part stay on the parent (2026 MJ 51 q2,
52 q1, 52 q2); Cambridge label slips '2(b)' twice / '1(f)' twice / extra '6(f)' (2024 MJ 33 q2, 52 q1, 32 q6); editable text
93-97 % where labels sit inside pictures (5 questions).

## Chemistry C0 round 41 fixes (2026-11-26; Dhruv: 2 ok, 5 wrong + his notes)
290. (round 41, 2024 MJ 61 Table 2.1) Thermometer scales drawn inside table cells were loose lines in the layout. Dhruv:
    'table and images individual inside respective cell'. -> chemistry questions: a drawing closed in by table rules on all
    four sides (>= 6 strokes, >= 8 x 20 pt) + its scale numbers = ONE picture in its cell (store._chem_cell_pictures); the
    table text stays text.
291. (round 41, 2005 MJ 03 q4 'dots are missing') 2005 answer dots are rows of 3 x 1 pt pictures; only maths turned them
    into dots. -> the maths rule now also for chemistry.
292. (round 41, 2015 MJ 21 7(a) 'empty space') a re-wrapped row = printed height + extra lines, so the print's empty band
    under the content stayed. -> chemistry: ms_portrait._trim_bottom (content + 7 pt).
293. (Dhruv: 'no standard proportion in column') column widths followed each print (Q 40-47, Answer/Guidance 259-325).
    -> chemistry: ONE standard: 3 columns Q 47 | Answer 436 | Marks 40; 4 columns Q 47 | Answer 218 | Marks 40 | Guidance 218
    (equal text columns: Guidance at 37 % made 2026 cells very tall); slivers at the table edge stay slivers (a sliver
    widened to 40 pt became a phantom 5th column and sent every row to the cell fallback - caught by eye at once).
294. (found while checking) old MS: a subscript at a line end ('V2O5', 2005 4(c)(i)) went into the Marks column. -> a
    small token touching the word before it is never a mark (chemistry).
295. (found by a NEW check: Marks column total vs question marks) 2005 MJ 03: every '[1]' dropped as a 'part total' (a rule
    for papers that print codes) -> empty Marks column. -> chemistry: part totals only when codes exist. The mark-sum
    check (/tmp/msum.py idea) belongs in reasons pass 1 for chemistry - add it.
296. old MS notes 'N.B. a total of [3] not [2]' lost 'total' and the numbers; a stray '=' of 'TOTAL = 16' stayed. ->
    chemistry: 'total of' is text; the '=' goes with the printed total.
297. (round 41 decision 2015 MJ 33 7(b)(i): 'yes but properly like that') faint pasted structure pictures are redrawn by
    hand as vector SVG: pipeline/chem_redraw/<paper>_<picture>.svg replaces the picture of that name at build.
298. text just under a picture (0.5 pt overlap) counted as 'beside it' -> the row shrank (cell fallback). -> chemistry: 2 pt.
299. (open item) 2026 MJ 23 q36 MCQ option pictures each held two rows: fit_crop growth (my 285 end-atom rule and the
    half-inside rule) pulled the next option's atoms in. -> chemistry option pictures keep diagram_options' exact cut.
300. (open item) MCQ question line / statements inside the options-table picture (2026 MJ 12 q3, 2015 MJ 11 q1). ->
    chemistry: sentences at the top of a figure box above its first drawn ink are text (store._chem_trim_prose); 12 q3's
    options are now read as text options.
301. (open item) MS label slips with one row per part ('2(b)' twice for 2(b)/2(f); '6(e)(ii)' '6(f)' for 6(d)(ii) 6(e);
    '1(f)' twice): chemistry maps rows to parts in order when the counts match and every good label is in place.
302. (open item) 2026 practical MS: one row per marking point, numbered (i), (ii), (iii) while the part's points run M1 M2
    M3. -> chemistry: group rows by M-number (a new part at M1 or no M; '+ M2' after a charge counts), map groups to parts
    in order when the count and every part's marks match.
303. (round 42, 2026 MJ 12 q3: 'no need for image, simple table and text and atom notation') a table whose header and
    atom notation are drawn letter outlines (no text layer) was cut as cell pictures. -> chemistry: filled letter-sized
    outlines are never drawing pieces (store._chem_cell_pictures, store_options CHEM_LETTERS); prose is trimmed before the
    option grid; drawn text is typed once in pipeline/chem_drawn_text.json (paper, page, box, tokens).
304. (round 42, 2026 MJ 61 q2: 'number beside thermometer should be part of image') thermometer tube walls are 82 pt thin
    lines, so they were taken as table rules and that cell's picture fell apart. -> thin lines up to 90 pt also count as
    drawing pieces (they stay rules too); all thermometer/syringe/cylinder cells of C0 are pictures with their scale numbers.
305. (round 42, 2026 MJ 52 q1: 'check by yourself') the MS rows were mapped right (301/302) but the Q column still showed
    the print's slips ('1(a)(i)'... for an unsplit (a), '1b(i)', '1(e)' for (e)(i)). -> chemistry: a remapped row shows the
    question paper's label (run.py sets the label; ms_layout rewrites the Q cell, centred, shrunk to fit).
306. MS tree not the question's shape (Dhruv round 40: 'whenever a tree comes, the MS matches the question's structure'). Five trees
    were drawn with fixed proportions; two had hand-typed geometry. Now EVERY tree spec carries the question's geometry, measured
    with pipeline/tree_geom.py (branch ends, rises, and how far each second tree sits further out than its first branch end -
    2023 MJ 32 11(a): 38 pt); ms_graphs asserts no tree without it. Decimals placed clear of the branch like fractions.
307. Row did not grow under a moved text (Dhruv round 40, 2024 ON 61 5(c) 'last cell overflowing - why?'): a graph drawn taller
    than the printed one moves the text under it down; the row's bottom for that text had the same value as the graph's own
    bottom, which the round-39 rule never moves twice - so the row ended above the text. Now the row ends under its lowest text
    when that text runs past it. Also fixed 8 approved rows where text was cut by the line under it (2024 FM 62 8(f), 2025 ON 63
    4(d), 2026 MJ 41 17, ...).
308. Sub-row rules dropped in a row with a cell across all columns (2025 ON 62 2(e), 'layout messed up'): the extra column entry
    of the merged cell paired the printed right border with x 44, so every full-width rule was thrown away; where kept it was
    drawn twice beside the note band's own rule. Edges now pair with the real columns only; a sub-row rule next to a rule the row
    draws itself is dropped. Rules came back in 2021 MJ 62 q5 / q9, 2023 FM 52 q4, 2025 ON 63 q4. Small sketches drawn 110 pt
    tall grew the row (2025 ON 62 2(d)): drawn at their printed height. Open: the small table in 2(d) Partial Marks has no right
    border (lost when the row is read; a 10 pt edge rule changed 60+ papers, so not done).
309. Dot paper cut as a partial picture (Dhruv round 40: 'it should be whole as a image, partial image is very bad idea in que and
    ms'; replaces pattern 275's 'keep as dots'). Each connected PATCH of triangle dot paper (dots at most 1.25 diagonal steps apart;
    text between patches splits them) is ONE picture with the shapes on it, empty answer grids too. Unless whole pictures already
    cover >= 80 % of the dots (house-of-cards patterns 2024 ON 51/61 unchanged). Dots printed twice counted once. fig_blast: 2025 FM
    52 q2, 2021 MJ 52 q5, 2022 ON 51 q1/q2/q4/q5/q6, 2022 ON 61 q2/q3/q4 - all looked at, all whole now; rebuilt with run.py.
    Open: 2022 ON 51 5(a)'s empty grid is not shown (was missing before too).
310. Tree placed against the top of its cell / decimals not at the branch middle (Dhruv round 43, 2019 ON 31, 2023 MJ 32/33):
    every geometry tree is centred in its cell (same space above as the cell keeps below, centred left-right), and a decimal
    sits over the MIDDLE of an upper branch / under the middle of a lower one, clear of the line - like 0.8 in the question.
    A picture cell is now always as tall as its drawing (a tree's last label ran out of its cell; 5 tables gained ~1 pt).
311. Native MS table too crowded (Dhruv round 43, 2021 MJ 62 5(a)(i) coordinates): a 'vector' table spec in ms_graphs now
    redraws a plain table too (the table branch of layout_row; before, only picture cells looked at specs); the row is as tall
    as the drawn table. 2025 ON 62 2(d): a table that lost its right border when read is closed for that row only
    (ms_graphs.CLOSE_TABLES) - the general fix changed 60+ papers. 2023 MJ 63 q4: the top '2' moved off the line QP.
312. Fractions on a tree not at the branch middle (Dhruv round 44: 'above the middle of the edge, like I said'): pattern 310 moved
    only decimals. Every probability on a geometry tree - fraction or decimal - is now centred over the middle of an upper branch
    / under the middle of a lower one, clear of the line at both ends. A tree cell keeps 5 pt under the tree (it touched the
    bottom edge, 2023 MJ 33). 2023 MJ 63 q4: the bottom-right '3' centred in its rectangle. Lesson: when Dhruv names a rule for one
    kind of label, apply it to every label of that drawing.

## Chemistry C1 pass 1 (2026-11-27, GitHub run 45959753924: 70 papers, 83 reasons - the C0 classes held)
313. MS page that continues the table with NO header row and has a new question's 'Question | Answer | Marks' header LOWER on
    the page (2025 ON 33 p9 / p12): the table was read from that lower header only - 4(e)(ii)-4(h) and 7(f) had no mark
    scheme. -> chemistry (ms._table_area): labels above the lower header -> the table starts under the page header text.
    Blast over C0 + C1 MS: only these 2 pages.
314. Label '(a)(ii)' printed without its question number on the SAME page as '2(a)(i)' (2025 MJ 33 q2) was dropped (the
    rule needed rows from an earlier page). -> the maths rule (pattern 243) now also for chemistry.
315. (repeat of 285, too narrow) the end atom 'H' of a displayed formula lying 10-17 pt OUTSIDE the crop became question text
    and drifted away from its bond in the layout (2025 ON 23 q37 'H  -C', 2025 FM 12 q10 'O.   H'). -> chemistry fit_crop: a
    lone atom symbol level with the drawing, <= 22 pt from the crop, is taken in when ink (a bond) runs from it towards the
    crop (pixel test: some bonds are not reported by get_drawings). An option letter 'C' beside a chain has a gap and stays
    out (2024 ON 23 q37 caught by the blast). Blast (all C0 + C1 figures, 1216): exactly the 2 targets.
    NOTE: fig_blast.py does not see MCQ figures (extract gives them none) - use a bank/ json harness for MCQ crops.
316. A picture under a line that the re-wrap breaks into two did not move down (2025 ON 63 1(e): 2nd line under the
    tube picture). The beside test lets a line 2 pt above the picture through, cum_above wanted 2.5 pt. -> chemistry 0.5.
317. MS row cut at the last TEXT line: a displayed formula drawn under it (vector strokes) was cut off (2025 ON 43 6(d)(iv),
    2026 FM 42 6(c) - structure missing entirely, 2025 MJ 31 4(c)). -> chemistry: small strokes inside the Answer cell (no
    rules: <= 80 pt, not both sides > 40) count for the row bottom, as maths drawings do. First try (all drawings) moved
    3600 rows - narrowed to strokes: 13 rows, all checked.
318. A 6 pt stub of the Answer column's rule (the rule is drawn in two pieces) was read as a bond and pulled into the
    structure picture: a stray vertical line left of the formula (2025 ON 43 6(e)(i)). -> rule pieces in line with a long rule
    they touch are no bonds (_chem_structures). Blast: 1 picture.
319. A long Answer line kept by the cell / table fallback (or a line the re-wrap could not break) ran over the Marks /
    Guidance column: words over the mark, words lost past the page edge (2025 MJ 53 1(a), 2025 MJ 63 2(a); C0 approved:
    2015 MJ 32 3(b)(i), 2015 MJ 21 q6). Found by a new text-overlap check (/home/claude/tools idea: pairs of words of one row
    overlapping). -> chemistry ms_layout._wrap_overrun: an Answer line = a run of words in reading order (other columns'
    words on the same line skipped); its words past the column go to a new line, the Answer column below moves down.
    Known (C0, 2 questions, 4 attempts - budget rule): 2026 MJ 41 4(c)(i) (bulleted lines in a table fallback row still
    overlap the Guidance column) and 2026 MJ 63 2(a) ('temperature / °C' over two narrowed table columns overlaps itself).
Known (C1, budget rule, no text lost): polymer chains' open left bond shows as a short stub (2024 ON 21 q38, 22 q36, 22 q37);
2025 ON 23 q36 options 'A 1 and 3 ...' inside the structures picture (pattern 300 class).
Hint check (pattern 295, now in pass 1 as ms_marksum): 9 hits in C1, 2 real (313), 7 Cambridge slips / Guidance rows.

## M4 (2014 ON - 2017 ON, 124 papers - 2026-11-27), GitHub pass 1: 623 reasons
320. 2015-2016 maths MS print the labels apart in the Q column ('1' | '(a) (i)' on one row, '(ii)' alone below): the table
    parser lost every lone roman (its rows went into the row above: ~200 rows, 44 hits in 2016 MJ alone), read '(i)' / '(v)'
    as LETTERS ('3(i)', '6(v)'), missed the number when '(a) (i)' sat 0.3 pt above it, read 'Part Marks' (2015-2017 header) as
    no header (numbers of fractions in that column counted as marks: 2017 MJ 61 marks 118/40), and paper 6 part B numbering
    from 1 again went into part A's questions. -> ms.structured_rows_table (maths): ROMAN1 labels join the current letter;
    labels on one row merge; 'Part Marks' = Partial Marks column; part B after its 'B MODELLING' heading continues our
    numbering (never after the 'Communication' criteria lines that name earlier parts). Blast: all 460 approved maths MS
    unchanged (labels + segments); only 2020 ON 11 q20/q21 lose 2 Part-Marks numbers from their stored codes (not used).
321. A maths table that runs on to pages with NO header row (2015 MJ 31 p3-5): 10 questions had no mark scheme. -> _table_area
    (maths): such a page starts under its page-header box when a question number sits in the Q column (chemistry 287 too).
322. Old column-format MS (2014 ON, 2015 MJ): romans are printed RIGHT-aligned - '(iii)' 6 pt left of '(i)' - so (ii)/(iii)
    fell outside the roman column (2014 ON 42, 2015 MJ 42: rows lost); a page whose column rules are hidden by drawn grids
    had no marks column (2014 ON 51-53: marks 10/24). -> _label_columns: the roman column starts at the leftmost (ii)/(iii);
    _maths_rules falls back to the scheme's most common rule set.
323. Question side, paper 6 2015-2017: the 'B MODELLING' heading on a page of its own before part B's '1': part B was not
    found at all (2016 ON 61: 7 of 11 questions; 2015 MJ 62, 2016 ON 63, 2017 ON 62). -> extract.boundaries carries the
    heading to the next page. Blast: only those 4 M4 papers change.
324. fit_crop (maths): (a) a tree's answer slot '.........' under its LAST branch was left out (the other slots were in):
    2015 ON 31-33 q10, 2015 ON 43 q10 (2 trees), 2016 ON 31 q8; (b) number labels of a drawing ('1' over a circle of points,
    '4' beside a box, the top '6' of a tree) were dropped as 'question numbers'. -> a dots-only line next to a crop that holds
    other dot slots, and a 1-2 digit line inside the drawing's span away from the margin (not in a ruled cell), are taken in.
    store.FIT_M4 toggles them. fig_blast (460 papers): 43 crops grow, all looked at - all gain a missing label / heading /
    slot. 6 are APPROVED (2014 MJ 21 q8, 2014 MJ 32 q9, 2018 MJ 31 q8, 2022 ON 51 q2, 2023 ON 62 q2 clock numerals, 2025 MJ
    61 q2): not rebuilt now - they improve at their next rebuild (re-show then).
325. New equation-font codes: MMEtc 'Q' = ∅ (2015 MJ 23), MMaFermat-Regular 'Q' = ℚ (2017 MJ 32) -> MATHS_GLYPHS.
326. KNOWN (1 question each): α of a nameless subset (2014 ON 22 q5) and π (2015 MJ 12 q12) drawn in sans.
327. KNOWN (crop fragments, 1 question each): formula sentence under the triangle (2014 ON 63 q2), captions twice + 'r.'
    (2015 ON 62 q2), a vector bracket piece over a grid (2016 MJ 33 q7), the 2nd camera diagram cut beside its text
    (2015 ON 63 q5). Pre-existing, found by the blast: approved 2021 FM 42 q4(b)(i) 'Table 1' crop starts at its 2nd row.

## Chemistry C1 round 45 (Dhruv, 2026-11-27: 10 items, 3 wrong)
320. (Dhruv, wrong calibration) a part whose mark scheme prints NO mark number (2025 FM 42 5(d)(iii) M1-M3) - I passed it
    'as printed'; Dhruv: take the question paper's [n]. -> chemistry ms_layout: a row with no mark code, whose label (and
    sub-parts) have no mark anywhere, gets the QP part's marks in the Marks column. Blast C0 + C1: 7 rows (6 in 2026 MJ).
    Rule for passing: an EMPTY Marks cell is never 'as printed' - the QP has the marks.
321. (Dhruv) a Guidance paragraph was not level with the Answer line it was printed beside once the Answer re-wrapped
    (2015 MJ 32 3(a): 'A if electron configuration ...' beside M3 sat a line higher). Each column counted only its own
    added lines. -> chemistry ms_portrait: Guidance paragraphs take the Answer column's added lines (the Answer column, the
    first flexible one, leads; a paragraph only ever moves down). 56 approved C0 questions (2015 MJ, 2026 MJ: the Guidance
    papers) changed - sampled 12 + 3 targets, all level; no new overlaps.
319 (repeat, 2 faults in my own fix). (a) The row grew by a full line though the cell had room under its text (2015 MJ 21
    6(a)(iv), Dhruv). -> grow only by what the text needs. (b) Paths written with H/V commands: V (a y value) was not moved,
    so the stop-clock answer boxes of 2025 MJ 63 2(a) became black bars - pushed in pass 2 and NOT seen in my check (I looked
    at the 53 twin only). -> V moves like L, a thin rule moves as one piece; new check: filled black shapes > 4x4 pt in a
    mark scheme (/home/claude/tools idea, 2 hits = bond strokes) - look at EVERY question a layout fix changes, not one twin.

(Numbers 320 and 321 are used twice: maths M4 320-327 above were pushed first, chemistry C1 320/321 here - read each with its subject.)

328. Blurry / faint MS pictures of M4 redrawn in the batch (ms_graphs.SPECS, 27): 14 graphs from the questions' functions and
    axes ('ar' = printed shape; gridded ones listed in RD2_GRID_UNSURE), a cumulative-frequency curve, a bar chart, 4 Venns, 4
    tables (answers bold, given values grey), 3 stars on numbered dot circles (new helper ms_graphs._ring), a crosses grid.
    KEPT for Dhruv: 2015 ON 42 15(a)/(b) (candidate's own graphs, no window in the question), 2015 ON 61 5(a) (3 fitted
    model curves told apart by colour).
329. Papers 5/6 marks from the MS (2015-2017): pass 2 still had 11 wrong totals - marks printed '1FT' / 'FT1' / '1dep' /
    'M1FT' / 'DM1' were not codes; an 'Alternative method' block counted its marks twice (2017 MJ 61 7(b)); the Partial
    Marks column was not found on pages whose header sits under a title or that have no header (fraction numbers counted);
    'Communication in 2 from ...' printed in the Answer column (or across the Q column) was no communication row; the C mark
    printed beside a criteria line was lost (2015 MJ 61). -> ms.py (maths) code regexes, Answer-column 'Alternative method'
    cut-off, PX from the 'Mark' heading's rule and kept across pages, COMMX labels, fold_communication takes the C mark.
    All 142 papers of 2014-2017 exact. Lesson: check papers-5/6 totals LOCALLY before the GitHub pass (cost ~25 min).
330. (my own, caught by the final blast) Pattern 321's 'table on a page without header' also fired on the 2018+ 'Maths-Specific
    Marking Principles' page (numbered notes 1-6 inside a frame): every 2018-2026 maths MS got rows 1..6 and lost its codes. It
    was in the pushed pass-1 code; approved papers were NOT rebuilt with it (stored data intact), M4 rebuilt locally after the
    fix. -> needs >= 4 column rules (a ruled table). Blast after the fix: all 460 approved maths MS have identical labels and
    cuts; only stored codes change ('(C1)' of Partial Marks dropped, '1FT'/'1dep' read) - none feeds an approved paper's marks.
    Lesson: run the full MS blast after EVERY ms.py change before a push, not only after the first one.
331. MS labels printed on ONE text line with the answer ('(a) (i) Correct graph', 2015 ON 42 - q7/q13 rows were '7', '13(iii)'),
    letter + roman pairs on one row in either x/y order ('(c)' and '(i)' 0.3 pt apart), and Cambridge's 'number going back' slip
    ('10(b)', '10(c)(i)', '10(c)(ii)' printed after 11(a) for 11(b), 11(c)(i), 11(c)(ii): 2017 ON 43). -> ms.py (maths): the label
    part of such a line is the words left of the Q column edge; one-row pairs merge left to right; a label one question back
    inside the next question (not after a Communication row) takes the current number. MS_RELABEL may hold syllabus-keyed
    entries ('0607_...', looked up first). A table running on with '(b) (i)' and no number on a header-less page (2016 ON 31)
    starts under the page header (321 extended; still only on a ruled table page). Blast: approved maths MS labels/cuts identical.
332. Question side: romans printed further right under a diagram (x 112-119, 2015 MJ 43 9(a)(i)-(iii)) were no labels ->
    layout.label_tokens accepts romans up to x 122 on maths pages. Boundary blast over all 460 maths QPs: only that paper changes.
333. 2017 MJ Venns (22 q9(a), 32 3(g), 33 10(c), 43 9(g)) are thousands of 1-pt image tiles painted OVER a hidden '.....' text
    layer: redrawing them from a spec replaced only the tiles and showed the hidden dots as a dark band. -> specs removed, kept as
    the printed picture (clear enough) in ms_graphs.KEPT for Dhruv's decision; a spec redraw now drops dots-only text inside its
    drawing area.
334. 2014 ON 51-53 (paper 5): the ruled table is narrower than our unit, so its outer borders counted as inner rules (5, not 3)
    and _maths_ruled gave up (old layout with stray braces). -> outer pair dropped when there are 5. q1, q5, q6 right now; KNOWN:
    q2 (3 columns, 'wrap'), q3 (3(b)(i) misaligned), q4 (cube-drawing table, old layout) - paper 5 of 2014 ON kept PENDING.
    FIXED 2026-11-28 by 347 (all 6 questions now take the maths layout).
335. KNOWN small leftovers (budget rule): 2017 MJ 42 q7/q8 Partial Marks shrunk (scale fallback); 2015 MJ 43 5(b)/11(d) the
    wrapped last Partial-Marks line pushed under a redrawn graph (pic_grow moves other columns' text below the printed picture's
    bottom - needs a 'continuation of a paragraph' test); 2016 MJ 41 13(b)'s answer printed with no label (under 13(a)(iii));
    picture edges (ms_piccut) 2014 ON 42 q4, 2014 ON 62 q3, 2015 ON 42 q15.

## Round 46 (Dhruv, M4 review: 8 wrong) + M4 final check
336. MS rows cut short by image tiles: hair-thin image strips (min side < 5 pt, the 2015 ON 31-33 q10 tree, 8(a) Venn) counted
    as 'ink' for the row edge, so 10(a) ended at its first line and the tree fell into 10(b). -> ms._lift ignores tiles < 5 pt.
    Blast over 460 maths MS: 8 MS change; approved 2018 MJ 33 8(b) and 2020 MJ 31 11(a) move 2 pt onto the row rule (better).
    Rows that are now whole showed tile pictures badly: redrawn from specs (2015 ON 31-33 8(a) Venn and q10 tree).
337. Paper 5/6 task MS: the Q column width came from each question's own labels, so one task's rows had different widths
    (2016 MJ 62 B). -> ms_maths: papers 5/6 take the widest label of the whole paper.
338. Intro pictures of paper 5/6 tasks (the chequered flag of 2017 ON 63 A, stars, clocks, graphs ... ~105 intros) were drawn
    in the print layout only, never figures: the task had 2 figures where 3 are printed and the app content had no picture
    (Dhruv: 'there should be 3 images'). -> extract.maths_paper_parts finds intro diagrams (extract.diagrams), pieces side by
    side joined (the 2024 MJ 52/62 tree), pieces inside a sentence dropped (circled 'Corner (1)', one row of a step table);
    store.paper_record saves them as figures `<paper>_t<S>_diagramN` and lays the intro out around them (its LaTeX check now
    passes where the drawing was read as a 'table'); tasks.py puts them first in the task's figures. KNOWN: 2018 ON 62 A's
    spiral grid (dashed zero-width lines) is still not found - it stays in the print layout only.
339. Duplicate paper 5/6 tasks (2016 ON 53 = 52): built before store.dupes made the questions stubs, so they pointed at figures
    that were then removed (19 broken links; HEAD had a 1-part empty shell instead). -> a task whose questions are all stubs of
    one paper is a stub `same_as` that paper's task; store.dupes rebuilds tasks after it.
340. Store build failed for 5 maths papers (2014 MJ 31/33, 2015 ON 23, 2016 MJ 42, 2017 ON 21: in HEAD, store stopped at the
    question before): MuPDF 'Cannot create unique resource name' redacting text on a page of ~30 000 image tiles. ->
    store._notext falls back to cutting the BT..ET text objects out of the page content. Lesson: 'store build failed' in
    review/queue.json must stop an approval - check it every batch.
341. MS pictures built from 1-3 pt image tiles lost their letters / arrow (2016 MJ 21 7(a) Venn F, M, E, U; 2016 ON 31 10(b)
    number line): redrawn from specs (venn; plane with an open circle + arrow). Marker size: spec 'cross' / 'cross_sw' (2016 MJ
    31 12(d): crosses on the axis or under the curve read as lines, Dhruv 'make marking consistent').

## Chemistry C2a pass 1 (2026-11-28, GitHub run 46141426546: 58 papers, 51 reasons in 45 questions - 8 min build)
342. Cambridge MS label TYPOS '7(c)iii)' (2022 ON 33), '4(f)(iii)i' (2023 MJ 42), '4biv' (2023 ON 42) were no labels: the row
    merged into the row above it, the part had 'no mark scheme'. -> ms.label_text (chemistry only, `_CHEM_LABELS` set by
    structured_rows_table): add the missing '(', bracket an unbracketed letter + roman, drop a doubled last roman letter.
343. A label printed TWICE where the FIRST copy is the slip ('2(e)(iii)' for 2(e)(ii) and again for 2(e)(iii), 2023 ON 63): rule
    301 needed every other row in place. -> run.py (chemistry): a row whose label is printed twice may be remapped by order when
    its marks equal the part's marks.
344. 'Cl2' / 'PCl5' / 'Cl-' in mark-scheme rows shown 'C 2l', 'PC 5l', 'C -l' (42 questions, approved C0/C1 included - missed
    in C0/C1 because sheets are read at a size where 'Cl2' and 'C2l' look alike): Cambridge prints the l of Cl in Bookman italic,
    3 pt wide; ms_portrait._groups gave the subscript to the FIRST word whose span (+4 pt) reached it ('C'), and the re-wrap
    pushed the 'l' behind the C2 group. -> chemistry: the NEAREST word before it. 41 stored questions re-laid out (ms_rebuild
    --write, every change carries the 'l'; 3 + 3 targets looked at); scan tool /home/claude/tools/cl_scan.py = 0 left.
    Lesson: zoom chemical formulae (2x) on every sheet - a letter order slip does not show at sheet size.
345. End atoms 'H' / 'OH' of displayed formulae and key words ('paracetamo|l') cut IN HALF by the figure crop's left/right edge
    (15 C2a figures; the 'text line half inside' check found them): the atom row is one long text line, so the line rules of
    fit_crop never took the single letter in. -> store.fit_crop (chemistry, toggle FIT_EDGE_WORDS): a word crossing the left
    or right edge with >= 1 pt inside and its centre level with the crop is taken in (sideways only - never up/down, 299).
    Blast (all 0620 figures in bank/, MCQ included): 68 crops grow, ~1.3 pt each (4 by 12-16 pt: a cut 'OH'); a word only
    touching the edge ('as', 2024 FM 22 q4) is not taken. Approved C0/C1 figures (53) improve at their next rebuild.
346. Editable text 'BaCl 2(s)', 'KCl (s)', 'Cl -(aq)' (~200 spots in all chemistry): Cambridge prints a 1.5 pt kerning space
    (a 5.5-7.8 pt space glyph) after the Bookman 'l'; the editable joiner made it a word space. -> editable (chemistry, CHEM set
    by build): no space after the Bookman / italic 'l' when the gap is < 2.5 pt (line joiner and tok_html); a THIN SPACE
    (U+2009) glued to the next letter right after the l ('Al\u2009F3', 'KCl\u2009(aq)') is dropped in spans_in. (A first
    try that stripped any leading space ate real ones: 'C2H5Cl+ HCl', 'H-Clbond' - caught by reading every hit.) Approved
    papers improve at their next rebuild.
297 (repeat). 2023 ON 43 6(e)(ii): hand-drawn scan structures (grey paper, a black bar) - redrawn as vector in chem_redraw.
Checked and passed: ms_marksum hits (rows add up; several M-rows per part), checks.text 87-97 % (tokenisation of isotope
numbers / scripts), every MS table and picture cell. 2023 ON paper 51 is NOT in Releases: C2a = 58 papers, 51 not done.
348. BEL control character (\x07) printed before every paragraph in chemistry 2015+ PDFs leaked into stored question
    text / html / answer prefixes (278 files; physics / maths 0). -> editable.build (chemistry): removed from the stored text
    fields only. A first try in layout.norm CHANGED 5 practical-paper graph crops: the BEL glyph's box set the line's left
    edge, so 'Draw a line of best fit ...' no longer counted as a margin sentence and went into the graph picture - reverted
    (lesson: a text-normalising change is a layout change; diff store/ after every local rebuild). Approved 2015-MJ, 2024-FM,
    2024-MJ (70 files) keep the BEL until their next rebuild - rebuild before the MongoDB push.
Tool lessons (C2a): a contact sheet of several SVGs INLINE in one HTML page shares clip-path / glyph ids between them and draws
broken figures - use one <img> per SVG (/home/claude/tools/figsheet.py). Maths freeze hash: /home/claude/tools/ms_hash.py.

## M4 finish (2014 ON paper 5, 2026-11-28)
347. (fixes 334) 2014 ON 51-53 (paper 5): the ruled MS table is narrower than the cut, so ms_maths.columns saw 5 'inner' rules
    (its outer borders too) and every question fell to the old wrap/fallback path: q2 lost its empty Partial Marks column (_tighten
    cut at the last ink), q3 3(b)(i)/(ii) were boxed (our label placed left of the table border), q4's cube table was re-flowed
    and its partial-mark words 'row 1 column 5' read as marks. -> ms_maths.columns drops the outer pair when 5 rules span less than
    the cut (as 334 did in _maths_ruled); ms_maths._drop_outer_borders removes those borders from the cells (their stub under the
    last row's rule showed as a tick). The same paper's 'Communication in two of 3(a), ...' row has no label (printed in the Answer
    column): the column-layout reader (2014-2016 MS) only knew 'Communication:' / 'Communication seen' -> COMMX there too (329's
    class, missed in the column path). It also moved APPROVED 2014 ON 63's 'Communication in 2(c)' out of 7(b) into the paper's
    communication marks (Dhruv: yes; re-approved after a look). Blasts: ms.py rows old vs new on all 461 0607 MS - only 2014 ON
    51/52/53/63 change; ms_maths columns / borders on every stored 0607 unit - only 2014 ON 51. 2014 ON 51/52/53 APPROVED.
    Lesson: a fix in one reader (table path) must be searched for in the other (column path) at once.

## Chemistry C2a fixes after round 47 (2026-11-28)
349. (Dhruv r47, 2023 ON 12 q34 'All options separate images') MCQ options drawn as displayed formulae stayed ONE picture and
    their cut end atoms leaked as text lines ('H H', 'OH', 'H Cl') in the editable layer: diagram_options' final test (every
    piece WHOLE in one option) failed on an end atom sticking out of the box - same root as 345, which fit_crop fixed only
    AFTER the option split. -> store: edge_words() widens the box before diagram_options (chemistry); run.py widens the bank
    MCQ figure box over ATOM-SYMBOL words only (a '?' or question number at the edge stays text: 2024 MJ 12 q05 / 2026 MJ 12 q03).
    15 figures now split (7 in approved C1: 2024 MJ 23 q32, 2024 ON 12 q34, 2024 ON 22 q29, 2025 MJ 22 q33, 2025 ON 11 q27,
    2025 ON 12 q36, 2025 ON 21 q33); stray atom text gone from 54 questions. Every split and every changed figure looked at.
    KNOWN (pre-existing): 2024 MJ 12 q05 and 2026 MJ 12 q03 lose their stem in the editable layer (the bank figure box takes
    the stem line because of its nuclide notation; the print layout is right).
350. SVG transform matrices cut to 3 decimals by render.minify: a path drawn at scale .04398 on coordinates ~16000 became .043
    and moved ~16 pt. Bonds / electron shells / graph curves / chromatogram spots / label ends out of place in 68 APPROVED
    2024-2026 chemistry figures (2024 MJ 11 q24 shells, q38 spots, 2024 MJ 22 q34 bonds, 2024 FM 22 q01 curve, ...) - missed
    in C0/C1 because the sheets looked plausible. Both rsvg and Chromium agree: the SVG itself was wrong.
    -> render.region_svg (chemistry only): matrices keep 6 significant digits. 15 approved papers rebuilt; every visibly
    changed figure compared old | new with rsvg (68, all now right). Physics has 30 and maths 2 figures with the same risk
    (frozen - NOT changed; listed by /home/claude/tools/matrix_scan.py for Dhruv to decide).
Tool lesson: never run pipeline/run.py with a computed list without checking it is non-empty - an empty list rebuilds
EVERYTHING (it reached maths 2014-2015 before it was stopped; all non-chemistry output restored with git, 22 stray chemistry
rebuilds restored too). Guard: `[ $(echo $P | wc -w) -gt 0 ]`.

## Chemistry C2b (2021-FM .. 2022-MJ, 2026-11-28)
351. MS label slips Cambridge printed: '7(c)(Ii)' (capital I, 2021 ON 31); '1(v)(i)'-(iii) for the three marks of 1(a)(vi) (2021 FM
    42); 'pH 4 circled' printed with NO label (= 2(d), 2021 MJ 31) - parsed into the 2(c) row. -> ms.label_text lowercases roman
    numerals in brackets (chemistry); run.py (chemistry): when exactly ONE paper part has no rows it takes (a) the contiguous rows
    whose printed label is no part, if their marks add up to its marks, or (b) the surplus last row of the part before it - a row
    merged with it is split at its single printed rule; ms_layout: such a MARKED row shows the paper's label in its empty Q cell,
    and _tighten keeps the table's outer left border (it cut the whole Q column off). Unmarked heading rows ('Tests on solid O')
    keep no label (first try labelled them '1(j)' - caught by the blast over all chemistry).
352. Atom letters printed as tiny IMAGES taller than the letter (6 x 42-51 pt, the glyph at one end) vanished from MS structure
    pictures: render._isolated_page redacts with PDF_REDACT_IMAGE_REMOVE, which deletes every image reaching outside the cut; and
    an image whose centre lay below the row was not counted, so the end atoms fell outside the picture box. -> chemistry:
    PDF_REDACT_IMAGE_PIXELS (only pixels outside are blanked); store._chem_structures sizes letter images by their INK and takes
    them up to 60 pt tall (51 pt ones were laid out one by one and the narrow 'C' / 'H' dropped).
353. A text line just under a structure picture came out squeezed or half cut ('nvoneerepeatunit(1)', '1 anyonerepeatunitwithexte',
    'propan-2-ol'): the picture box (tall letter images) reached into it. -> a word line the picture only partly covers stays text;
    the picture stops above / starts below it.
354. The H under a carbon cut off at a figure's bottom edge (2022 MJ 21-23 q35; 2021 ON 21-23 q11 lost both bottom H rows): the bond
    STARTS at the edge, so 'ink crossing the edge' never fired, and the drawing's rect did not even cover its lower line. ->
    fit_crop (chemistry, FIT_BOND_ENDS): vertical bond line ITEMS starting within 3 pt of the top / bottom edge are followed to
    their end, plus the atom letter there. Blast: 6 crops, all wanted.
355. SYSTEMIC: chemistry papers before 2023 print no 'Fig.' captions - every theory / practical paper of 2005 MJ, 2015 MJ and
    2021-2022 had ZERO figures (approved C0 2005/2015 and C2a 2022 ON included): diagrams were loose lines + text in the print
    layout (rotated labels drawn as blobs: 2021 ON 32 q6 'Br') and missing from the editable layer. Missed in C0-C2a because the
    print layout looked complete on the sheets. -> extract: a chemistry paper with no caption anywhere uses the maths
    uncaptioned-diagram finder (diagrams()); mark lines '[2]' / '[Total: n]' trimmed off the crop; region_svg respaces words for
    chemistry ('leastreactive' -> 'least reactive'). 2005 MJ, 2015 MJ, 2022 ON rebuilt in C2b's pass 2 and re-checked.
    Check for every batch: count figures per theory paper (0 = this class).

356. Uncaptioned-diagram crops (355) after the first look at all 210 new diagrams (C2b): (a) ruled TABLES became pictures
    ('tests | observations' of 2005 / 2015 practicals, the burette / gas-syringe / thermometer tables) - the rules are drawn cell by
    cell or as one drawing's frame + lines -> extract merges horizontal / vertical segments per line and skips a box with 1-8
    full-height column rules + 2 full-width rules or both side rules (or 4+ rules with 1-12 columns at 70 %); a framed chromatogram
    (no column rule) and graph grids (many) stay pictures. (b) question text inside the crop: 'Name ester X.' under a structure
    (extract trim + store fit_crop FIT_SENT_DOT for '_diagram' crops only - captioned figures lost their top line when it was
    global, 27 of 28 blast hits), '[5]' / '[Total: n]' (store FIT_MARK_LINE, blast 1 = wanted). (c) labels of two drawings side by
    side ('at the start' | 'after 20 minutes') were not pulled in (6 words): the pull-in counts words per group. (d) one row of
    small drawings (atoms A-E) lost the smallest one ('B', 2022 FM 32 q1a): drawings of one row in one part are ONE picture.
    Check for every batch: a contact sheet of every new diagram, compare a doubtful one with the page.
357. SYSTEMIC (found on the round-48 page): chemistry lines that start with a hidden control code (BEL, 2015 MJ and 2021-2025:
    111 papers, approved C0-C2a sessions too) were drawn as letter PICTURES, and the control code's own 4 pt crop - cached once
    per font - held the next letter's ink, so a ghost letter sat on every line start ('Ƭomplete', 'Ʌnswer'). Missed in C0-C2a:
    the review images were read for content, not for the letters' shapes. -> store_text.odd / store.unit (chemistry, store_text.CHEM):
    a control code is an invisible space, never a glyph; the line stays text. 111 papers' store rebuilt; 0 control-code glyphs left.
    Check for every batch: `git grep -lE 'g_[A-Za-z]+_(7|9|[0-1][0-9a-f])_' store/.../0620-chemistry` must list nothing.
## ML - maths known leftovers (2026-11-28, shared account; round 49)
358. Mark-scheme text layer BROKEN into overlapping pieces that repeat letters ('B' under 'B1', 'for 310° b' + 'bearing', '(2' +
    '270', '9' under '91.8'): ms_maths chunks joined the whole line, so a Partial Marks cell was scaled to 60 % (2017 MJ 42 q7/q8,
    2015 ON 41 q3-q5; KNOWN 335). -> ms_layout._dedupe_strict before ms_maths.build: only a piece that starts where another
    starts with the same letters, or whose first letters repeat the end of the piece before it AT the place they are printed
    (character-width check); never stacked digits, indices or fractions (the loose physics _dedupe changed 135 maths questions,
    the strict one 21 - all looked at side by side, all better or the same).
359. A redrawn graph taller than the printed picture pushed the wrapped LAST line of a Partial Marks paragraph under the graph
    (2015 MJ 43 5(b) 'max & min', 11(d) 'x-axis'; KNOWN 335). -> ms_maths pic_grow: a line in another column that continues its
    paragraph (<= 1.6 line heights under a kept line) stays. Blast: 8 more questions, all looked at.
360. A part printed with NO label at the bottom of the row above (2016 MJ 41 13(b) '3 [1]' under 13(a)(iii)): 13(b) had no mark
    scheme (KNOWN 335). -> run.py (maths): one row whose marks = its part's + the next free part's is cut at that mark's line.
    Only 2016 MJ 41 in all maths (bank scan).
361. 2014-2016 column-layout mark schemes: a row ended at its last TEXT line, so a pasted picture under the label (2014 ON 62 q3's
    dotted grids, KNOWN 335 'picture edges') fell out of the row (only a strip was left). -> ms.py column path: images in the
    row's band count for its bottom (like drawings since round 28). Blast over 461 maths MS: 35 rows in 17 papers grow (graphs,
    grids now whole); all rebuilt with run.py and looked at side by side. 2014 ON 62 3(c)(iii)'s partial redraw dropped (the
    printed grid is whole now). Re-approved after the look: 2014 MJ 41.
362. Labels STACKED beside one graph ('(a)' '(f)(i)' '(g)(i)' on three lines, 2014 ON 42 q4; the same parts printed again
    below with their own marks) were cut into three one-line rows and the graph into strips. -> ms.py column path: a stacked
    label whose part is printed again later is the row's 'also' (one row, shared with those parts). Only 2014 ON 42.
363. A question sentence the figure crop's edge cuts through (most of the line outside): its stub stayed in the picture
    ('gle is sqrt(3^2+4^2) = ...' under the 2014 ON 63 q2 triangle, 'r.' beside the 2015 ON 62 q2 star, KNOWN 327). ->
    store.fit_crop FIT_CUTLINE (maths): such a line (< 15 % inside, >= 2 words) below / above / beside the drawing's ink is cut
    off, with its formula pieces (radical signs are drawings); skipped when other text would be left between (2015 MJ 41 q15's
    denominator). fig_blast: 4 crops (also 2015 MJ 22 q11, 2021 MJ 23 q6 stubs), all looked at.
    STILL KNOWN (not fixed, no wrong data): 2016 MJ 33 q7(c) bracket piece over the grid, 2015 ON 63 q5 2nd camera diagram cut at
    the right, 2021 FM 42 4(b)(i) 'Table 1' crop from its 2nd row, 2018 ON 62 A spiral grid not a task figure (338), 2022 ON 51
    5(a) empty working grid printed under the answer line (309), 2014 ON 42 q4 Q column shows only 4(a) (print: (a)(f)(i)(g)(i)).
    Also open: 6 investigation-model MS sketches still KEPT as printed (ms_graphs.KEPT 'Dhruv decides') although Dhruv said in
    round 46 'redraw if possible' for 2016 MJ 62 - 2015 ON 61 5(a)/8(a), 2015 ON 63 7(a)/9(c), 2016 ON 62 10(a), 2016 ON 63
    5(a), 2017 MJ 63 5(a)(i).
    Lesson (my own slip): a layout blast with the old pipeline in /tmp needs raw/ next to it (symlink) - without the PDFs every
    picture cell falls back and ~560 questions looked changed (pattern 211 again).

## Chemistry round 48 (Dhruv, 2026-11-29: 23 items, 4 wrong)
364. 'NOTES FOR USE IN QUALITATIVE ANALYSIS' (practical papers 2005 / 2015) ended up INSIDE the last question: the sheet's
    headings are singular there ('Test for anions'), so data_page_kind missed the page. -> QA_HEADS also singular; the notes are
    the paper's data_sheet (stored once, like the Periodic Table). (Dhruv: 'store it one time and point to it'.)
365. A ruled table running across parts (a), (b), ... was broken at each part boundary in the review picture: stacked_svg put a
    6 pt gap between every unit. -> units printed edge to edge (same page, touching boxes) stack with no gap. Front end: same rule.
366. Chemistry uncaptioned diagram cut short sideways: the product of a reaction after the arrow (2022 FM 42 q5(c)(ii)), the 4th
    structure of a row, the key 'represents pentane' -> extract grows the box sideways (never up / down) over ink level with it
    (gap < 40 pt), +1.5 pt for italic overhang. MS rows of chemistry stopped above the lower H row of a structure built from narrow
    letter IMAGES (< 12 pt wide) and vertical bonds (2021 FM 42 6(b)(i), 5(c)(ii), 5(g)(ii)) -> ms.structured_rows_table counts
    letter images >= 4 pt wide and short vertical bonds inside the Answer cell. Blast: 21 MS rows, all grew downward (wanted).
367. RULE (Dhruv, round 49 on the page / 50 in the repo): a structure picture in a chemistry mark-scheme Answer cell starts at
    the cell's text margin (left-aligned), even where Cambridge printed it centred (2021 FM 42 5(c)(ii), 6(c)(ii)). ->
    ms_layout._chem_left (chemistry only), unless text stands before it on its own lines. ms_rebuild over all 0620: 10
    questions moved, all looked at.

## MR - maths round 49 answers (2026-12-01; round 52)
368. Round 49 (Dhruv): (1) parts printed beside ONE graph show ALL their labels in our Q column, stacked ('4(a)' / '4(f)(i)' /
    '4(g)(i)', 2014 ON 42 q4; '3(a)' / '3(d)', 2015 ON 41 q3) -> ms_maths.build: a printed row shared by several parts gets their
    labels on lines in the Q cell; ms.py table path reads '(a),(d)' beside the number as row (a) shared with (d) (NONUML;
    blast: only 2015 ON 41). (2) Their graphs were distorted / blurred screenshots -> ms_graphs SPECS from the question's
    functions on its axes. (3) 2014 ON 62 q3's dotted grids are pasted images (with the scan's shading) -> all four drawn again
    as vector grids (plane specs). (4) MY SLIP: after an ms_rebuild I ran 'git checkout' on every modified figure file 'as a
    side effect' - that also put back ~100 figure files that run.py had rightly rebuilt on 11-28 (2014 ON 63 q2's triangle kept
    its sentence stub: Dhruv saw it). Rebuilt the 24 papers again. RULE: never revert figure files in bulk; revert only the
    files of questions a NON-writing ms_rebuild touched, by name. (5) review_round: a small round keeps each figure image for
    the 'Editable' tab (Dhruv: 'why can't I see any images below'); a round over 450 files keeps figs.jpg only (page limit).
    Round 52: 4(g)(i)'s g is 1.5^x + 10, not 1.5x + 10 (my misreading of the garbled QP text; the MS's 2 < x < 2.48 confirms
    the power) - spec fixed. LESSON: check a redrawn function against the MS's own answers (intersections, ranges) before
    showing it. Dhruv's other two notes were questions (are the question's axes / figures saved as pictures?) - answered.
369. Review page: a picture taller than ~8000 px (the 'Rebuilt' / 'Original page' views of a whole paper-5/6 task: up to
    11 800 px) was drawn only at its top on Dhruv's device ('it doesn't show the images at the end' - the 2015 ON 62 /
    2014 ON 63 tasks, rounds 49 and 52). -> review_round.py cuts every picture over 4000 px into 3600 px slices, items.json
    lists them, site/review/index.html shows a list of slices (a single name still works). Round 52 republished in slices.
    FOUND in the maths audit (2026-12-01), FIXED the same day in 370: 3 approved questions have no parts - their MS rows hang on the
    question (review reasons 'mark scheme row ... has no matching part'): 2025 ON 33 q6 ('(a)' indented at x 93, outside
    LETTER_X 64-80 - like pattern 332 for romans), 2014 MJ 31 q3 = 2014 MJ 33 q3 ('3 (a) 41, 37, ...' - letters at x 71).
370. Maths question with no parts (369's audit): the part letters were indented - '(a)' at x 93 (2025 ON 33 q6, outside
    LETTER_X 64-80) or the letter on the SAME row as the question number but left of it in sort order (2014 MJ 31/33 q3
    '3 (a) 41, 37, ...'). -> layout.label_tokens, maths only: (1) after the sort, a letter/roman token left of a question
    number on the same row is swapped behind it; (2) a '(a)'-style letter (not i/v/x) at LETTER_X[1] < x0 <= 100, on a row
    with no question number, is a letter token ('wide'). Part-structure blast over ALL 0607 QPs: only these 3 questions
    changed. Re-approved after a look. Round 53.
371. Light-grey dot working grids missing (2022 ON 51 q1-3, 2022 ON 61 SPARE GRID; 363 'small known'): the grid is hundreds
    of tiny filled drawings below the last text line, so trim() cut the strip above them. -> extract.trim, maths pages: >= 20
    small filled drawings (< 6 pt) in the strip that reach > 2 pt below ink_bottom extend ink_bottom. Blast: only these 2
    papers changed. Golden 0. Round 53.
372. The 7 model sketches KEPT as pictures (363 'Also open'; Dhruv 2026-12-01 'All 7') are now SPECS redraws in ms_graphs.py:
    2015 ON 61 q8 5(a) (cubic, trig, logistic + fish data), 2015 ON 63 q7 1(a) and q9 3(c) (bacteria points + curve, log
    points + best-fit line), 2016 ON 63 q5 (two bell curves A/B), 2017 MJ 63 q5 (decay curve), 2016 ON 62 q10 (line and
    curve crossing). Shape-only sketches carry no numbers on the axes (xlab/ylab '' where the print has none). Check every
    redraw against the MS answer (round 52 lesson: g(x) = 1.5^x + 10, not 1.5x + 10). Stale KEPT entry 2015 ON 61 q5 removed.
    Also: store_view.py pages carry <meta charset="utf-8"> (symbols showed as mojibake in local views).
    STILL KNOWN, no question-view impact: standalone figure crops of 2015 ON 63 q5 and 2016 MJ 33 q7(c); 2018 ON 62 spiral
    grid is drawn as layout, not a figure file.
373. Round 53 (Dhruv): (1) '8a ms diagram is messed up' (2015 ON 61 task B 5(a), 372's redraw): three black curves crossing on
    a small graph could not be told apart; the print draws them in colour on a wide graph. -> SPECS key 'colors' (one stroke
    per curve; default black, so no other redraw changes) and ar 2.3 for this graph. RULE: a printed graph in colour keeps its
    colours in the redraw. (2) 'I don't see any images at the end - how do I check the crops': on a phone (390 px) the 5th tab
    'Figures' started at x 381, off the right edge of a sideways-scrolling tab bar. -> site/review/index.html: the tabs wrap
    (flex-wrap), all 5 always visible. Checked with playwright at 390 px. Round 54.

## Chemistry C3a (2019-ON 2020-FM 2020-MJ 2020-ON, 2026-12-01, shared account)
374. Part labels (iii) / (iv) / (vii) / (viii) missing in 2019-2021 chemistry papers: the romans are printed RIGHT-aligned, so the
    wide ones start at x 76-84 ('(iii)' 81.6, '(viii)' 79.6) - between LETTER_X (64-80) and ROMAN_X (84-104); their MS rows hung
    on the parent ('mark scheme row 1(a)(iii) has no matching part', 31 reasons in 9 papers). Also in APPROVED 2021 FM 42 q1
    ((vii), (viii) missing - not caught in C2b). -> layout.label_tokens, chemistry only: a '(ii)'-style roman of 2+ letters at
    x 76-84 is a roman token. Part blast over ALL 0620 QPs: only the 8 C3a papers + 2021 FM 42 changed, only additions; no
    chemistry paper prints a roman left of x 76.
375. MS structure pictures on landscape pages (2019 ON 43 7(b)(ii) but-2-ene) lost most atoms: the letters are 7 x 53 pt image
    strips with the glyph at one end; _ink rendered the PAGE under each strip and also caught the bonds / the line below
    ('but-2-ene'), so the ink box grew past 50 pt and the letter was dropped; and the C-C / C=C / C-C bonds were ONE stroked path
    (63 pt box, not a 'bond'). -> store._chem_structures: when the page ink fails (None or > 50 pt) the letter box comes from the
    IMAGE's own pixels (letters that worked before keep their old box: approved output unchanged); a stroked path of 2+ straight
    lines adds each line as a bond. Also fixed approved 2021 MJ 41 (the C=O 'O' was cut off a picture). Only 1 MS in all
    chemistry has such a path.
376. MS structure with TEXT atom letters ('COOH', 'CH2OH', 'C', 'H' in Arial) and stroked bonds (2020 MJ 42 6(d)(i)) was laid out
    piece by piece: letters re-flowed, bonds misplaced, a long stray line. -> _chem_structures: an atom-symbol word touching a
    bond (<= 3 pt) is a structure letter. Blast (every 0620 MS page): 2020 MJ 42, 2020 MJ 43 1(a)(viii), approved 2024 MJ 43
    7(b)(ii) (C=C with four bonds) - all three real structures, now one picture each.
377. A frame drawn round a structure (the rounded repeat-unit box of 2020 ON 43 6(b)(i), 100 x 50 pt, curves) was cut through by
    the picture and its rest laid out beside it, out of place (a box drawn twice). -> a stroked path with curves that contains
    the structure's centre (<= 160 pt) joins the picture box. Blast: only the target.
378. Cambridge label slip '4(b)(iv' (no closing bracket; also '1(a)(iv', '2(b)(iv', 2020 ON 42) -> ms.label_text (chemistry) adds
    the ')'. MS blast over all 0620 (with run.cleaned(): the plain blast read 2 rows per MS): only 2020 ON 42 changed, +3 rows.
379. MCQ options A-D drawn as displayed formulae stayed ONE picture (2020 FM 22 q39, 2020 MJ 13 q36; Dhruv r47 'options separate'):
    the end atom 'H' lies WHOLLY outside the bank figure box, joined by a bond that is neither a drawing nor text, so edge_words
    (words crossing the edge, 349) did not widen the box and diagram_options failed. -> store.edge_atoms: an atom symbol <= 18 pt
    outside the box, level with an atom just inside it; used ONLY as a retry when the split fails, the wider box kept only if the
    split then works. Blast over all chemistry MCQ figures: the box grows for 13, the split changes for exactly the 2 targets.
380. 'On the diagram:' (question text) inside an uncaptioned diagram crop (2020 MJ 32 q7(d)): FIT_SENT_DOT trimmed only lines
    ending in '.' / '?' -> also ':'. (fig_blast over all 0620 figures before the push.)
KNOWN (C3a, < 5 questions, no wrong text / marks): a practical MS heading row printed at the END of question 1's table ('Tests on
    solid C', 2020 ON 51-53; 'tests on solid U', 2019 ON 51) stays as the last row of q1 instead of the top of q2.
Tool lessons: (a) push the batch record BEFORE dispatching pass 1 (reasons.py read 0607 without it). (b) store.build opens a
    DE-ROTATED copy: 'page.rotation' gates never fire there - test a store fix through store.build, not on the raw PDF. (c) chemistry
    MS blasts must open run.cleaned(pdf).
381. RULE (Dhruv round 55): mark-scheme displayed formulae are REDRAWN, not cut: 'MS structure look faint - draw it ... exactly like
    original but clear', 'our font and size', 'use colour when they use it', 'check angle and alignment and proportion'. 70 of
    the 101 MS pictures in C0-C3a are displayed formulae (50 blurry rasters, 20 vector cuts). -> pipeline/chem_structs.json holds
    one hand-checked GRID SPEC per picture (rows / columns as printed, double bonds, diagonals at the print's angle via 'at',
    free bond ends '~', repeat-unit boxes, colours as printed); pipeline/chem_draw.py draws it in the MS font at 11 pt;
    ms_layout._chem_redraw swaps the picture before layout (enters at size / unshrink factor, fits the Answer cell of 4-column
    MS, moves things beside / under it, grows or closes the row). Every spec compared side by side with the print; ms_rebuild
    over ALL 0620 changed exactly the 44 questions holding a spec'd picture. Automatic reading (OCR / template matching) was tried
    first and rejected: blurry rasters gave false letters ('lH', 'BP' for Br) - specs are data checked by eye, like maths SPECS.


## Chemistry STRUCTURES PLAN finish (CHEM_PLAN 14, 2026-12-01, shared account; round 56)
382. The 9 complex MS structures and the 3 MS dot-and-cross pictures (2025 ON 31 / 32 / 33; Dhruv: 'redraw them') are SPECS
    now (pipeline/chem_structs.json): chem_draw learned free layouts ('auto': false + 'at' per atom, measured from the print's
    glyph / bond coordinates - vector prints read with fitz, rasters with connected components), '*' bond junctions without a
    letter (skeletal chain crossings), 'shapes' (rounded frame, oval bracket, 'n', bold 'OR'), type 'dotcross' (shell circles,
    dots / crosses / pairs by angle, brackets, charges, answer dots), {'drop': true} for junk crops, and 'anchor': 'bottom'
    (a drawing whose bond line carries text printed LEFT of it, 'H or C --C-O-C' 2025 MJ 41 5(d)(i): its bottom row stays level
    with that text - a shorter redraw had left the text below and _chem_left then pulled the drawing over it). 2025 ON 33's
    lone '+' / '-' crops were NOT junk: the charges are printed text; the crops (dotted lines) are dropped, the redraw draws
    the dots. ms_rebuild over all 0620: only spec'd questions changed. Every spec looked at side by side with the print.
383. Question-side structures printed as TEXT letters + drawn bonds were no figure (bonds inside a text line look like fraction
    bars; Cambridge draws bonds as thin filled rectangles, lines, or ONE path holding a chain's lines AND its boxes), so the
    editable copy got 'CH3 H CH3 H ... C C C' and lost the drawing. -> extract.chem_structures (0620 theory / practical, all
    years): bonds (any angle, 4-40 pt; longer straight lines only where they run through 2+ atoms / boxes), repeat-unit boxes
    ('re' / 'qu' or 4 lines that ARE a rectangle - 'O=C-' drawn as 4 lines is not), atom words (non-metal formulae, 'n');
    union of bonds touching atoms / boxes (4 pt); clusters merged along an equation row (only formulae / '+' / arrows between),
    stacked molecules, one-letter names alone above ('P' 'Q' 'R' 'S'), side by side on one row; rejected: a sentence inside,
    a one-line formula inside a sentence, structures in ruled table cells, molecules in a vessel (curves / frames > 60 pt);
    beside an uncaptioned diagram on its row it JOINS that diagram (2020 FM 32 q8: 'F' methane molecules beside lattice 'E').
    Ids '<q><part>_struct<n>' (own numbering: the other diagrams keep their ids). Blast over all 0620 QPs: 47 new pictures in
    45 questions, contact sheet looked at one by one; 5 existing diagrams grew to their row.
    Lessons: fitz.Rect '|=' makes a NEW rect (a merge loop that did 'a |= b; cand.remove(b)' lost both); a one-letter name
    test took the bold 'X' of 'polymer X is shown' (now: alone on its line).
384. extract._chem_nocap cached by id(doc): a freed document's id is reused by the next paper of the SAME process, so a local
    run of many papers took 2023 MJ 31 / 2023 ON 32-33 / 2024 MJ 33 (captioned) for caption-less papers and gave them
    'least reactive -> most reactive' box diagrams. -> keyed by (doc.name, page count). (The Action builds a session per
    process too: the same risk there.)
385. S3: answer dots of 2019-2024 chemistry papers in an unmapped font came out as '\b' + U+FFFD per dot (110 bank + 55 store
    files, approved papers too): store text 't' and editable strings -> dots (one per glyph; widths unchanged), so the
    bank view now also hides them as answer lines.
KNOWN (budget rule, CHEM_PLAN 14): structures INSIDE ruled table cells (2021 ON 31-33 q5, 2021 FM 42 q5 compound tables): the
    page view is right (vector), the editable table cells keep the letters - the editable table has no picture cells.
Tool lessons: local run.py PNG re-encodes MS rasters (pixels identical) and re-writes a few 2025-2026 captioned SVGs
    (run-to-run noise): restore them with git checkout before a push; never 'git clean' store/ (it deletes new figures).
386. Round 56 (Dhruv): structures INSIDE ruled table cells (2021 ON 31-33 q5, 2021 FM 42 q5 'compound / structure' tables) must
    be pictures in their cells. -> extract.chem_structures keeps them (was: skipped), cut to the CELL (rules spanning the
    cell, never a C-H-H bond line; long lines count as bonds only when they run THROUGH 2+ atoms, a table rule only grazes
    them), flag 'cell' (the store never grows the crop into the header row); no merging across a table rule; editable
    table_rows puts <img data-fig="id"> in the cell (site/index.html + site/review fill its src). 11 cell pictures.
387. Round 56: 'C D' above 'E F' (2020 FM 32 q8) were two pictures. -> chemistry: uncaptioned diagrams of one part stacked with
    NOTHING printed between them (gap <= 30 pt, x overlap) are ONE picture. Blast over all 0620: also 2024 MJ 32 q7 lost a
    phantom 'diagram1' (from 384's cache bug in the Action's build).
388. Round 56: 2022 FM 42 1(h) answer dots still U+FFFD: the dots and '[1]' were ONE text item (385 only took items made of
    U+FFFD alone). -> any run of 3+ U+FFFD in a chemistry text item = dots. 0 U+FFFD left in 0620 store / bank.
389. MS picture rule (Dhruv 2026-12-03, 'crop as image only what cannot be text, and draw right'): formulae / equations are
    TEXT (sub / superscripts); structures (displayed formulae, polymers, dot-and-cross) are OUR drawings (specs); apparatus
    sketches and graphs stay as printed crops. Spec kinds added: {'drop': true} (a picture that DUPLICATES text, e.g. 2018 MJ
    42 'CO2' pasted over '3CO2'), {'astext': [[t, 'n'|'sub'|'sup'], ...]} (a formula pasted as a picture -> text items).
    Inventory after C3a: 49 MS pictures without a spec = 18 apparatus (kept), 2 handwritten 2023 ON 43 6(e)(ii) structures
    (now spec'd), 1 duplicate (dropped), 28 C3b structures (to spec in C3b; some 2018 MJ 42 structures are split into
    pieces - rasters + vectors + text letters - and need one spec covering the pieces).
KNOWN: 2005 MJ paper 1 (MCQ, old numbering '01') is treated as caption-less: duplicate 'diagram1' crops beside figA in some
    questions (extract nocap test uses str(pv)[0]); left as approved (no change).


## Chemistry C3b (2018-FM 2018-MJ 2018-ON 2019-FM 2019-MJ, 66 papers, 2026-12-03, shared account)
390. MS structures printed in PIECES (2018 MJ 42 7(c)(ii) / 7(d)(ii): vector cuts + 8 pt letter strips; 2019 MJ 42 4(c)(ii):
    only the H-C-H column is a picture, the rest bond LINES with the letters lost) were laid out piece by piece (letters on top
    of each other, 'V OR' re-flowed). -> spec key 'cover': [dx0, dy0, dx1, dy1] (pt, from the spec'd picture's corner) = the whole
    printed structure: every other picture / text / glyph / line inside it goes, the drawing takes the box. Labels printed WITH
    side-by-side structures ('T' 'V' 'OR') are drawn in the spec (bold shapes), else the re-wrap pulls them together. All 30 C3b MS
    pictures are now specs (28 structures + 2 pieces; 0 apparatus). Also: two STACKED redraws that both shrink left an empty band
    (the row took only the larger shrink while the rules moved by both): stacked redraws now add up (6 approved questions
    corrected: 2019 ON 41 q5, 2020 MJ 43 q8, 2020 ON 42 q4, 2021 FM 42 q5, 2023 MJ 41 q7, 2024 ON 43 q6). 2020 MJ 43 8(a)(ii): a
    stray grey box of the print beside the redraw -> 'cover' on its spec. Blast (ms_rebuild over every 0620 MS with a PDF): only
    these questions changed.
391. Labels LEFT and RIGHT of an apparatus on ONE baseline ('lumps of calcium carbonate' ... 'dilute hydrochloric acid', 2018
    ON 43 q5) read as one sentence (> 26 characters, 4 words) and were cut off the crop (also approved 2022 ON 43 3(c) had lost
    'negative electrode'). -> extract._sentence (chemistry, only for a label sticking out of the drawing's box): the run of
    pieces around it with gaps < 40 pt. And store.fit_crop (chemistry): a short vertical box side (4-60 pt, an EMPTY rect -
    intersects() never fires) crossing the crop's bottom edge pulls the crop down (2019 FM 32 7(d) last row of boxes). fig_blast
    over all 638 0620 QPs (old vs new, old run twice = stable): 16 changes, all labels / borders taken in, looked at on the page;
    approved papers changed: 2005 MJ 05 q2 (table bottom border), 2020 MJ 31 q7, 2020 MJ 63 q1, 2021 FM 32 q5, 2022 MJ 62 q2,
    2022 ON 32 q4, 2022 ON 43 q3 (rebuilt in pass 2, re-shown). (2010 ON 31 q3 gains its missing diagram - not built yet.)
392. 2018 ON 43 4(b): text under a SUMMARY table (an indented inner table) went LEFT out of the cell: the notes used the band's
    left edge AFTER the lead-space shift of the table. -> ms_layout (chemistry): notes use the edge before the shift. MS blast: 1.
393. 2018 ON 42 2(b)(ii) showed a '2' the MS does not print: QP '(i) ... (ii) ... [2]', MS prints the 2 on 2(b)(i) - rule 320
    (QP mark into an empty Marks cell) added it again. -> not when a sibling part with QP marks 0 carries MS marks >= it. MS blast: 1.
394. 2018 MJ 43 6(a)(i)'s answer line '.......... mol [2]' (bottom overlapping the '(ii)' line) went to 6(a)(ii): marks 0 / 3
    instead of 2 / 1. -> extract cut rule for a whole answer line ending '[n]' level with the next label (maths 245) now also
    for chemistry. Part blast over all 638 0620 QPs (marks + segments, old vs new): only this question changed.
395. Numbered statements over an MCQ table ('1' and 'In Group I, ...' are SEPARATE text lines; 2018 FM 12 q20, 2018 FM 22 q23)
    stayed in the picture, cut at the crop edge, the rest of each sentence as text. -> store._chem_trim_prose skips a lone digit
    line and counts the statement after it (2 words inside the box suffice). Blast (every 0620 figure box): 3 changes incl.
    approved 2015 MJ 11 q1 (statements 1-4 now text, as Dhruv's round 41 rule) - never the '1' '2' numbers over structures.
396. KNOWN (C3b, budget rule: single questions): 2019 MJ 52 q3 / 62 q4 merged MS table cells drawn split (words all there);
    polymer MCQ figures 2018 FM 22 q40, 2018 ON 21-23 q40: left continuation bond short; 2018 ON 61 q2 label 'lumps of magnesium
    carbonate' cut (ONE text line object with the left label, not split by 391); 2018 MJ 42 q5 long label cut; 2018 MJ 41 6(g)
    drawing-task row split (grey box missing); 2018 ON 43 q6 struct4 (D+E) and struct5 (E) overlap; 2018 FM 42 5(d) two
    crops of one structure drawn on top of each other (looks right); question-side text-letter
    structures not cut (383 missed): 2018 ON 33 4(a), 2019 MJ 43 6(a)/6(b), 2018 ON 23 q12 - page view right, the editable copy
    keeps the letters.
397. MCQ tick tables EMPTY in every chemistry paper rebuilt since C2b (2026-11-28): ticks / crosses are CONTROL CODES of symbol
    fonts (MonotypeSorts 22 / 26 since 2016; nameless 2015 fonts 0x13 / 0x17), and 357 ('a control code is a space' - meant for
    the BEL of 2021-2022) dropped them. Found because pass 2 rebuilt approved 2005-MJ / 2015-MJ (ticks vanished: picture
    compare of every collateral question). -> store_text.odd: only BEL / backspace are spaces in chemistry. A scan (/tmp tool:
    printed control-code glyphs inside a question piece vs ✓/✗/glyphs stored) found 65 questions: 7 C3b, 58 in approved
    sessions (2005-MJ, 2015-MJ, 2019-ON, 2020-MJ, 2020-ON, 2021-MJ, 2021-ON, 2022-FM, 2022-MJ, 2022-ON, 2023-FM, 2023-MJ, 2023-ON,
    2024-ON, 2025-ON). Dhruv 2026-12-03: fix C3b now (+ 2005-MJ / 2015-MJ, rebuilt in pass 2); the other approved sessions are
    rebuilt in the rebuild owed before the MongoDB push. Lesson: a check round must compare the PRINTED symbols too - add the
    tick scan to every chemistry check (claude_check has no such rule yet).

## Chemistry round 57 (Dhruv, 2026-12-03: 23 items, 4 wrong)
398. 2015 MJ 31 2(a) 'font size different': the arrows restored by 397 were glyph PICTURES, a picture in a text block stops the
    re-wrap, so the whole Answer cell was scaled down. -> store (chemistry): the control-code symbols of old fonts are TEXT
    (nameless TT...o00: 1 = '→', 19 = '✓', 23 = '✗'; MonotypeSorts 22 = '✓', 26 = '✗' - every code looked at on a contact
    sheet of all 0620 PDFs). Takes effect at the next store build (pass of the session); tick_scan stays 0.
399. 2018 MJ 31 6(d) (calibration item, mine): the MS prints the nuclide on three lines ('235' / 'U' / '92'); Dhruv: standard
    notation. -> ms_layout._chem_nuclide: small numbers right above and below a symbol, left-aligned with it, nothing beside
    -> mass number up, proton number down, LEFT of the symbol. MS blast over all 0620: only this question (other stacked
    numbers are formula subscripts, looked at).
400. 2018 MJ 42 7(c)(ii) / 7(d)(ii): no space under the redrawn structures (the row closed to the drawing). -> _chem_redraw keeps
    6 pt under every redraw (adds what the printed space lacks). MS blast: 35 questions with redraws changed (spacing only, all
    looked at on 5 sheets); found and fixed there: approved 2025 ON 33 4(h) spec drew 'O-' and left the print's '-H' (print:
    O-H) - spec corrected with 'cover'.
401. 2019 MJ 43 6(b) compound C (and 6(a), 2018 ON 33 4(a) - the 383 misses of 396) were letters in the editable text: the
    'one-letter name above a drawing' rule took the 'A' / 'P' of the labels 'hydrocarbon A' / 'compound P', grew the box into
    the word and the sentence test then rejected the whole structure. -> a letter with a word right beside it (gap < 12 pt) is
    part of a label, never a name.

## Chemistry known items cleared (2026-12-03, before C4)
402. Two crops of ONE drawing in a question (extract cut it at a box, fit_crop grew both back: 2018 FM 42 5(d), 2018 ON 43 q6
    struct4/5; approved 2022 ON 33 1(a)): store (chemistry) keeps the larger, grown to take the other's ink, and drops the other.
403. Repeat-unit boxes 22 pt tall (2018 MJ 41 6(g)) were no 'box' (limit 20) and their sides counted as table rules, so the row of
    the drawing task fell apart (grey box lost). -> box limit 24 pt; neither such boxes nor invisible white boxes are rules.
405. 2005 MJ paper '01' (old numbering) was taken for a caption-less theory paper: duplicate 'diagram' crops beside figA. -> '01'
    is the MCQ paper.
407. A label sticking out of an apparatus drawing with 4-5 words ('lumps of magnesium carbonate' 2018 ON 61 q2, 'lumps of
    copper(II) carbonate' 2018 ON 63 q1, 'aluminium oxide and cryolite' 2019 ON 43 3(b)) read as a sentence and was cut: for such
    labels a sentence needs 6+ words or a full stop. fig_blast (all 638 QPs): 31 changes, all labels / merged rows / dropped
    duplicates, looked at; C4 WATCH: 2015 FM 32 q5 crop now grows into the 'cambridge.com' watermark (not built yet).
    Tried and reverted: structure cuts in MCQ stems (2018 ON 23 q12) - 400+ MCQ figures changed (option drawings too).
STILL KNOWN after this (single questions / no wrong data): polymer continuation stub short in 4 MCQ figures (the stub is no
    drawing or text the crop can see); 2019 MJ 52 q3 / 62 q4 merged MS cells drawn split; 2018 ON 23 q12 equation as text;
    2024 MJ 12 q5 / 2026 MJ 12 q3 nuclide symbol missing in the editable text only; 2026 MJ 41 4(c)(i) / 63 2(a) overlap;
    2025 ON 23 q36 options inside the picture; practical MS heading row at the end of q1 (2019 ON 51, 2020 ON 51-53, 2019 MJ 51).
408. 'store build failed: FileNotFoundError' in the Action (2015 MJ 31, 2018 MJ 32, 2018 ON 51, 2019 ON 23, 2023 MJ 62, 2023 ON 23 /
    31, 2025 ON 53 - random, never locally): store.build found its paper.json by READING EVERY paper.json of the bank while the
    other pool processes were rewriting theirs. -> paths.paper_json(pid) skips files it cannot read (store.py, store_units.py).
    Same cause as the old 'store build failed' entries of pattern 340.
409. The '°' of '/°C' (and arrows) in 2021-2022 question papers are control codes of SymbolMT; 357 made them spaces ('temperature
    / C'). -> symbol-font control codes are drawn like dingbats; TEXT-font codes (ArialMT 2 / 3 ...) stay spaces: they are
    invisible and, drawn, mark the next letter (tried: 'About' got a dot). tick_scan counts symbol / dingbat codes only.
410. 2026 MJ 12 q37 'formed by ……1…… of an ……2……' lost its ellipses (ArialMT control code 2 is a printed '…', 409 kept it a
    space). Text-font codes differ by WIDTH: the printed '…' is >= 6 pt wide, the invisible ones (the 'About' code 3) are narrow.
    -> chemistry: a WIDE (>= 6 pt) text-font control code (not BEL / TAB / LF / CR) is drawn as a glyph; narrow ones stay spaces.
    Scan of every built chemistry question paper: only 2026-MJ has such codes (14). 'About' stays clean (2022 ON 62 q3(e)).

## Chemistry C4a (2017-FM 2017-MJ 2017-ON 2016-ON, 60 papers, 2026-12-03, shared account)
411. 2017 FM 32 / 42 mark schemes are PORTRAIT pages printed as a RULED table (label | Answer | Marks, thin filled rects); they fit
    our width, so every row fell to the old text-MS path (_old_rows, meant for 2005 / 2013-2016 FM text schemes): the printed
    rules were copied beside ours (double frames, an empty right strip), multi-line answers got '{' '}' braces, the printed label
    column (74 pt) was kept. -> ms_layout._chem_ruled (>= 3 column rules in most rows) sets MP.CHEM_RULED: such tables take the
    wrap path (portrait_unit / column_widths treat them like the landscape era) in our 47 | 436 | 40 columns; _chem_rule_bottom
    ends a row at the table's bottom rule when nothing is printed below it (page-end rows ran 6 pt past it: a second line).
    Blast (ms_layout old vs new on all 1489 chemistry MS questions): only the 14 FM 32/42 questions.
412. 2016 ON 43 6(b)(ii) answer boxes 'C-[box]-C' / 'N-[box]-N': the four bonds of BOTH boxes are ONE stroked path 286 pt wide,
    read by extract.chem_structures as a table rule through the cell -> the struct crops started at the bond line and cut the
    C / N letters in half (the letters also stayed in the editable text). -> a horizontal line through the middle of an atom
    word of the structure is a bond, never a cell rule. Blast (chem_structures old vs new on every page of the 53 papers with
    structure crops): only the target page.
413. '1(d)ii' (2017 ON 52, no brackets round the roman): the row lost its label, 1(d)(ii) had no mark scheme. -> ms.label_text
    (chemistry) '1(d)ii' -> '1(d)(ii)'. Scan of every 0620 MS PDF: the only such label.
414. 2017 MJ 41 1(c): an inner table (nuclide table) in a row whose Answer | Marks rule is printed only under the table (the top
    part spans both columns) - _cell_fallback took the row's columns from rules covering >= 60 % of its height, found only the
    outer ones and laid the row out shifted (text cut at the left, superscripts in the Marks column, 'Marks column adds up to
    247'). -> chemistry: beside an inner table (>= 2 inner rules), a rule covering >= 30 % of the row at a column edge of the
    scheme is the column rule. First try (no inner-table test) split the 'Tests on solid S' heading row of approved 2021 ON 63
    q2 - caught by the blast, narrowed; blast after: only the target.
415. Editable copy kept raw CONTROL CODES (scan of every chemistry bank string): MonotypeSorts ✓ / ✗ = '\x16' / '\x1a' in 99 MCQ
    questions (options read '\x16 \x16 key'), old 2005/2015 fonts '\x13' / '\x17' (21) and '\x01' arrows ('S + O \x01 SO', 14),
    a narrow ArialMT backspace '\x08' in 837 (invisible). The store drew them right (398); editable.build never mapped them.
    -> editable._chem_codes: one map per QP / MS document from the FONT of each code (Sorts 22/26 = ✓/✗, TT..o00 19/23/1 =
    ✓/✗/→, narrow text-font 8 = removed); a code whose fonts disagree stays. Tested on 2016 ON 11, 2016 ON 22, 2015 MJ 31.
    APPROVED sessions get it at their next rebuild (owed before the MongoDB push: PROGRESS).
416. The key beside an MCQ tick table ('key', '✓ = gas is produced', '✗ = true') was read into options A-D ('✓ ✗ ✗ ✓= gas is
    produced'): 38 questions (15 in 2016 ON). -> editable.build (chemistry): a trailing 'key' and a '✓/✗ = ...' tail leave the
    option text (the key stays as text in the content). Approved sessions: at their next rebuild.
417. KNOWN (C4a, budget rule - page view right, only the editable copy): 2017 ON 31 7(b)(ii) structure INSIDE a sentence ('State
    the name of the -COOH functional group': the crop holds the sentence start, a stray 'O' in (i)); 2016 ON 11-13 q9 / 21-23
    q10 (one question, 6 variants) label 'aqueous copper(II) sulfate' inside the crop AND as a text line; 2016 ON 32 q2 bar
    charts as axis numbers in the editable copy (no picture); 2017 ON 43 7(b)(iii) printed '7(b)(ii)' shown as printed (row with
    a drawn box symbol: the relabel only runs in the re-wrap path; mapping right); editable '\x86' (box) 2017 ON 43 q7, '\x91' /
    '\x93' quotes 2024 ON 53 / 63.
Tool lessons: the claude_check / reasons page sheets draw 2017 MJ 31 / 62 crops with a page-box offset (wrong place on the page,
    stored figures right) - judge those on the STORED sheet. A bank-string scan must walk the loaded strings: json.dumps escapes
    control codes, so a regex over the dump finds none (my first scan missed 415).
418. (Round 58, Dhruv) EMPTY BANDS in mark-scheme rows: Answer text printed a line below the label (2016 ON 31 6(a), 43 6(a)(i),
    42 2(f)) and page-end rows running on to the page's bottom rule or keeping a printed stub of the next row (2016 ON 31 6(c),
    42 1(c)(ii), 43 6(b)(ii)); a re-wrapped line left its printed height (2017 FM 32 2(f)(ii)). -> ms_layout._chem_close_gaps
    (chemistry, before the frames): Answer text moves level with the label (underlines go with it; not in rows with a Guidance
    column, a picture, a drawn symbol, or a rule above the text; a superscript does not count as the first line); a row ends
    8.56 pt under its last baseline (an inner table in the Answer column is kept whole; rules / stubs below are dropped).
    Blast: 282 questions in all chemistry changed (with 419) - sampled 13 by eye; first tries caught: a redrawn picture row
    collapsing (rows with 'images' skipped), an inner table cut (body kept), guidance rows misaligned (skipped).
419. (Round 58) A lone '→' in the sans font draws small and sitting on the baseline (2017 ON 41 4(a)(i), ~400 arrows): drawn with
    the symbol font (full size, middle of the line), as the 19 symbol-font arrows were.
    Also round 58: the 2017 ON 41 4(c)(ii) ethanoic acid dot-and-cross is now OUR clean layout (equal shells, C=O shells closer
    so the 4 shared electrons fit, O lone pairs on free sides), not a copy of the faint print. Dhruv: for faint / crowded
    printed diagrams, understand the chemistry and draw our own clear version.
415b. After the owed rebuild 16 '\x01' were left in 7 questions: SymbolMT code 1 = '→' (wide, 2025 MJ 22 q19, 2025 ON 11/22/23)
    or '°' (narrow, 2022 ON 23 q24 '1000°C', 2023 FM/ON 22 q1 'temperature/°C') -> editable._chem_codes maps it by width.

## Chemistry C4b (2016-FM 2016-MJ 2015-FM 2015-ON, 44 papers, 2026-12-04, shared account)
Every 2015 FM / ON PDF in Releases is an FPDF 1.81 re-render (2017, papaCambridge, pages imported as templates; QP pages
842 x 1191 scaled to A4 by clean.to_a4). 2015 ON qp_61 is BROKEN (16 identical blank pages): asked Dhruv.
420. 2015 ON 33 (FPDF): 16 lines read as garbage ('Vêüê •ìê •ê£û' = 'Define the term', 'Ä=Ç' = '[1]': 3(b)(i) lost its mark,
    q3 13/14) and the reaction arrows came out as raw '\x02': an ArialMT subset names its glyphs 'g39', 'g82' ... (Arial glyph
    ids, gid = code - 29; g191 / g192 = fi / fl) and its ToUnicode skips / mis-maps codes; a 1-glyph SymbolMT subset ('g111' =
    arrow) has no ToUnicode. -> clean.fix_gid_tounicode (0620 only): such a font's text map is rebuilt from its own glyph names
    (drawing unchanged). Scan of all 1274 chemistry PDFs: 16 fonts files; text changes only in 2015 ON qp_33 (the garbage) and
    arrows ('' or '\x01' -> '→') in approved 2021 MJ 42, 2022 ON 41-43, 2025 MJ 22, 2025 ON 11/22/23.
    Tool: tick_scan now reads the CLEANED copy (FPDF page coordinates) and counts a stored '→' / '°'.
421. 2015 ON 63 q5: letters (a)-(k) all printed in the question-number column; the 'wide letter' rule there refused letters that
    are also romans, so '(i)' was dropped, (j) / (k) did not follow and (i)-(k) merged into (h) (MS rows 5(i)-(k) unmatched).
    -> layout.label_tokens (chemistry): one-letter i / v / x allowed there; boundaries() takes it only as the NEXT letter.
422. 2016 MJ 31-33: the romans sit at x 106.3 (roman column 84-104): ~100 roman parts never split (4(c)(i)-(iv) one part).
    -> layout.label_tokens (chemistry): romans up to x 110. Part blast (all 638 QPs, old vs new): see C4b log.
423. Graph crops lost the x-axis TITLE under the numbers ('total volume of water / cm3', 2015 FM 62 q4) or a second axis row
    ('0 10 ... 50 volume of D / cm3', 2015 ON 63 q3): store.fit_crop takes label lines of <= 4 words only (non-maths).
    -> chemistry (flag FIT_AXIS): a line ending in a unit ('... / cm3') with <= 7 words, or on a row of >= 3 numbers, is a label.
    fig_blast (all 638 QPs): 16 crops grow, all axis titles; approved 2015 MJ 51 1(c), 52 1(g), 61 4(c), 2018 ON 33 4(b), 2019 MJ
    51 1(b) had LOST their axis titles (rebuilt in pass 2, re-shown); 2010 / 2013 / 2014 not built yet.
424. 2015 FM old-text MS: '[Total:9]' printed as ONE token stayed in the Answer column. -> ms_layout._old_rows (chemistry).
425. KNOWN (budget rule, 1 question, values on their lines): 2015 FM 32 2(b) inner table in an old-text MS row: header words split
    over two rule bands, braces added, '[Total:9]' kept, Na+ '(1)' pushed right.
426. 2016 MJ 52 q3 had NO mark scheme: its MS page has no header row and a bare '3' (question without parts) in the Q column;
    rule 287 only knew '6(b)'-type labels and took the '3' for the page header box. -> ms._table_area (chemistry).
427. 2015 FM 32: '(h) (i)' on one printed row read as letters h then i -> rows 3(i), 3(i)(ii). -> ms.structured_rows_columns
    (chemistry): a one-letter roman right after a letter on the same row is the roman under it.
428. 2016 MJ 33 p9 'BLANK PAGE / TURN OVER TO CONTINUE' was no blank page: 3(e) took it. -> extract.is_blank_page (chemistry);
    the only such page in all 638 QPs.
Tool lessons: fig_blast's old run needs raw/0620 linked INSIDE the worktree's tracked raw/ folder and its keys carry the tree
    path (normalise before diff). reasons.py sheets skips fig_cut items (no figure id in the detail): draw them by id.
429. KNOWN (C4b, cosmetic, words complete): bullet items in 2015 mark schemes (old text 2015 FM, 4-column 2015 ON) re-wrap with
    an orphan word on its own line ('solid' in 2015 FM 32 6(a), 'same' in 2015 ON 63 q6): the printed line break inside a
    bullet is kept and the re-flow wraps again before it.
427 note: pass 2 on GitHub built 3(h)(i)/(ii) right; the local old code also reads them right - the Action's pass-1 '3(i)' came
    from another step; the guard stays (no blast change).
Round 59 (Dhruv, 2026-12-04): 17 ok, 6 wrong -> fixed as classes:
430. 2016 MJ mark schemes (theory 31-33 / 41-43 AND practical 51-53 / 61-63; ONLY this session in all 48 chemistry sessions -
    survey of every MS) print the PART TOTAL alone on the label line (bold, right of the column) and a mark beside each answer
    line; our layout lifted the answers onto the label line but not the marks: every point mark one line too low, the first
    line showed the total (Dhruv: '4(a)(i) the 2 line should align with 1'). Practical papers of other years print '2 / 1 / 1'
    as real separate points (not this). Dhruv chose: drop the total, marks beside their answers, no blank line; where the points
    add up to MORE than the total (OR alternatives / max, 8 rows) the total stays as 'max N' on the freed line.
    -> ms_layout._chem_total (chemistry; detection: bold total on the label line, x > point marks + 15, no answer text there,
    points sum >= total). Blast over the whole stored bank: 151 rows, all 2016 MJ (143 + 8 'max').
431. A redrawn structure SMALLER than the printed picture sat at the top of the printed space (touching the line above, gap
    below; 2015 ON 31 7(c)(iii) starch). -> _chem_redraw: when the text below does not move, the drawing is centred in it.
    MgO 6(h) (2015 ON 32): spec re-measured from the PDF glyph boxes (side pairs 11.5 pt apart, in line).
432. 2016 MJ 31 q4: rows of structures P Q R / S T U were two pictures (diagram + struct) with the name letters S T U printed
    between as text. -> extract (chemistry): stacked uncaptioned pictures of one part with only single capital letters between
    (gap <= 60 pt) are ONE picture; structure crops take part. fig_blast: only this question among built sessions (2011 MJ 21 q4,
    2012 MJ 22/23 q6(e), 2014 ON 21 q1 when built: same, check their top name row).
427 (closed): the Q column of old-layout MS re-parses labels in ms_layout._old_rows ('(i)' after '(h)' = letter i, even on the
    SAME row): now roman when a letter was read in that row (chemistry). 2015 FM 32 3(h)(i)/(ii).
433. checks.py flagged crops of pictures the STORE drops (tick tables kept as text, 2016 MJ 11-23 q17/q18): the round showed a
    'figure' reason with no figure (Dhruv). -> chemistry: crop flags only for pictures in the stored question (or its same_as).

## Chemistry C5 (2012-MJ 2012-ON 2013-MJ 2013-ON 2014-MJ 2014-ON, 90 papers, 2026-12-04, shared account)
Every C5 mark scheme takes the OLD text layout (ms_layout._old_rows): 2012 'pre09' rules, 2013-2014 text MS with '[1]' marks
and '(1)' points. Only 3 MS pictures in the whole batch (all spec'd).
434. Old-layout MS defects, fixed as one class in ms_layout (chemistry; blast = ms_rebuild over every old-layout session
    2005-MJ 2012-2014 2015-FM, each changed question looked at):
    - a part printed with NO '[n]' ('[Total: 6]' only, or '(1)' points without '[n]': 2012 ON 31 q1, 2014 ON 31 7(a)(i)) had an
      empty Marks cell: rule 320 now also in the old layout (_chem_old_qp_marks) - QP marks, never pushing the Marks sum past
      the question total (one printed '[5]' for 1(a)(i)-(v) stays as printed);
    - digits at a line end were taken as marks: '9' of '9th' (superscript after it), '7' of '1, 2, 4. 5, 6, 7', '(1)' glued to
      'rate of reaction' -> in_marks: a number glued (<= 7 pt) to the words before it, or with a small superscript after it, is
      text (not after 'max');
    - 'max 2 [2]' in the marks area showed '2 2': the bare number after 'max' is dropped when '[2]' follows;
    - 'darkness)[1]' one token: split, the '[1]' is the mark (2013 ON 32 2(c));
    - a page-header box edge of the next page sat ABOVE the row's top, struck through the last line (2013 MJ 33 7(d), 2014 MJ
      62 q6): lines wholly above a row are dropped;
    - straight table rules and the mark-divider of a structure were drawn as curly BRACES (2014 MJ 31 4(a)(i) / 7(a)(i), 2013
      MJ 33 2(a)(iii), 2013 ON 32/33, 2014 ON 33 7(a)(i); also approved 2015 FM 32 q2 = known 425): a straight thin rule is
      never a brace (as pre-2009);
    - 419 (sans '→' small and low) for the old layout too (67 questions incl. approved 2005-MJ / 2015-FM);
    - '(i)' alone after '(e)' where the paper has letter (i) and no (e)(i): letter i (2012 ON 62 q5, 2014 ON 62 q5 - practical
      (f)-(h) are table rows);
    - Cambridge label slips mapped by meaning in ms_map.json (now read for chemistry <= 2014): 2012 ON 51 q1 (MS letters one
      behind the paper: every answer was on the wrong part), 2012 MJ 61 q4 ((d) inside (c), MS (e)(ii) = paper (f)),
      2012 MJ 51 q1 ('(f)' after a printed backtick), 2014 MJ 52 q1 (the (e) table row printed without a label).
435. 2014 MJ 31 7(a)(i): the tick table showed '→' for every ✓: a nameless 'TT...o00' subset holds 'checkbld' / 'xmarkbld' at
    codes 1 / 2, and code 1 of such fonts was mapped to an arrow (2005 rule). -> store.glyph_name_mark: the CFF glyph NAME
    decides (check -> ✓, xmark / cross -> ✗, arrow -> →), the code table only when the font has no names (store + editable).
    Scan of the local chemistry PDFs: only this paper. Needs the Action (unit text is made at store build).
436. Graph crops (question side): rotated y-axis titles are in no text line (visible_lines), so fit_crop never took them in
    ('maximum temperature of solution / °C', 2012 ON 53 q1, 2012 ON 62 q4, 2013 ON 61 q2) -> fit_crop (chemistry) groups
    rotated words and takes a title <= 24 pt left of the crop; an x title with a unit <= 34 pt under a grid printed without
    numbers (2014 MJ 52 q1). extract: the C2b 355 'Experiment 1' heading rule cut a graph at its curve label (2014 ON 61 q2:
    half the graph lost) -> only a line at the left margin; a numbered step ('3 Switch on the circuit for ten minutes.') under
    a drawing is question text (2014 MJ 63 q3). 432 extended: the TOP row of name letters over stacked structures (2012 MJ
    22/23 q6(e), 2014 ON 21 q1) is taken in. KNOWN: 2012 ON 31 6(b) second 'insert linkage' arrow + label 10 pt right of the
    crop (1 question).
437. 2014 MJ 12 q36: four structures A-D stayed ONE picture (end H clipped): letters B and D 12 pt apart made 3 columns.
    -> store_options._cells cluster tolerance 16 for chemistry.
438. MCQ tick-table OPTIONS in the store kept raw control codes ('\x13 | \x17' for ✓ | ✗): 415 mapped the editable copy and 397
    the layout units, not store_options.table_options (cells / text students see). 44 questions in 20 papers 2005-2017,
    approved 2005-MJ, 2015-MJ/ON, 2016-FM/MJ, 2017-FM included. -> table_options (chemistry): codes 19 / 23 (TT...o00) and
    22 / 26 (Sorts) -> ✓ / ✗. Rebuilt locally (run.py, the 20 MCQ papers): only the options changed. Scan for the future:
    every store 'options' text free of chr < 32. OWED (not this batch): bank editable text still holds control codes in
    2022 ON 62 q2, 2024 MJ 42 q3, 2026 MJ 12 q37 (check at their next rebuild).
439. 2014 MJ 62 5(c)(i)/(ii): the MS splits a part the paper keeps whole (5(c) [4]): the empty Marks cells take the nearest
    paper part's marks, on its last row (434 extended). KNOWN: 2012 ON 62 q4 graph x title shares its baseline with '[6]'
    (read as an answer line): title outside the crop (1 question).

## Chemistry C5 round 60 (Dhruv, 2026-12-05: 10 ok, 17 wrong; all 5 calibration items wrong - my passes missed 441)
440. Old-layout MS (2012-2014, 2005-MJ, 2015-FM) line breaking: the print's justified lines are a little wider than our
    Answer column, so every line spilled a word onto its own line ('to', 'with', 'or'), marks drifted (placed at the print's
    line, not where the text ended), underlines stayed at the old place and struck through words (2012 MJ 32 4(b)(i)).
    -> ms_layout._old_rows (chemistry): REFLOW - the overflow of a justified line carries into the next printed line of the same
    paragraph; a line of only subscripts / arrows joins the line above; words placed left to right; underlines redrawn under
    their words; a mark sits on the line where its text ends. Also: '+' is text unless it joins codes ('B1 + B1'); a token
    with a table rule to its right is a cell, never a mark; '[11 marks]' dropped, '[max 2]' -> 'max 2', '[2' -> mark 2;
    unsplit parts share the paper's marks equally when it divides (2014 MJ 62 5(c) 2 + 2); a structure picture that opens a
    row starts at the top; inner tables clear the column line by 6 pt, whole-cell crosses and a stray 'X' before '✗' dropped;
    a ruled table wider than the column is SCALED, never wrapped (2015 FM 32 2(b), known 425 fixed). Table path (ms_portrait
    _paragraphs, chemistry): a line ending ';' ends a marking point - never joined with the next (2015 ON 51 1(d)).
    Blast: every old-layout session, word/mark/overflow auto-check over 160 changed questions + sheets.
441. 2012 question papers: the 'Use' of the 'For Examiner's Use' heading stayed at the right of 185 pieces (20 papers): the
    heading search took words only 40 pt below the column rule's top, 'Use' is the 3rd line. -> clean.strip_examiner_column
    (chemistry: 60 pt). Every cleaned chemistry QP: 0 left. (The 5 calibration items all had it: I did not see it.)
442. Uncaptioned drawings were never searched in chemistry paper 2 before 2016 (mcq_papers (1, 2) - but paper 2 was THEORY
    then) and in pre-2023 papers that print SOME 'Fig.'/'Table' caption (2014 MJ 22 4(b) graph, 2014 MJ 23 5(b)/(c)); a
    test-tube rack read as a ruled table (2012 MJ 61 4(a): tubes laid out stroke by stroke, 'distorted'). -> extract: the
    paper's own is_mcq, chemistry < 2023 always, a ruled table needs >= 4 words in it.
    Blast of the new pictures (329 pages, every one looked at) found two more classes, fixed:
    - a MATCHING exercise (word boxes, the example joined by a drawn line) became a picture of only the two rows the line
      touches -> extract (chemistry): the line's cluster takes every single word box of the exercise (rows 24 pt apart).
    - fit_crop (chemistry) climbed a ruled table row by row as 'labels' (2012 ON 21 q3 scale took the results table) and a
      grid drawn as big clipped squares grew into the table above (2012 MJ 21 q5) -> a text line with >= 3 column rules at
      its height, rules outside the crop, is never a label and no drawing growth may swallow it. (A box / a balance has 2.)
    - fit_crop (chemistry): a line of >= 6 real words ending '.'/'?' is a question sentence even indented under '(a)'
      (2013 MJ 21 q7a, practical papers; 2023 ON 43 Fig 3.1 lost 'Show the outer shell electrons only.' - text now).
    GATES (approved papers must not move): the wider search (papers with some captions) and the rack rule apply BEFORE
    2016 only - at < 2023 they turned approved 2016-2020 tables of drawings into pictures (against round 41). The rack
    rule is 'drawn ink' (a curve or >= 6 short strokes), not a word count: a word count split the 2005 MJ 05 tests table
    into slices. The charge minus (443) is before 2016 only: in the 2016+ MS table the converted dash moved a word.
    Tried and dropped (blast showed damage): splitting one-path tables into rules (cut the practical tests tables into
    pieces), clip paths in chemistry fit_crop (cut a balance, labels), a 'table of text' rule (removed graphs, bar charts,
    approved tables). Approved papers changed: 2021 FM 42, 2021 ON 31-33 q5 (table header out of the structure crops),
    2023 ON 43 q3 - re-approved after the visual check. Also re-laid out by committed code (round 59 431, centred small
    redraws): MS pictures in 2017 ON 41, 2021 ON 41, 2023 ON 43, 2026 MJ 41-43.
    OWED (found, not fixed, approved): 2017 ON 61 q2(b) y-axis title loses 'time', 'for', 'from' (words left of x 30 are
    dropped from the text) - a class to fix in layout; 2015 ON 33 6(e) continuation piece laid out as columns.
443. 2013 ON 33: '⇌' pictured as text sat high (placed from the picture box) -> astext snaps to the words' baseline, arrows in
    the symbol font; a small en dash after a formula ('SO3–') read as a hyphen -> store (chemistry): a real minus, raised.
    KNOWN (approved, 1 question): 2015 ON 33 6(e) second piece (next page) laid out as columns.

## Chemistry C6 (2009-MJ .. 2011-ON) pass 1, Claude check (2026-12-06)
444. Old-layout MS: a line starting with lowercase 'total' ('(when total volume is same ...) [2]', 2011 MJ 32 3(a)(i);
    2010 ON 61 q4 'total volume of water boxes ...') was read as the printed Total: the word AND its mark '[2]' vanished.
    -> ms_layout (chemistry): 'total' followed by a word on its line is text. Cambridge label slip 2011 MJ 32 q1 (MS (i)-(v),
    paper (a)-(e)) -> ms_map.json rows by meaning.
445. Old-layout MS 'copper (1) oxide (1) ... (1) max 2 [2]' with 'max' mid-line: the bare 2 stayed ('2 2') and the 'max. B2'
    rule lifted 'max' into the row above (2009 MJ 05 2(g)). -> chemistry: _nomax anywhere on the line, 'max' moves beside its
    '[N]' (Marks 'max 2', the C5 look), never stacked. Also corrects 11 approved C5 questions (2012-2013 practical MS where
    'max' had gone up a row) - re-approved after the round.
446. 2009 MJ 11: question 7 alone printed at x 68 (the rest at x 50): numbering stopped -> 6 of 40 MCQs. -> layout.label_tokens
    (chemistry): a number at x 58-72 counts when it is set in its OWN font (bold) and a capitalised word follows; boundaries()
    takes it only as the next question. A numbered procedure step '3 Investigate ...' (same font as its sentence, 2010 MJ 62)
    is not. Blast: boundaries() of every 0620 QP old vs new: only 2009 MJ 11 changes.
447. 2011 MJ 21 q1: six one-line parts (a)-(f), no '[1]' printed, only '[Total: 6]' -> question had 0 marks. -> extract
    (chemistry): a lone '[Total: N]' over N unmarked leaf parts = 1 mark each (else the total on the question).
448. 2011 ON 22 q5(a): a matching exercise cut after its 2nd row - the 'long line of 8 words' rule read the words in a box
    ('which can take part in a chemical change') as question text. -> extract: words inside a drawn box are never question text.
    Tool: May/June 2009 one-digit downloads qp_1 / qp_3 hold two variants each -> session_papers COMBINED map + raw_store.wanted
    (build 11/12, 31/32, never 01/03); session_papers' dedupe dropped 2009 ON qp_2 (it matched qp_12 / qp_32) -> it only
    matches the renamed qp_02 copy. Physics / maths listings unchanged (diffed over every session).
    MISSING UPLOADS (Dhruv): mark schemes 2010 MJ 23, 53; 2011 ON 11, 12, 13, 21, 22, 23, 31, 32.
449. 2009 ON 05 q2(d): one cell of the tests table (drawn as many thin rectangles, dotted answer lines) became a picture: the
    ruled-table rule needs column rules over 90% of the box height; a table cut by a part boundary has less. -> extract
    (chemistry < 2015): >= 4 words, ink only thin rectangles / straight lines, no curve, two side rules over 60%: a table.
    Blast on the CLEANED PDFs (fig_blast reads raw: watermark-era raw pages give pictures the build never sees): 1 change.
450. Old-layout MS details (Claude check, every sheet read): '3rd box down ticked' lost its 3 (a bold number at a line start
    read as the question label; 2010 ON 21 3(b)(ii), 2011 MJ 22 1(b)(ii), approved 2013 ON 23 4(e)(iii), 2014 MJ 23 2(d))
    -> a number followed by a small st/nd/rd/th is text. '[2] or [0]' shown '2 0' (2010 MJ 32 7(b)(ii)) -> 'or' between two
    marks stays in Marks. '(a' + ')' as two words (font change, 2010 MJ 21 4(a)) -> joined, row 4(a).
451. (Dhruv r61) 2010 MJ 62 q4: the MS printed 4(g)'s two lines under 4(f) with no '(g)' label -> one row 4(f) [1][2]. ->
    ms_layout._chem_split_unlabelled (chemistry, old layout): a row with two marks [a] [b] whose next QP sibling part has no
    MS row, and a/b = the paper's marks of the two parts: split after the first mark's line, the 2nd half labelled the sibling.
    (2010 MJ 63 q4 is stored once as 62 q4.)
452. (Dhruv r61) 2009 ON 05 q2: bold headings 'tests on solution K / L / M' printed under a part's mark were glued to that
    part (2(b), 2(c)(iii), 2(d)(iii)). -> ms_layout._chem_trailing_heads: a bold one-line tail under the last mark leaves
    the row; _merge_headings (chemistry) puts a bold mark-less heading on top of the NEXT row (2(c)(i), 2(d)(i), 2(e)).
    2009 ON 06 q5: the MS prints (c)/(d) for the paper's (f)/(g) (Cambridge slip) -> ms_map.json by meaning.
453. (Dhruv r61) 2010 ON 31 q7: bold MS words ('not', 'or') shown regular. The old MS fonts are nameless one-style subsets
    ('TT286Bo00'); their rendered stroke is only 1.10x the regular (threshold 1.15). -> store_units._metric_bold
    (chemistry): advance widths equal to Arial Bold's (Liberation Sans metrics) = bold, Arial regular's = regular; other
    fonts keep the render decision. Scan: changes only MARK SCHEMES 2010-2014 (80+ PDFs, one bold font each); QPs unchanged.
454. (Dhruv r61) 2011 MJ 21 q1: structures A-E came out as three pieces (A as text atoms + bonds, B C one picture, D E one).
    -> extract._chem_named_set (chemistry): rows of 2+ free single capitals 50+ pt apart over the drawings = a named set:
    the pictures of that part, the names, and the atoms/bonds under each name become ONE picture; never with prose inside.
455. (C7 setup) Chemistry 2008: one download holds both paper-3 variants under a misleading name - 2008 ON qp_03 = 0620/31
    + /32, 2008 MJ ms_31 = 31 + 32 (and qp_3 = 31 + 32); the session listing built '03'. -> old_papers: a 2002-2009 two-digit
    file with several printed codes is split like qp_3 (a part named like the file stays the untouched original);
    run.cleaned (chemistry <= 2009): the cleaned copy keeps only its own paper's pages; session_papers COMBINED 2008-MJ /
    2008-ON 3 -> 31, 32; raw_store.wanted: a 31/32 selector fetches the session's two-digit paper-3 files. Local build:
    2008 MJ 31/32 and ON 31/32 80/80 each. Golden 0.
456. (C7 downloads) PDFs from physicsandmathstutor.com carry a TEXT stamp 'PMT' (Arial Italic 11) in the top-right corner of
    every page; PapaCambridge's 2011 ON copies were all zero bytes and its 2015 ON qp_61 an image-only FPDF rebuild (no
    text) - the Releases copy of 2015 ON qp_61 was that scan (why 2015 ON 61 never built). -> clean.strip_text_stamp
    (chemistry): an exact 'PMT' span above y 20, right of x 540, on 60 % of the pages (all of a 1-2 page file) is removed.
    No PDF already stored had the stamp. papers.gceguide.cc redirects to a gambling site: never use it.

## Chemistry C7 (2005-ON .. 2008-ON, 35 papers, 2026-12-07)
457. Old 2005-2008 layouts, fixed as classes (all gated to chemistry < 2009; C8 2002-2004 gets them too):
    - practical papers 5/6: the tests table prints its letters at x 111-120 and romans at x 130-140 INSIDE the 'tests'
      column -> question 2 (and 2006 MJ / 2008 ON paper 6 q5) had NO parts, every MS row 'no matching part', Marks empty.
      -> layout.label_tokens (_chem_old_tests): letters at x 105-125 (wide: boundaries takes only the next letter, so the
      repeated '(c)' beside '(iii)' of 2006 ON 05 is ignored) and romans at x 125-145.
    - romans right under the question number, no letter ('2 ... (i) ... (vi)', 2006 ON 03 q1/q2, 2007 MJ 03 q3): QP parts
      2(i)-2(vi) (extract.boundaries 'qrom', at least two of them - a lone '(i)' before the letters is no list) and MS rows
      (ms.structured_rows_columns: romans and '(v)' in the letter column under the number).
    - 2005 ON 03 MS: 'Question 1' heading lines and '(a)(i)' printed as ONE word -> no row was found ('no table (scan?)' on
      all 7 questions). -> the heading gives the question number (row starts at its first label), '(a)(i)' = letter + roman,
      the heading line is dropped.
    - '[Sub total = 18]', 'sub total [22]', '[Total for paper: 40]', 'Total for paper = 60' stayed in the Answer cell
      ('[Sub' / 'sub' left after the 'total' rule) -> a line that is only such a total is dropped (pre-2009 chemistry).
    - 'tests on solution K' / 'Tests on solid V' headings (NOT bold before 2009) were glued under the previous part's mark
      -> 452 (_chem_trailing_heads / _merge_headings) takes them by their words too: on top of the next part.
    - ruled tables that FIT the Answer column (2008 ON 31/32 6(a)(i) metals x nitrates with grey cells, 2008 MJ 31 2(a)):
      the round-25 'far-right note' gap closing pulled every cell after a wide gap 70 pt left (R / NR under the wrong metal),
      the reflow (440) and the 'old column-rule stub' rule dropped the rules -> no gap closing across a column rule, no
      reflow inside the table's height, every rule / shaded cell of the table kept.
    - 2005 ON ms_03 draws '⇌' with code 'º' of a one-glyph subset ('ordmasculine'): glyph_remap compared it with '←' only
      -> '⇌' is a candidate (chemistry < 2009).
    - Cambridge MS label slips -> ms_map.json: 2008 MJ 32 q2 (MS (ii)-(iv) under (a) = paper (b)(ii)-(iv), (b)(i) unlabelled),
      2008 MJ 06 q6 (second '(a)' = (b)), 2007 ON 06 q5 (MS (a)(i)/(a)(ii) = paper (a) / (b)(ii)).
    KNOWN (budget rule, 2 questions, no data lost): question-side crops ending 2-4 pt above the drawing's bottom (2006 MJ 02
    q1(f)(ii) matching-exercise box bottoms, 2006 ON 02 q5(e) flask base); 2006 MJ 05 q1 'Experiment 5' block (own [3])
    shown inside the 1(e) row.
    Claude check of every C7 sheet (after pass 2) - same class 457, more members (all < 2009):
    - a stem row ('Table of results' under the question number, '(1)' points, no '[n]') had an empty Marks cell -> it takes
      what the paper gives the question beyond its parts (2006 ON 05 q1: 9, 2006 ON 06 q3: 2);
    - ms.MS_RELABEL's bare keys ('2006ON_06', '2003ON_03') are PHYSICS slips and were applied to chemistry: 2006 ON 06 q4
      lost its (c) / (d) rows -> chemistry reads only syllabus-keyed entries (run.py + ms_layout);
    - 'GRAND TOTAL 80', '[For paper 12+10+...+13' + '= 80]' (two lines) dropped like the sub totals;
    - unruled tables ('liquid | colour | pH', 'time/minutes | volume') lost their columns to the round-25 far-right-note gap
      closing -> no gap closing at a column that two other lines share (left, right or centre aligned);
    - a mapped (ms_map) row that opens with a ruled table shifted its first cell to the margin; a mapped line starting with a
      superscript minus ('e⁻') lost it as a label connector;
    - after a 'tests on solution K' heading leaves a row, the answer lines move back to the margin;
    - '1 (i) ... (vi) [6]' (one printed total for six one-word answers): 1 mark each (extract).
    Known (cosmetic, as printed): MS printed at 10 pt in 2007 MJ paper 6 stays 10 pt; a few first lines indented as printed.
458. Round 62 (Dhruv, C7), chemistry < 2009, fixed:
    - '1 (i) noble gas  argon': the MS repeats the paper's prompt before a one-word answer (romans right under the number)
      -> the leading words that are the paper part's own words go; only the answer stays (ms_layout _chem_drop_prompt).
    - 2006 ON 05 q2: 'indicator paper turned blue / red' belongs to 2(a) (3 marks in the MS) - ms_map entry for 2(b) removed.
    - a flowchart's first question box ('Does it bend or break easily?') printed just above the chart, centred on it,
      away from the text margin, is part of the picture (store.fit_crop; 2007 MJ 01 q27).
    - an unruled table under a bold two/three-column header ('Fraction | Use', 2007 MJ 02 3(c)) is drawn with rules: box,
      column rule, a rule under the header and between rows ('NOT:' / 'ALLOW:' lines stay in their row), 3 pt per rule.
    - 2008 MJ 05 q1: 'Experiment 1(a)' / 'Experiment 2(d)' are the labels 1(a) / 1(d) (words dropped), the Table of
      results is a second cell of 1(d) (ms_map: [prefix, label, [words to drop]]).
    - a ruled table at the top of its cell gets a 5 pt margin; its bottom rule counts for the row height (2008 MJ 32 2(a)).
    - a heading merged on top of the next row kept the previous row's 'continued' flag: no Q-column rule above 2(d)(i)
      (2008 ON 05 q2) -> the merged row keeps the next row's flag.
459. C8 (chemistry 2002-2004) pass 1, fixed as classes (all gated to chemistry < 2005 so approved papers never move;
   approved 2005-2009 sample rebuilt locally: no diff):
    - answer lines of 2002-2003 are rows of tiny 4 x 1 pt dot images: not drawings (rows > 150 pt wide only).
    - the examiner-column rule down the right of each page (one path, sometimes with a stray arrow) made question text a
      'diagram' (2002 ON 02 q1, 2003 ON 03 q1); one path holding an equation arrow and a table 230 pt lower is split at
      vertical gaps > 12 pt.
    - arrows set as glyphs of a symbol font ('\x01' x 6 + '\x02', 2002 ON 02 q1) were deleted by clean.py as a 1D barcode:
      kept; the text either side splits into labels; the arrow is a diagram item.
    - a numbered list '1 ... 5' at x 71 is no question number (2004 ON 02); a stray '.' at the page foot (2004 ON 03).
    - QP labels: '(b) (i)' printed one column left (its (i) is a roman), '(Ii)' typo, romans (ii)/(iii) in the letter column.
    - MS: '1.' question numbers at x 90 (2004 MJ 03); '(' + 'b)' and '[1' + ']' split in two fonts; '(iii)from' glued;
      'Grade thresholds' block after the last question dropped; 'TOTAL for PAPER = [11] + ...', '[Question total: 22]',
      'Total marks for paper 60' dropped; practical '1' per line + '[3]' part total (the [3] is the total);
      '(2)' at the right edge is the part mark, inline '(1)' are words; a row of numbers ('Time/Min 0 0.5 ... 4 4.5 5')
      is no mark; unlabelled 7(b)/7(c) printed under 7(a)(iii) (MS_SPLIT, now also applied in run.py for chemistry);
      '(iv)' after 3(c) = third mark of 3(d)(iii) (MS_RELABEL 0620_2003MJ_03).
    - 2004 MJ: the combined ms.pdf was not split on the Action (fetch regex); 2004 ON 03 MS cover prints 150 (slip, 80).
    - (claude check after pass 2) diagram labels in a Type 3 font with no text map ('waste gases', 'firebrick lining',
      2002 ON 02 q5) read as control characters: clean.py deleted spans wider than 60 pt as barcodes -> no barcode rule inside
      pre-2005 chemistry pages (they have none). The '1 ... [3]' part-total rule needs a real column of >= 3 lone '1's (it
      fired on '= 2' in 2004 MJ 02 q1 and dropped every [1]). '2 (HCl)' in question 2's answer column is no label.
    - (claude check, 2nd round) splitting one path at vertical gaps lost every vertical line (an empty box is dropped from
      a PyMuPDF union) and split answer-box groups: now only a small symbol (< 15 x 40 pt, the equation's arrow) is split
      off; PyMuPDF's box of a path can leave out the top of its line (2004 MJ 02 q4(a) matching line) -> items' box used.
      The examiner's mark boxes down the right margin (2003 ON 02) are furniture. A page printed 15 pt left (2002 ON 02
      p13: '6' at x 35) is shifted back for labels - question 6 was inside 5(f); its slanted 2.2 pt examiner rule is removed.
      '(1)' after any answer token ('pH 9 -> 12 (1)') is a word.
    - FIXED (C8 close): a graph grid alone on the page after the last part (no label, no marks, no answer lines) goes
      to the leaf part that says 'on the grid' (extract, chemistry < 2005; 2003 MJ 06 q5 grid now under 5(a)(i)).
460. Round 63 (Dhruv, C8), chemistry < 2005, fixed:
    - equilibrium arrows drawn as hairlines (width 0.03) showed grey: stored strokes < 0.4 pt drawn at 0.5 pt.
    - a symbol-font arrow '\x01\x02' became '→' + a glyph ('→→'): the whole span is one drawn glyph; a label in a Type 3
      font without a text map ('amount of corrosion') too.
    - empty bands under the last part of a page: footers '0620/2 Nov02', '0620/06 O/N/03' and the stray '.' over the
      2004 ON 03 footer were ink, so pieces ran to the page end -> page_bounds stops above them.
    - pages printed 14 pt left (every odd page of 2002 ON 02): layout shifted back (store) and labels read shifted
      (page_shift: letters at 56 with romans at 78, never a page whose question number is in place).
    - the polymer of 2003 MJ 03 3(d)(i) is MathematicalPi glyphs (bonds '|', brackets): one diagram, cropped as printed.
    - a table frame cut by the part pieces drew a line at every cut (double lines, 2003 MJ 05 q2): only its own edges;
      a row rule just under a part's last line belongs to that part (extract: ink_bottom takes it), so it is in one
      piece only - dropping it at the cut instead lost it when the next piece did not start on it.
    - MS unruled columns matched on printed positions ('1st 2nd' over '16.5 16.3'); '2 max (2)' -> 'max 2'.

## AS & A Level Physics 9702 - pilot A0 (2005-ON 2009-ON 2019-MJ 2026-MJ, 58 papers, 2026-12-09)
GitHub pass 1 (run 48260611344, 7 min): 51/58 exact totals at once on the PHYSICS path; 1017 reasons (90 % checker noise).
All fixes gated `subjects.is_alevel` (or a chemistry rule shared by name, ALEVEL_PLAN A4); freeze proven by old vs new
local builds of 0625 2005-MJ 02 / 2019-MJ 21, 0620 2005-MJ 02 / 2024-MJ 41, 0607 2024-MJ 41 (0 file diffs) + golden 0.
461. 9702 MS cover '(A2 Structured Questions) ... answers ... MARK SCHEME' made `ms.is_column_format` false: the whole
     2009 ON 42 MS read as one table row ('no mark scheme' on 11 questions). The cover page is skipped (9702).
462. 9702 practical / planning papers to 2009 print no [n] (examiner boxes only): marks 0/40. Question marks from the MS
     '[Total: 20]' per question or '20 marks in total' (2005 practical tests; run.alev_pr).
463. Old paper 6 Options (2002-2006, Dhruv D2): answer 2 of 5 options. `extract.alevel_options` reads 'Option A /
     Astrophysics and Cosmology / questions 1, 2 and 3'; each question gets `option` (bank + store), the paper keeps
     `options` (+ marks each) and the rubric + list as data_sheet 'options_list'; the 'Option F / The Physics of Fluids'
     heading above an option's first question is cut out of every piece (it sat inside 3(b)); marks check = 20 per option.
464. Coverage on every 9702 paper: the rubric line on the first question page ('Answer all the questions in the spaces
     provided.', 'You may not need to use all of the materials provided.', 'It is recommended that you spend about 60
     minutes on this question.', x from 102) is page furniture; 'BLANK PAGE / Please turn over for Question 2.' is blank.
465. 2026 paper 4: the Formulae run on to page 3 with no title -> data_sheet 'formulae' (4+ formula names and the page
     before is a data page).
466. (2009 ON 34 q2, 52 q2) see 470.
467. Checker tools for 9702 (no output change): ms_sweep 'code in answer' uses the printed column edges of the 4-column
     2026 MS (Guidance names 'the C1 mark'); ms_marksum counts codes B1 / C1 / A1 / [n] (not '(C1)' alternatives);
     ms_align reads labels at their own y (not 14.0, as chemistry 280). 1017 -> ~40 real items.
468. KNOWN: 2026 planning MS (51-54 q1): cells with stacked equations (P = 1/2pi sqrt(M/L) x 10^y-intercept) drawn as SHRUNK
     pictures, inline circuit symbols (voltmeter, a.c. supply) offset above their words, one row rule through 'Allow
     precaution ...' (52). Fix in A1 with D4 (LaTeX where needed) or full-size pictures.
469. KNOWN: a figure crop takes the top of a stacked fraction in the next sentence ('values of 1/d2', 2026 MJ 51-53 q2;
     2009 ON 11/12 q3) and a bulleted list above an MCQ drawing (2026 MJ 14 q10, half the bullet lines in figA). The text is
     also in the editable text. find_figures / diagrams label rules - not cracked in 30 min.
470. KNOWN: 2009-2010 'For Examiner's Use' column (rule at x 527, mark boxes 535-564) inside figure crops (2009 ON 34 q2,
     52 q2). Fix with the 2009-2011 batch (like chemistry C8 459 examiner rule, but x 527 and every year to ~2011).
471. KNOWN: side-by-side figures (2009 ON 41 q12 Fig. 12.2 | 12.3): each crop reaches into the other's labels.
472. 9702 portrait MS (2009-2016): a code glued to its dotted leader ('...........M1', one token) stayed in the Answer
     column. ms_layout splits leader + code (9702): the code goes to Marks. KNOWN left: 2009 ON 41 q3 prints codes at two
     x positions ('(M1)' at 418 and 'A1' at 504): the 504 ones are taken as part totals and DROPPED (3(b)) - fix with the
     2009-2016 batch (codes column per row, not per question).
473. Cambridge label slips in 9702 MS: MS_RELABEL entries '9702_<ses>_<pv>' (2009 ON 21 5(b)(iii) -> (ii), 2009 ON 31 2(a)(i)
     -> 2(a), 2009 ON 33 '(i) and (ii)' head -> 2(h), 2026 MJ 34 1(a)(i)/(ii) -> 1(a), 2005 ON 04 1(b)(i) -> 1(b)). The
     limitations / improvements table of 2009 practicals marks (i) and (ii) together: grouping kept.
474. KNOWN, asked in round 64: 2026 MJ 44 q1 1(c) - a tick table inside the Guidance cell breaks the row's columns (ticks
     in wrong places). Paper 2026 MJ 44 NOT to approve until fixed.
475. (Dhruv r64) Dotted leaders ('......', '……(') removed from 9702 MS text (ms_layout, with the glued-code split 472).
476. (Dhruv r64) Examiner column (9702 pages that print 'For Examiner's Use': rule at x 527-529, boxes, total circle) cut
     off every piece and figure (extract: meta.examiner_column, segments / figures clipped). A graph grid's right border is
     no examiner rule (pages without 'Examiner' are skipped). Closes 470.
477. (Dhruv r64) Graph grids to plot on (no caption, >= 20 x 20 rules at ~5.7 pt) are figures kind 'graph_grid' of their
     part (2019 MJ 51 2(c)(iii), 2005 ON 03 1(e), practical 1(d)(iii)): crop = grid + frame + scale numbers. Dotted grids
     ('[.05 .5]' dashes + round caps, 2005) were near invisible: 9702 pieces keep stroke-linecap round.
478. (Dhruv r64) Part marks of 9702 practicals without printed [n]: the [n] of each part's MS rows (2005: 'Part (c)'
     headings); a part marked together with its (i)/(ii) split evenly; the limitations / improvements pair (no [n] rows in
     the MS table) = 4 + 4; check parts = question total, else a flag. KNOWN: 2009 ON 31 q1 19/20 (the MS reader loses one
     '[1]' of 1(d)(ii)); 2005 planning q2 is marked as a whole (criteria A1..D), no part marks.
479. (Dhruv r64) 2026 four-column MS: Answer 60 % | Guidance 40 % (rows drawn as cells - fractions, inner tables - shrink
     less, 1(f) of 37 / D10 of 51); a cell row is split only at the table's own column rules (segmented rules count), a
     TABLE in the Guidance cell is copied as it is (one uniform scale; under the Answer lines when the Guidance column is too
     narrow) - 2026 MJ 44 1(c) tick table. Closes 474; 468 improved (still smaller type in D10, '×10^y-intercept' superscript
     apart in the Guidance - known).
476b. (r64 fix, 2026-12-09) The cleaned PDF has lost the 'For Examiner's Use' words and rule: the column is found by its
     mark boxes / circle (drawings with x0 528-560, papers to 2012) and cut at x 527; coverage skips it
     (meta.examiner_column). Graph-grid crops also take any word they would cut (axis titles, rotated labels).
480. (closed by 481) 2005 ON 03 (old practical test): its MS ('Part (b) (ii) ... [2]' text, no table) gives no rows
     for the parts ('no mark scheme for 1(b)(ii) ...'); part marks come from it (478) but the MS text is not shown. Fix with
     the old-papers batch (2002-2006 papers 3 / 5). Also not approved: 2009 ON 31 (q1 part marks 19 of 20, 478).
481. (Task 1, 2026-12-09) Closes 478 / 480. (a) 9702 MS reader: a '[1]' printed at the END of a long answer line (one span,
     2009 ON 31 1(d)(ii); 2005 ON 05 2 'change pressure [1]') counts (ms.structured_rows_columns, words at x >= CODE_X on a line
     that starts left of the codes). (b) 9702 practical tests 2002-2006 (papers 3 / 5): no table, no question number, labels
     'Part (b) (ii)' (2005-ON, 2006-ON 03), '(c)  (i)', '(e) (i)' repeated per criterion (2003-ON), '(d 1)' criterion
     subscripts (2003-ON 05), '2 A1' planning criteria, marks at the right edge as '[2]', '2' or '3/2/1/0' -> one reader
     `ms.alevel_practical_rows` (consecutive rows with one label merged); all 16 text MS 2003-2006 give paper totals 25 / 30
     except 2003-MJ 05 (27/30: its MS page 1 starts mid-part with no label - Cambridge's print; for A7). Display
     (`ms_layout._alev_old_practical`): printed labels taken out, rows start by an automatic row map from the reader,
     '(1 mark)' notes stay text (not the marks column - they made '[2]' a 'part total' and dropped it), '3/2/1/0' -> 3.
     (c) Old portrait MS (9702, pre-2013): a lowercase 'total' inside a sentence ('put a ringed total [4]', 'total internal
     reflection', 'sum / total momentum') was taken for the printed total: the word and the line's mark were dropped
     (2009 ON 31 1(b) [4], 1(c)(i); 2009 ON 21 q3, 33 q1; 2005 ON 06 q13). Now kept when a word stands before it.
## AS & A Level Physics 9702 - batch A1 (2024-FM .. 2026-FM, 95 papers, 2026-12-09)
GitHub pass 1 (run 48311241790): 95/95 exact totals; 270 reasons (fig_overlap 98, ms_table 72, ms_marksum 48 ...).
482. (A1, my own 477 too wide) Printed graphs WITH a caption ('Fig. 4.2', a graph to read from) were also taken as graph
     grids: a second crop 'grid1' over the captioned figure, grown up the page over other figures and sentences (90 reasons
     in A1, 46 grids in approved A0 2019-MJ / 2026-MJ / 2009-ON). extract: a grid is skipped when a captioned figure covers
     it (> half of the smaller of the two areas: several graphs side by side made one wide grid, pass 3) or a 'Fig. n.m'
     line sits within 45 pt under it. Real grids to plot on (no caption) stay.
483. (tried, reverted) MCQ option crop clamps (store.py sibling clamp, store_options row cut at the letter's edge) changed
     nothing for the A1 cases: the option boxes come from the option splitter before the crop. See 486.
484. (A1) '(c) (i) Plot a graph of 1/V ...': the cuts for (c) and (c)(i) on one line were 3.0 pt apart; the 3 pt sliver with
     the numerators' tops and the fraction bar was dropped (2024 ON 33, 2025 ON 33 coverage). 9702: same-line label cuts are
     merged whatever the gap (as pre-2013 papers already were).
485. (A1) Planning MS (2024 FM 52, 2025 MJ 52 / 54, 2025 ON 51): D-rows continued on the next page with an EMPTY Marks cell
     lost their Answer | Marks rule (taken for the table's right border: no text right of it), so the row was laid out with
     the Q column as its answer (text over the Q column, raw positions). 9702: the rule stays when another full rule stands
     further right. KNOWN cosmetic: 2026 FM 52 D10 label a little left (inside the Q column edge).
486. KNOWN (A1): MCQ option crops reach the neighbour's letter or half of the next option (2024 FM 12 q13, 2024 ON 12 q24,
     2025 MJ 12 q20 fractions as options) and 2024 MJ 12 q19 (question + fraction options as one picture, C and D cut):
     papers 2024-FM 12, 2024-MJ 12, 2024-ON 12, 2025-MJ 12 not approved until fixed (store_options option boxes, 9702-gated; next batch).
486b. (2026-12-11, closes 486) Two causes. (a) diagram_options cuts the option drawings exactly (ink + 1.5 pt, final test: every
     piece whole in one picture), then save_figure's fit_crop GREW each option back into its neighbour (the letter and top of the
     next row; 2024 FM 12 q13, 2024 ON 12 q24, 2025 MJ 12 q20 stacked fraction options): 9702 '_opt' pictures are not grown (as
     chemistry 299). (b) A question line with a ratio fraction ('What is the ratio d_Q / d_P ?') in the same extract crop as one
     row of fraction options (2024 MJ 12 q19; also 2024 ON 11 q13, 2025 MJ 11 q29, unseen: options stored with EMPTY text):
     store_options.alevel_option_band retries the split on the letter row alone (from letter A to the last word on the row,
     below the line ending '?'); the question fraction stays page text + rules. Blast: all 27 built 9702 MCQ papers rebuilt,
     47 questions changed - only option pictures (tighter, no neighbour letter); looked at every one. 9702 only.
Round 65 (2026-12-10): 17 ok / 9 wrong (1 of 5 calibration wrong: 2025 ON 31). Fixes, all 9702-gated:
487. MS (4-column / landscape tables): Cambridge repeats the Q label at the top of each new page and per sub-row ('1' x3 in
     planning MS, '1(d)(i)' twice): a label equal to the one above is shown once and the Q cell continues. A Cambridge
     label slip put right by MS_RELABEL is shown as the paper's part ('2(g)(ii)' -> '2(f)(ii)'; not for rows merged into their
     part). 'N max' under a part whose Marks cell shows N is dropped (2026 FM 33).
488. MS re-wrap: an underline under several words is drawn again under each word where it now stands (it stayed at its
     printed place and ran into the Marks column: 'bar / rod falling', 2026 MJ 51 D1); a small tick after 'Annotate with'
     stays on its line; a root's overline goes with the word under it; more room above stacked Guidance lines; chained
     superscript pieces ('10^{q×y-intercept}') stay one group.
489. MS cells drawn smaller: rows whose drawings are only roots / brackets (no wide fraction bar, no long superscript) are
     re-wrapped at the normal size (planning D10, 2025 MJ 54 / 2026 MJ 51); plain words after a formula wrap to a new line
     under it instead of shrinking the row (2026 MJ 37 1(f)). A tick table in a Guidance cell gets its columns narrowed to
     their contents and stays in the cell at the normal size; the table's own left border 5 pt right of the Guidance rule
     no longer counts as a column edge (the B1 marks of 2026 MJ 44 1(c) were in the Answer column).
490. Questions: clean.py took the last long lines of a graph grid (x 489-512) for the examiner rule and removed them
     (2009 ON 31-33 grids looked cut on the right): only the outermost long rule on each side is the examiner rule.
     Old papers (to 2009): a fraction bar typed as dashes '–––––' and a 20 pt Symbol root are drawn as lines; tall bracket
     pieces ⎛⎝ ⎞⎠ are drawn as smooth curves (2005 ON 05 1(f), 2009 ON 31 (e)). 2025+ merged fonts: a physics variable's
     most used shape is often its ITALIC one ('T', 'I'): for a letter whose most used shape is slanted, slant is measured from
     its most upright shape (weight still from the most used). TRIED AND REVERTED: splitting words by glyph style ('y-axis'
     with an italic y) - the per-glyph classifier is noisy ('r', 'f', digits flipped in 164 questions); 'y-axis' stays upright
     (known). 2005 grids: as printed (centred in the printed answer area; the blank at
     the right is where the examiner column was) - Dhruv's call asked, kept.
491. KNOWN (found 2026-12-10, already in approved A0): 2026 MJ 41 q2 2(d)(ii) Guidance - big brackets drawn as lines around
     '(1/3)(Nm/V)' are torn apart when the Guidance paragraph is re-wrapped (pieces '\/' left at their printed places). Next
     batch: a Guidance paragraph with tall bracket drawings is kept as one block (or goes under the row) instead of re-wrapped.
     Underline vs fraction bar (488): a bar is an underline when words of the same line stand outside it.
491b. (2026-12-11, closes 491) A Guidance cell whose text holds tall bracket pieces (⎛⎜⎝⎞⎟⎠ tokens, 3+) takes the 'copy as
     printed' branch of the tick-table rule (479): one uniform copy, never re-wrapped, without the cell's own rules and corner
     stubs (they had made the block 300 pt wide and pushed it under the Answer). 2026 MJ 41 2(d)(ii): brackets whole, block in the
     Guidance cell at ~81 % (the printed lines are wider than our Guidance column). Blast: ms_rebuild over every 9702 MS: only it.
492. (Dhruv r66) Graph grids off-centre (2005 ON 03 / 05: the grid stayed where the cut examiner column left it): every 9702
     graph grid alone in its unit (no words) is moved sideways to the middle of the question's width (widest unit); its
     background box moves with it and the unit widens (store._grid_centre, 9702 only, not MCQ). The unit keeps
     grid_dx [dx, printed w, moved line indexes]: store.verify compares the page with the grid at its PRINTED place
     (store._ungrid) - otherwise the repair step would replace the centred unit by the exact page picture.
     Dhruv: 'make the grid centre, don't ask for every one' - applies to all 9702 grids, no per-paper check.
493. (Dhruv r66, 2025 ON 31 1(c)) An MS row shrunk to 69 %: the arrows '↑' are small pictures inside the text line, and any
     picture stopped the re-wrap. 9702: a picture < 14 x 14 pt sitting on a text line is a proxy word of that line - the row
     re-wraps at the normal size and the picture goes where its proxy word went. Printed line breaks stay (as in every
     re-wrapped row).
494. (Dhruv r66, 2026 MJ 44 1(c), second time) The squeezed tick table in the Guidance cell: the Guidance cell's own right
     border was taken for a column; the table's bottom rule lies under the printed row (not in the unit) so the table was
     open at the bottom; the table touched the cell borders. Now: lines outside the table's outer columns are dropped,
     a missing bottom rule is drawn (as thick as the table's rules), padding 10 → 8 → 6 → 4 pt per column (the first that
     fits), centred with 6 pt margins in the Guidance cell.
## AS & A Level Physics 9702 - batch A2 (2021-FM .. 2023-ON, 117 papers, 2026-12-11)
GitHub pass 1 (run 48764468252, 17 min): 117/117 exact totals; 170 reasons (ms_table 69, ms_marksum 29, checks.text 23 ...).
486c. (A2, 486b too narrow) The option-band retry asked for a '?' line INSIDE the crop and all four letters in reach: 5 more
     questions kept question + fraction options as one cut picture (2022 ON 11 q11 / q33, 2022 ON 13 q06, 2023 MJ 12 q17,
     2023 ON 12 q11; A0/A1: 2019 MJ 13 q13, 2024 FM 12 q03, 2026 FM 12 q18). Now: letters searched from the page margin to
     the right edge; the band starts under the last sentence line above (3+ words, or the '?' line and its own hanging
     fraction T_E / T_M); diagram_options(strict=True) takes only words inside the band. Pass 2 found the band split DROPPED the drawing above
     the row (2021 MJ 13 q03, 2021 ON 11 q31, 2023 MJ 11 q24): the crop part above the band is saved as the figure (its bottom
     never regrows into the row), and plain options ('12 N', '0.75', no drawing in the band) stay editable text, not pictures.
     KNOWN, older: 2021 ON 13 q28 option letters C / D missing in the page view (the site shows the letters).
495. (A2) 'All error bars must be plotted.  Total length of bar must be ...' (planning MS 2(c)(i), 9 papers): the row is drawn
     cell-wise and the fallback took the word 'Total' for the printed total and dropped it. 9702: a 'Total' with no number
     after it on its line is a word.
496. (A2) 2022 MJ 41 3(b)(ii) (also 2019 MJ 42 q2, 2025 MJ 41 q4): a cell row with an inner table kept its answer lines at the
     printed width - text ran into the Marks column. 9702 uses chemistry's _wrap_overrun (C-gated before).
497. (A2) MS labels printed with a Symbol-font space glued on ('1(b)\uf020', 2021 ON 33 / 35, 2023 MJ 31): not read as labels -
     'no mark scheme for 1(b)' and q1's table took q2's 2(a)(i) rows. label_text drops U+F020 (9702).
498. KNOWN (A2): 2021 MJ 42 q5 Fig. 5.2 grid crop grew over the question sentence above it (spaces lost in the picture; the
     sentence is also editable text). 1 question.
499. KNOWN (A2): two MS rows drawn ENLARGED (2022 MJ 23 7(a)(i) x1.5 with nuclide symbols, 2023 MJ 51 2(e)(ii) x1.26 with
     big brackets): the only two in all 9702 (scan of every ms_p row); text and marks right. Not found in 30 min (the wrap
     output is already enlarged; not kb / _scaled).
500. KNOWN (A2, cosmetic): Answer-cell big brackets around R1R2/(R1+R2) torn when the row is re-wrapped (2021 ON 33 q1, 2 rows;
     491 fixed the Guidance-cell case only). Greek letter glued to the next word in MS pictures ('θis', 'βconstant'; also in
     approved 2019 papers): the Symbol glyph's own advance holds the space.
Round 67 (Dhruv, 2026-12-13, A2 round: 8 ok, 7 wrong; calibration 4/5) - fixed as classes, 9702-gated:
501. (r67, 2023 MJ 11 q24) the drawing kept above an option row (486c) still held the question sentence ('What is the ratio
     ... ?'): the figure now stops above the first sentence line (3+ words or the '?' line) under its lowest drawn piece.
502. (r67, 2022 MJ 41 3(b)(ii)) '(Fully correct table: <table> )': the brackets around an inner table go (a lone ')' line
     after 2+ table rules and its '(' word above, same x) - ms_layout._alev_paren_table, main row loop.
503. (r67, 2026 MJ 41 2(d)(ii), 2021 ON 33 1(b)/1(c)) big brackets: Guidance with tall bracket pieces is laid out at FULL
     size (491 had shrunk it to 81 %): its printed lines are kept whole and an overwide line breaks only at a gap outside
     any bracket pair and not next to = + - x (_alev_line_wrap). Answer cells (cell re-wrap): a pair of big brackets with
     everything between them is one token on its host line (the line with words outside the group). Empty space: a cell
     printed with a blank first line starts at the row top (portrait wrap, not when underlines / bars are in it - that
     sent 2026 MJ 33/37 1(d)(iii) to the cell fallback, caught in the blast), and 9702 rows trim an empty bottom band
     (chemistry's _trim_bottom).
504. (r67, 2026 MJ 44 1(c)) a Guidance cell that is ONLY a tick table (✓ under decreases / same / increases) repeats the
     Answer: dropped, with the sub-row lines it spanned (Answer and Marks).
505. (r67, 2022 FM 42 4(b)(iii)) scanned pictures in a mark scheme (3 in 2022 FM 42): paper brightness divided out (max
     filter, blurred), strokes darkened (gamma 2.2), the paper white; an ink strip cut by the top/bottom edge with a blank
     band between is whitened. Not a redraw - a vector redraw of a scan is not done automatically.
506. (r67, 2022 ON 13 q06) fraction / root options as LaTeX text, not pictures: pipeline/alevel_tex.py reads words (italic,
     Symbol Greek, sub/sup), stacked fractions (zero-height bars: an empty rect is never 'contained' - also fixed in
     editable.fraction_tokens for 9702, bars up to 320 pt), root signs (tick + diagonal + overline), big Symbol brackets;
     anything else -> None (pictures stay). Store: options {label, text (plain), tex}; the row is drawn from the page.
     Bank (run.py): q['options'] with tex and an 'options' content block \( ... \); the question line that sat in the
     dropped crop is added as a text block. 40/40 options of the 10 band cases read right, all parse in KaTeX.

507. (r67 blast, 9702 bank) fractions read by editable (now that zero-height bars count, 506): italic letters went into
     \text{} (\text{mgs sin}), words ran into the next letter in KaTeX ('forceF', \text edges are trimmed), the plain text
     lost its spaces ('changeinresistivity') and MCQ options read this way kept an empty options[].text. 9702 now: italic
     = maths letters, upright words and units in \text{} with '\ ' at the edges, text = alevel_tex.plain_of; empty option
     text filled from the options block (run.py). editable._alev_html_to_tex, ALEV only (0607 untouched). A fraction
     holding glyphs with no Unicode (2009 ON 22 q1, 42 q5: control characters) stays flat text (KaTeX cannot show it).
Round 68 (Dhruv, 2026-12-14, recheck of round 67: 6 ok, 2 wrong) - fixed:
508. (r68, 2022 FM 42 4(b)(iii)) a scanned MS answer picture still looked bad after the clean-up (505): it is DRAWN AGAIN on
     the question's own vector figure (Dhruv: 'you know the question image, draw the answer on it'). pipeline/alevel_draw.py
     + pipeline/alevel_ms_draws.json (spec read from the scan by eye and checked by physics: arrow from X 16 deg below the
     horizontal, grey dashed construction lines), placed by ms_layout._chem_redraw (the chemistry redraw code, 9702 file
     names msdraw_*); the drawing starts below the answer text. Other scanned 9702 MS pictures stay cleaned scans unless
     Dhruv flags them (each redraw needs a spec read by eye).
509. (r68, 2026 MJ 44 1(c)) empty band under a cell-layout row (the dropped tick table's sub-rows, 504): 9702 cell layouts
     close an empty bottom band too (_trim_bottom, as the re-wrap 503). Blast: 7 more rows 9-24 pt shorter, all match print.

## AS & A Level Physics 9702 - batch A3 (2018-FM .. 2020-ON, 100 papers, 2026-12-14)
GitHub pass 1 (run 49246800542, 10 min): 100/100 built, 163 reasons (ms_table 83, ms_marksum 23, checks.text 21 ...).
No scanned answer pictures in any A3 mark scheme (only cover logos and the 2020 FM 52 annotation legend are images).
510. (A3) a part letter printed 5-8 pt left of its column (2019 ON 23 4(b) at x 60.8, 2020 MJ 21 5(b) at x 63.8; the only two
     in all 9702): (b) and every later part went into (a)(iii). layout.label_tokens: 9702 letter between QNUM_X and LETTER_X
     = 'wide' letter (taken only as the NEXT letter).
511. (A3, 2018 ON 52 2(b)) '(b) Values of n, I and 1/n are given in Fig. 2.2.' is split at the stacked fraction into two lines;
     the right half ('n are given in Fig. 2.2.', same row, 24 chars) was not prose, so the table crop took the (b) line.
     extract.find_figures 9702: a line ending 'Fig. N.N.' that continues a prose line on the same row is prose (8 lines in
     all 9702, all in A3).
512. (A3, 506 too narrow) fraction / root options left as pictures: (a) a Unicode minus U+2212 inside a Symbol span (2020 MJ
     11 q36) -> Unsure; (b) a root sign drawn as a stroke AND a filled outline -> 3 roots + an extra 'bar' (one root per sign
     now); (c) Adobe Symbol PUA bracket pieces U+F8EB-F8F8 (2019 ON 11 q2); (d) a crop that is ONLY the four-option row
     (2020 MJ 11 q09) had no band. Blast over every 9702 MCQ: 6 questions change, all A3 (2018 MJ 12 q18, 2018 ON 11 q15,
     2019 ON 11 q2 / q11, 2020 MJ 11 q9 / q36), all read right.
513. KNOWN (A3, class 500): 2019 ON 51 / 53 2(a) 'y-intercept = lg(2pi/sqrt k) = lg 2pi - 1/2 lg k': the big brackets are
     pictures; the words after the inline 1/2 close up under it ('1/lg2k'). Not a re-wrap (band fits); cell layout. 2 rows.
514. KNOWN (A3): 2020 FM 52 q1 D1-D10 printed right-aligned INSIDE the Answer cell (x 714-720; 2018 / 2019 FM 52 print them
     in the Marks column and are fine): the codes are re-flowed into the answer text, Marks cells of the D rows empty. 1 question.
515. KNOWN (A3, cosmetic): 2018 ON 11 q15 question line 'gain in gravitatio nal potential energy' - the PDF prints the word as
     two spans 0.5 pt apart; the editable fraction (507) puts a space between them. 1 question. (alevel_tex now joins a word
     across spans of one line - no bank change in the blast.)
Round 69 (A3 round, 11 items: 6 fixes 510-512, 5 calibration) published 2026-12-14 on the shared-account review page.
Round 69 (Dhruv, 2026-12-14, A3: 7 ok, 4 'wrong'): (C1)/(A1) brackets in the Marks column (2019 ON 22 4(b)(iii), 2020 ON 23
3(e)) - asked: KEEP brackets (Cambridge's alternative-method marks). 2020 MJ 21 5(c)(i) - a question ('line or image?'), answered.
516. (r69, 2018 FM 33 q2) mark boxes (28 pt squares, rectangles or four lines) and the total circle in the right margin at x
     533-561 with no examiner rule: kept in the question pictures. clean.strip_examiner_boxes (9702 qp): one strip over the
     page's boxes, line art TOUCHED (each page's boxes are one path; a line's empty box never joins a Rect union). Blast over
     every 9702 qp: only 2018 FM 33 changes, nothing left of x 525 removed.

## AS & A Level Physics 9702 - batch A4 (2015-MJ .. 2017-ON, 112 papers; there is no 9702 2015 FM, 2026-12-14)
GitHub pass 1 (run 49263342929, 10 min): 112/112 built, totals exact, 299 reasons (ms_table 97, ms_marksum 62, ms_align 36,
ms_sweep 35, checks.text 28, flags 22 ...). No scanned answer pictures in any A4 mark scheme (only 2017 ON cover logos).
517. (A4) 2015-16 portrait mark schemes print RULED tables inside the answer (practical limitations / improvements A-F, planning
     'Mark | Expected Answer | Additional Guidance'): the old-row path re-wrapped them word by word into our narrower column -
     cells out of their rows, header words split, thin column rules taken as braces, '+' of 'y = mx + c' sent to Marks.
     9702 2010-2016 (ms_layout._old_rows, alev_rt_ / alev16_): a segment with 3+ vertical rules takes the chemistry ruled-table
     path (rigid, scaled to fit, left border on our Q | Answer rule, right edge at Marks); every piece of a table split over
     pages is placed by the question's fullest piece (units start at their own left edge); a straight thin rule is a column
     line, never a brace; a cell with a column rule to its right is never a mark (unless a lone number); a table whose last
     column holds only marks (planning 1, 'text | 1') keeps our Answer | Marks rows. 27 practical + 10 planning questions.
518. (A4) '(g) | (i) Limitations | (ii) Improvements' head: '(i)' was read as a label (2(g)(i), or letter 2(i) after (h)): rows
     under a part the paper does not have. ms.py + ms_layout lead_labels (9702): '(i)' followed by 'Limitations' is text -> the
     table is ONE row 2(g) (marked (i)+(ii) together, as A0 2009). '(h) (i)' on one row = 2(h)(i) in the layout too (2016 FM 33,
     2010-2016 only: 2009 ON 33 keeps its MS_RELABEL).
519. KNOWN (A4): 2016 ON 22 q6 - one unit wider than the page: the whole question copied as printed ('same' layout, 'B1 [1]'
     inside the picture). Text and marks right. 1 question.
520. (A4, 2017 ON 12 q17) options 'mg sin α / F': a Symbol span already holding the Unicode Greek letter -> Unsure -> picture.
     alevel_tex.GREEK (read only in Symbol spans). Blast over all 292 9702 picture-option questions: only q17 changes.
     KNOWN: q17's drawing was found as two overlapping figures (the question line with a stacked fraction not taken as prose):
     the drawing shows twice. 1 question.
521. (A4) 2016 MJ 51-53: 'Question 1 / Question 2' headings + a 'Mark | Expected Answer' table inside the answer made
     is_column_format pick the TABLE reader: 9 'questions', q2 kept one line. 9702 2010-2016: the table reader only when
     'Question' and 'Answer' sit on one header line; the column reader reads 'Question N' (x <= letter column) as question N.
522. (A4) planning Q1 lists (2015-16, unruled 'P / M / A / D' items) wider than our column wrapped word by word with marks and
     underlines left behind: 9702 2010-2016 rows use the chemistry reflow (C5 r60: carry, underline redraw, marks beside the line
     end) with a hanging indent after the code letter / item number.
523. (A4) a formula line with stacked fractions wider than our column (2015 MJ 52 2(e) 'Δf = (ΔI/I + ...)f') is scaled (>= 60 %),
     not wrapped (the bars were lost); only when the fraction's own line overflows. KNOWN (class 500/513): its big brackets are
     still placed off (drawn pieces), and a '+' at the line end goes to Marks. 1 row.
524. KNOWN (found in the A4 blast, approved papers): picture options alevel_tex reads fully but the bank keeps as pictures (band
     not found): 2023 ON 11 q14, 2024 FM 12 q20, 2025 MJ 12 q20, 2026 FM 12 q34. For a later fix (re-approve then).
525. (A4 pass 2, 2016 MJ 41 2(b)(ii) '3/2 kT = 1/2 m<c2>') the numerators of fractions at a row start went into the row above
     (the pre-2013 orphan-numerator join, round 26) - now 9702 2010-2016 too (5 questions; a lone '1' can still stay above:
     2016 MJ 41 2(b)(i), cosmetic).
526. (A4, 2016 FM 52) planning MS: the question headings '1 Planning' / '2 Analysis, ...' sit left of the number column found
     from the labels, and the 'Additional detail' items 1-8 sat IN it: q2's rows went to questions 3-9 (q2 showed nothing).
     9702 planning 2010-2016: a number is a question only on its heading line; '(c)(i)' printed as one word = (c)(i).
     KNOWN: '[Total: 15 marks]' leaves 'marks]' at the end of q1 / q2 there (cosmetic).
Round 70 (Dhruv, 2026-12-15, A4 round: 4 ok, 11 wrong; calibration 2/5 wrong - both 2015-16 planning) - 9702 2010-2016 gated:
527. (r70) 'Do it like how we do it': the 2015-16 PLANNING table 'Mark | Expected Answer | Additional Guidance' (and 2016 FM
     52 'Part | Mark | Expected Answer') becomes OUR rows before layout (ms_layout._alev16_flatten): answer where the Mark column
     was, the Guidance under it, the codes (A1 T1 U2 ...) counted into the Marks column (1 each), the printed head row and the
     whole printed grid gone (outer columns = rules covering >= 85 % of the unit's table height; row rules merged by y; stubs
     and column-to-column border pieces dropped); an inner values table inside a cell stays; free text under the table
     ('Uncertainties in Question 2') is a unit of its own. 2016 ON 5x 'Question | Answer | Marks' tables: only the grid goes.
     The practical limitations table (517) is the WHOLE cell: its outer border on our cell edges (left on Q | Answer, right
     on Answer | Marks, top / bottom on the row lines), row rules L..M, scaled to fit; '(i) ... (4 max.)' + '(ii) ...' -> 8 in
     Marks. '[4 max]' -> 4 in Marks; '[Maximum mark: 20]' / '[Total: 15 marks]' dropped. '(g) | (i) Limitations' with the
     letter right of the letter column is still the part letter (2016 MJ 32: the table had joined 2(f)(ii)).
528. (r70, 2016 FM 52 q1) planning list marks beside the FIRST line of their item (P / M / tick / number), not the last
     printed line; a ragged list line carries its overflow into the next printed line (40 pt, not 15).
529. (r70, 2016 MJ 52 q1) a row with no label that starts a new printed page continues the row above: one cell, no divider.
530. (r70, 2016 MJ 41 2(b)(ii)) both numerators of '3/2 kT = 1/2 m<c2>' join their line (the join repeats); a row starting
     with a numerator / superscript line gets a 3 pt top margin. '+' between terms ('y = mx + c') is never a mark (it sat in
     Marks in every practical q1). 2017 ON 12 q17: the second figure lying on the same drawing is dropped (alevel_tex).
Round 71 (Dhruv, 2026-12-15: 6 ok, 10 wrong - 'not learning from each iteration') - 9702 2010-2016 gated; decided with Dhruv:
practical / planning MS look LIKE 2017-19 (every marking point its own sub-row, heading = bold sub-row, mark beside the
point's first line); wide limitations table = full font, cells re-wrapped; values table = small table our style; the
'Uncertainties in Question 2' working goes under its own part's row ('[U3]' dropped, total unchanged).
531. (r71) the whole-cell limitations table is re-laid at FULL size in its columns (_wc_relayout): cells re-flowed by
     paragraph, row rules merged by y, underlines follow their words, lines drawn new; its 8 beside the head row.
     A single capital ('measuring / R e.g.') joins its line (548 family); an INDENTED line stays a line (548: 2015 ON 35
     'e.g. air movement / force on release / ...').
533. (r71) papers 3 / 5: a row splits into sub-rows at a paragraph gap (> 1.6 x size), before / after a bold heading line,
     before a hanging item (P M A D S, tick, number WITH a tab gap >= 5 pt: '5 points).' and '1/V' are not items) and
     before a second marked line. Never cut: inside a ruled table (rules through the gap, or the same column rules beside
     both lines - drawn cell by cell, one-column tables too, 544), between a fraction's lines (a bar with the denominator
     right under it; an underline sits 1.1-1.2 pt under its words, a bar 2.3+; a table's top rule is not a bar), a lone
     numerator line and its formula, a printed column table with no rules (both lines column-laid, unless a heading or a
     marked item starts), 'or' / 'and' lines, Guidance under its answer (546). Drawings in the gap stay with the sub-row
     above (a table's bottom rule), cut above a table's top rule; underlines go with the line they are under (535).
534. (r71) the planning 'Uncertainties in Question 2' pieces move under their part's last row and join it as one cell
     (numbered pieces '1 / 2 / 3' stay sub-rows); heading and '[U3]' dropped; empty rows dropped.
536. (r71) a superscript right after a word is never a mark ('pi2 x 10^2c' - the 2 sat in Marks; 2015 ON 21 'K2)').
537. (r71) an unruled row's drawings count in its height (a small table's bottom ran over the divider).
538. (r71) papers 3 / 5: a sub-row's single mark sits beside its first line (2017-19: 347 of 347 top-aligned).
539. (r71) a number right after a word on its line ('(at least 5' + 'points).') is text, not a mark (every practical q1
     had 25 marks for 20).
540. (r71) a lone 'Section B' row under a question is dropped.
541. (r71) a 2.8 pt '=' in its own font next to '<=' is a spacer (2015 MJ 33 '<=d').
542. (r71) a merged page-break row loses its own full-width top / bottom rules.
545. (r71) a scaled formula's bracket glyphs scale with it (2015 MJ 52 2(e) brackets stood at the unscaled places).
547. (r71) 'affected by...' / '( = ...)': a word's ellipsis is kept (leaders still go, r64).
549. (r71) a bar 1.1-1.2 pt under a word is its underline even with a line close below (2016 FM 52 'and' left behind).
550. (r71) a full stop never wraps alone to a new line (6 pt overhang allowed).
551. (r71) a sub-row whose table top rule sits above its first text gets the 3 pt top margin too.
552. (r71) the page-break merge (529) never takes a row with its own mark in papers 3 / 5 (2016 ON 51 2(c)(iv)); an 'or'
     alternative on a new page always joins (2016 ON 42).
LESSON (r71, process): review every 2010-2016 practical / planning MS at 3/4 of zoom or full zoom, never 2/3 sheets; judge
against the 2017-19 approved look, not against the print; after each fix re-render ALL of them (fixes broke others 4 times
in this round: column tables, one-column tables, guidance, marks).
553. (r71, 2015 ON 51 '(0.32 x 10-3)2') a big bracket token overlapping its neighbour is moved clear; the superscript after
     ')' sits right of the drawn bracket.
554. (r71, 2015 ON 51 2(d)(i)) in a flattened planning table a paragraph gap cuts only where a printed row starts ('Must be
     in the range ...' is the same C3 point as 'rho = 2.415 ...').
Round 72 (Dhruv, 2026-12-15: 11 ok, 7 wrong - ONE main class: 'reflow, not the printed line breaks') - 9702 2010-2016 papers
3 / 5 gated (ms_layout al35_):
555. (r72) FILL REFLOW: a printed line that was full in its printed column continues on the line above in our wider cell
     (_al_soft): the next word (with what is glued to it) did not fit before the column's right edge (planning table column:
     '_cr' from _alev16_flatten, minus the 5.4 pt cell padding; free text: the question's text right edge), or the line ends
     mid-clause (',', 'and', 'e.g.', a lower-case word) and goes on in lower case / digits. Never joined: a new item (code
     letter / number + tab), a bold heading, 'or' / 'and' lines, after ':', a new sentence (Capital after '.'), a Capitalised
     statement line, a line with its own '=' / '<=' ..., Guidance vs answer (other column), a formula band. Joined text keeps
     its marks; underlines and drawings follow their words (ysh line map). 'y-' + 'intercept' joins without a space.
556. (r72) never break an equation partially (Dhruv): at a wrap, words glued to each other ('(L-x' + ')/clamp'), joined by an
     operator (= + x / <= ->), a range dash ('2 - 5') or a number + unit ('0.90 s.', 'mA-1 mm-1') move to the new line
     together (_al_bound; the limitations-table relayout too).
557. (r72) FORMULA BANDS (_al_bands): printed lines whose ink overlaps (a fraction: numerator / bar / denominator) or lines
     printed in columns ('f2 / against / 1/V' stacks, the 'or' row under them) are ONE band, laid at full size as printed
     (never scaled: the 523 / r71 scaling is off for papers 3 / 5) and flowed by _al_flow when wider than the cell: column gaps
     closed to 14 pt, blocks moved onto new lines (never split), a block still too wide broken before a top-level '=' (not
     inside a bracket; the new line starts under the first '='); everything below moves down. A superscript alone on the
     mark's line is no baseline (2015 ON 53 'v2' kept the line from joining).
558. (r72, 2015 MJ 52 2(e) 'last bracket looks broken') tall brackets printed as Symbol pieces (PUA F8EB-F8FB top /
     extension / bottom): each piece picture was clipped at its character box (the hooks lost). Drawn whole as one path
     from the first piece's top to the last piece's bottom (_al_brackets; a top piece starts a new bracket, so two stacked
     brackets stay two - 2016 ON 51 2(d)(ii)).
559. (r72, 2016 MJ 52 q1 'smaller font') a 10 pt printed line of words / columns is laid at our 11 pt (the most used size
     of its words; formula bands keep their printed size).
560. (r72, 2016 MJ 52 q1 'no need for empty space between 2 lines') an empty band inside one cell is closed to one line
     pitch (5 pt around a formula), also between the two pieces of a cell merged over a page break (529).
561. (r72, 2015 ON 51 q2 '1/I not readable', question AND MS) the variable I is printed in Verdana (serif I); in our sans it
     was a bare stroke like 'l' / '1'. store.py: a lone 'I' in Verdana (or a nameless TT subset with Verdana's I width
     0.40-0.45 em) gets key 'gi' and is drawn in serif (a token 'IR' glued later: its leading I only) - 9702 2010-2017 only,
     needs a run.py rebuild. NOT via 'f': serif - the label / Total templates copy a row's first token ('5(b)(ii)' and
     'Total' came out in serif on the first try; caught by the field-level diff of all 169 changed files).
562. (r72, 2016 MJ 51 2(a) 'pi too close to E') a lone Greek letter is drawn in our font wider than printed (pi 0.69 em
     vs 0.55): the word after it moves clear of our glyph (_al_greek_gap, real Liberation Sans widths).
LESSON (r72): the target is OUR cell, not the printed line: for every printed line ask 'does it continue (join) or start a
new statement', and for every formula 'take an extra line, never scale'. Review = all 62 renders at 3/4 + a data-level diff
(token positions per row) after each change: regressions found this way inside the round (r8: lines after '/' split,
'Scatter ... x/h' / 'direction.' not joined, '(d2 - d1)' torn) were fixed before the round went out.
Known (r72, cosmetic, < 5 Qs): a numbered planning item whose printed continuation starts under its number (2016 ON 51 q1
2., 2016 ON 52 q1 7.) keeps that flush start (no hanging indent); 'must / be <= half a small square' wraps before 'be'
(the '<=' run kept whole).
Round 73 (Dhruv, 2026-12-16: 12 ok, 1 wrong) - 9702 2010-2016 gated:
563. (r73, 2015 MJ 51 2(d)(ii) '1/2 looks weird and broken') '1/2 (max k - min k) / k': (a) the lone '2' line was merged onto
     the line above (small-line join) AND placed again - drawn twice (the skip was chemistry-only; now alev16_ too); (b) the
     long fraction bar sits 1.2 pt under the '2' of 1/2, so it was taken as the 2's underline and redrawn 6 pt long: a bar
     whose words just above cover < 60 % of it is a fraction bar, drawn as printed. Blast: 4 planning q2 (2015 MJ 51,
     2016 MJ 51, 2016 ON 51 / 53), all checked.
A5a (9702 2012-MJ .. 2014-ON, 2026-12-16) - found by rendering all 86 distinct practical / planning MS before the round
(ALEVEL_PLAN 8), 9702 2010-2016 gated unless said:
564. 2012 is 'pre09' (< 2013): the old note gap-closer moved the CELLS of a ruled limitations table ('two readings are not
     enough' pulled under (i)): a column rule between two words = cells, never a note (9702 too).
565. 'scores 4 marks' / 'at least 4 points' in the text made a 'part-total column' -> every practical q1 lost its marks (0 in
     the Marks column): 9702 2010-16 marks columns are found from '[n]' only.
566. '(i) Limitations 4 max.' (no brackets) -> the 8 beside the head row (pre_mx_ read before the relayout).
567. 2012-14 points END with their mark ('... F also / increases ... vice versa. [1]'): when a second mark starts a sub-row,
     the new point starts after the line holding the previous mark (not mid-sentence). Also a part label alone on its line
     ('(g)' above the table) makes no empty sub-row.
568. Justified printed lines (2012-14 Word export): stretched word gaps go back to one space before the fill reflow.
569. A relation sign in a narrow symbol font ('0.70 m >h0 >0.50 m') ran into its neighbours: words after it move clear
     (_al_op_gap, 2010-2014; formulas with bars / drawn pieces untouched).
570. A raised '-1' at a line end ('n + 1/I / A-1', 5 pt above) and a number with a word right after it are never marks.
571. Limitations table with its row letters A-F printed OUTSIDE the left rule (2014 ON 35 2(f)): a letter column of our own;
     each word keeps its place in its column; the page-header box's rules caught in the unit are no columns (need >= 30 % of
     the table height, 2013 MJ 33).
572. A glued / operator run wider than its table column may break at its spaces ('video/film/record/(camera + playback)'
     overlapped the next column); wrap points decided once per paragraph.
573. 2012 planning item codes 'P1 / M3 / A1 / S1' hang like 'P / M' (wrapped lines under the text); unruled values tables
     (same column start on both lines, or a gap > 18 pt) are never joined; the pre09 double-space closer is off where the
     fill reflow runs (it closed the same gap twice: overlapping lines, 2012 MJ 51 2(c)(ii)); only a line that OPENS an
     equation ('k =', '=y-intercept', 'max k =') stays on its own line, an '=' later in a sentence does not block a join.
     Approved A4: 2015 MJ 34 q1, 2015 ON 34 q1, 2016 MJ 52 q1 fill better (one word moved up) - re-show + re-approve.
KNOWN (A5a, 1 question): 2013 ON 53 q1 method-of-analysis ruled table keeps its '[1]' marks inside the table (making it our
rows re-wrapped it word by word); marks visible, Marks column 13 of 15.
A5a chat 7 (2026-12-17): all 86 distinct practical / planning MS rendered again (r31-r35, left half 3/4) and read one by one
against ALEVEL_PLAN 8; every change re-rendered + token / marks diff of every changed file; 9702 2010-2016 gated unless said:
574. Symbol subsets re-use letter codes: a lone 'Y' / '[' 0.80-0.87 em wide draws '<=' / '>=' (2012 ON 31/33/35, 2014 MJ
     31/32/35: 'Range: Delta a [ 39 cm', '2.0 cm <= L Y 8.0 cm'); the italic twin font 'TT...oI00' was never tested (store.py,
     9702 2010-17 - needs run.py).
575. 2012 is 'pre09': the note-gap closer pulled the 2nd numerator / denominator of 'Dm/m x100 + 2 x DA/A' 40 pt left -
     torn formulas in every 2012 planning q2. A gap with a fraction bar over / under its words is a formula, never a note.
576. A root sign drawn as straight strokes ending in its bar ('1/2 sqrt(T/mu)') was taken for a brace (pieces < 14 pt wide):
     the formula fell apart and its A1 vanished. Strokes touching a root's bar are a drawing; the bars inside one path count
     as fraction bars (sub-row split); a code's mark goes beside the words, not on the numerator line above them.
577. The justified-gap closer (568) closed the gap a superscript printed on a line of its own sits in ('N Hz-2 m-2').
578. Bold '(d)(ii)' inside a planning Expected Answer cell was read as a part label (a row 2(d)(ii) in the wrong place);
     '(e)(ii) [U5]' working with no (e)(ii) row in the table goes under its parent (e).
579. 'max. 4' (number after max.) on the limitations head was not read: 2013 MJ 31 q2 had 12 of 20 marks.
580. The bottom of the page-header box ('Page 3 | Mark Scheme ...') caught above a unit's first text: stubs over the row.
581. 2012-14 points end with their mark: a paragraph gap under a formula is no new point (2013 MJ 51 'A eta = ... / Must
     include gradient ... [1]').
582. Planning 'Uncertainties in Question 2' pieces go under the row whose code they name ('[U4]' -> the U4 point), unnamed
     pieces after the piece before them; a numerator '1' over 'min E x min m' is no item number (cut into a sub-row).
583. Limitations table relayout: 'newton-' + 'meter' joins without a space; tab / justified gaps -> one space; '4 max.' and
     '(4 max)' never part; a centred head ('Do not credit') starts at the cell's left; a spaced list '/' may end a line.
584. (_al_op_gap) the line's mark in the Marks column counted as the line's end: no sign on a marked line was ever moved;
     the printed space after the narrow sign is kept after ours.
585. A full stop printed red / green (Word leftover) is black.
586. 2012 MJ 33 '70 # theta # 80': the PDF's substituted font PRINTS '#' for '<=' -> '<='; a lone combining long stroke
     U+0336 typed as the minus ('Lmax - Lmin', 2014 ON 33) -> '–' on the baseline.
588. A flattened planning table: a point starts where its printed row starts (T1's guidance sat under T2's mark).
589. A label printed '(' + bold 'a)' ('(a) (i)', 2014 MJ 32): one token, else no label ('2' / '2(ii)').
590. '(4 max)' bracketed on the limitations head re-wrapped onto two lines lost one 4 (2014 MJ 33 / ON 31 / ON 36: 16 of 20):
     read on the printed head row before the relayout.
591. A printed first column holding only the row letters A-F (wide, 2014 MJ 33 / 34) -> a letter column of ours (16 pt).
592. A note printed under a whole-cell table from its left border, justified: at the cell's text left, one space.
593. An item code under a numerator line ('5g / A C = ... 28 pi2'): the cut goes before the numerator; a numerator is never
     cut from its formula line when the denominator is the next line ('gradient / A mu0 = / 0.72NI').
594. Bracket-extension pieces alone (no top / bottom) are absolute-value bars '|b|' (2013 ON 36), drawn straight.
595. Superscript '–' + '1' printed as two runs: the '1' was a mark (2014 MJ 33 q1: 21 of 20).
596. A '[1]' printed past the page's right edge widened its unit by 8 pt: the whole planning q1 fell to the printed copy
     (2013 ON 51 q1: marks inside the text, Marks column 0) -> papers 3 / 5 units up to W + 15 keep our width.
597. (papers 2 / 4, 2014 MJ 42) the italic twin subset re-encodes too: 'near x R 0' = 'x = 0' (glyph_remap now also for
     'TT...oI00', 9702 2010-17): 3 questions.
598. (question side, MCQ 2009-2014) 'Space for working' printed under every question was kept as question text and layout
     (341 A5a + 21 approved 2009 ON questions): dropped (store.py, 9702 qp 2009-2016). Twin variants are now identical and
     stored once (18 more same_as in 2012 MJ 13).
599. (REPEAT of r64, found by pass 2) the r71 change 547 put the leader strip inside its own branch: every dotted leader
     glued to a word ('……(allow', 'oscillates......') came back in a rebuilt 2009-2011 MS (2009 ON rebuilt in pass 2 showed
     them in 16 approved questions). Restored for years < 2012 (2012+ kept as approved: a single '…' at a word is an
     ellipsis). 2009 ON put back to its approved state (its rebuild also changed practical question cuts - examiner column
     527 -> 570 - drift since A0): 'Space for working' (598) for 2009 ON 21 questions + that drift go with batch A6.
Round 74 (Dhruv, 2026-12-17: 15 ok, 5 wrong - calibration 2013 ON 41 q8 wrong: my 'known, cosmetic' for 'Section B' was not
acceptable), 9702 2010-2016 gated:
600. (r74) 'Section A / B' printed inside a question's last MS row (the next section's heading) is dropped before layout
     (2013 ON 41 q8 and 7 more papers 4 / 1 2010-14). Not 'known': a stray heading is wrong content.
601. (r74, 2014 MJ 33 2(f) 'two edges above, broken below, text written') the limitations table's top edge printed at the
     bottom of the unit above (its column stubs hanging to the unit edge) is dropped there; a printed outer border 3 pt inside
     our cell edge is no column (it was drawn twice); a note under the table in the same cell gets the table's bottom edge.
602. (r74, 2014 MJ 51 'pi square - that 2 looks odd, check others') a lone Greek letter printed in a symbol font larger than
     its line (pi 13.9 pt among 10.9 pt words) is drawn at the line's size; a sub / superscript after a Greek letter (pi2,
     eps0, theta1, lambda max) moves clear of our glyph. Blast: 50 questions 2010-16 (papers 2-5), all read old vs new.
603. (r74, 2012 ON 51 2(d)(ii) '1/2 looks small') a tiny stacked 1 over 2 (7 pt) in a formula is written as one '½' at the
     formula's size (2012 ON 51/53, 2016 MJ 23); bars printed as one path are split per piece first.
604. (r74, 2013 ON 36 1(f) '|b| does not look good') absolute-value bars (bracket-extension pieces alone) are written as the
     character '|' tight to their letter, one space after, not drawn as thin strokes.
KNOWN (A5a, 1 question each, text and marks right): 2013 MJ 21 q5(a) the ')' of a bold '(B1)' sits left in the Answer cell and
'max. 3' overlaps the last '(B1)'; 2013 MJ 42 q12(c) the label overlaps 'levels shown' and the lines under its values table
start left of the Answer column; 2014 MJ 33 2(f) top-border stubs over
the head row; planning 'Uncertainties' working keeps its printed indent (as approved A4).
LESSON (chat 7): the marks check by script (Marks column sum = question total on every practical / planning MS) found 6
wrong totals the renders alone had passed earlier (12/20, 16/20, 21/20, 0/15) - run it with every render pass.
A5b (9702 2010-MJ .. 2011-ON, 2026-12-17, chat 8) - all 58 distinct practical / planning MS rendered (left half 3/4) and read
one by one against ALEVEL_PLAN 8, re-rendered after the fixes (row-hash image diff r1 -> r2) + Marks-sum script; 9702 2010-2016
gated unless said:
605. 2010-11 limitations head 'Limitations    (4) | Improvements    (4)' (the '(4)' right-aligned in its cell, no 'max'): the
     8 was lost (2010 MJ 31-35 q2: 12 of 20). A '(n)' whose left neighbour on the head line is Limitations / Problems /
     Improvements counts; with its 8 the table is its own sub-row (552), not merged into the row above at a page break.
606. The pre-2013 note-gap closer pulled '<' over the subscripts of 't longer tube < t shorter tube' (2010 MJ 31-35) and
     '(allow ...)' over a superscript ('10^36  (A1)', theory 2010-16): the gap is measured from the end of the line's sub /
     superscripts that follow the word (within 8 pt); only a gap still > 40 pt is a note gap.
607. '(f)(i),(ii) Identify limitations and improvements' printed as ONE word (2010 MJ 32-35): read as the part letter (ms.py +
     layout) -> one row 2(f) (518); a heading line above the whole-cell table starts at the cell's left (was shifted with the
     table's letter column).
608. Cambridge label slips (ms.py MS_SPLIT for 9702, run.py splits / relabels): 2010 MJ 31 / 33 the limitations table printed
     on the next page with no '(f)' / '(g)'; 2010 ON 33 the first two points with no '(a)'; MS_RELABEL 2011 ON 34 '(a)' = the
     paper's 1(b). The forced label's line drops the printed question number ('2' beside '2(a)').
609. '(minimum 5) must be' near the right edge: a token 'n)' is text, never a mark (2010 MJ 34 1(e)(ii): '5)' in Marks).
610. '(i) Identifying limitations and suggesting improvements' over the table in the same unit: the table is a sub-row of its
     own (the heading had been scaled to 9.4 pt and drawn over the row above at y < 0).
611. 2010-11 planning working is named '[E3] / [E4] / [E5]' (not '[U3]'): read as U3 / U4 / U5 - each piece goes under its
     own point ('C [E4]' and 'tau [E5]' had all gone under U3).
612. A small ruled values table inside a planning cell (2010 MJ 51 2(b), 2010 ON 53 ...): the pre-2013 'old column stub' rule
     dropped all its vertical rules - kept as drawn; a top / bottom edge lost with the grid's row rule is drawn again.
613. '(ii) Improvements [4] | Do not credit': the head's '[4]' (not the last thing on its line) made a part-total column and
     every '[1]' right of it a part total - 2010 ON 31 / 33 q2 had 8 of 20. A '[n]' with words to its right is no mark column.
614. A numerator line over a fraction bar above the label's line joins it however long its words ('A/B = (y - intercept)/
     |-gradient|', 2010 ON 33 1(e); 'p.d. = work done .../charge' 2015 MJ 22, 2016 ON 21/23, 2016 FM 22 - approved, better);
     bars drawn as ONE path are split per piece for the fraction tests (note-gap closer too).
615. '(Graph) Axes -' printed in the label column set the unit's indent: every line of 1(d)(iii) moved right 55 pt (2010 ON
     34 / 36). A '(Word)' side heading starts its line at the answer's left edge.
616. 'Or:' (with a colon) is an alternative line like 'or': no sub-row cut before it.
617. A line 'square; penalise >= half a small square.' did not join the full line above ('opens an equation' test matched the
     '>=' as 3rd word). An equation opens a line only when the words before the sign form a short name (<= 14 chars, no ; , .).
618. Whole-cell table cells: a numbered item '2.  Use thinner rule' starts its own line; a line hanging under the item's text
     ('x value.' under '1.  Use larger ...') continues it (2011 MJ 32 / 34).
619. Absolute-value bars printed as the box character U+2502 ('|d| < ...', 2011 MJ 33) or as one path of two strokes around a
     letter ('|b|', '|A/B|', 2011 ON 31 / 34) are written as '|' tight to the letter (604's look).
620. A bare digit under a fraction bar (the '2' of 'sqrt(g/2)' at the right edge, 2011 MJ 52 A2) is no mark.
621. A line printed in columns (2+ gaps > 25 pt: 'q2 against p | q against sqrt p | ...') gets no note-gap close (the roots
     were left behind: 2011 MJ 52 A1 overlapped); flattened planning tables get none either.
622. 2010-11 planning rows printed tight to their rules (2011 MJ 52 q2: baseline 1-2 pt over the row rule): a word belongs to
     the row where its middle is; the last row keeps text over the unit's bottom rule. The whole q2 had fallen apart (head row
     kept, answers / guidance interleaved, 13 of 15).
623. A glued run wider than its table column ('timer/frame-by-' + 'frame/increase', 2011 ON 33) breaks after its '/' (only
     that run; 2015 MJ 31 'thickness/cross-sectional', 2016 ON 33 'Air conditioning/draughts' approved - now fit).
624. Notes under the limitations table start at the cell's text left also when printed indented (2011 ON 34 / 35).
625. (papers 2 / 4) a code is never a side note: 2011 MJ 42 q11(b) 'B1 B1' printed further right than (a)'s '(M1)' codes were
     dropped (Marks empty).
626. (papers 2 / 4, all 9702) 'max n' inside a bracketed note mid-line ('(any two ..., 1 each, max 2)') is text: it had been
     moved to Marks / dropped with a lone ')' left (2010-11 + approved 2012 ON 41 q8, 2013 ON 41 q9/10, 43 q9, 2014 MJ 41 q13,
     2009 ON 42 q9).
Also: 567 'points END with their mark' is 2012-14 only (2010-11 print the mark on a point's FIRST line: 2011 ON 36 'Column
headings:' had its own sub-row); ms_marksum.py: a 'ringed total of plotted points' row was skipped as the Total row (19/20
false hits in every 2010-11 practical q1).
KNOWN / = print (A5b): 2011 MJ 31 / 33 / 35, 2011 ON 33 'Value of I [<] non-zero value and [<] 10 mA', '55 cm [<=] l [<=] 65 cm':
the printed PDF has NO glyph for these signs (Type1 subsets of 87 bytes; MuPDF shows blanks too) - shown as printed; 2011 MJ 35
q1 / q2 the printed MS adds up to 18 / 19 of [Total: 20]; 2010 ON 33 q2 first points unlabelled in print (now 2(a), 608).
Approved re-show (blast 2012-16, 20 questions, all read old vs new): 614 fractions (2015 MJ 22 q1, 2016 FM 22 q5, 2016 ON 21 / 23
q6), 626 'max n' (5 theory), 606 gaps (2012 MJ 41 q7, 42 q2, 2012 ON 22 q6, 23 q5), 612 values-table rules (2012 ON 51 / 53 q2),
623 (2015 MJ 31 q2, 2016 ON 33 q2), 624 note (2012 ON 34 q2), 617 'i.e. b = ...' joined (2012 MJ 34 q1), 2012 ON 35 q2 (0.6 pt).

### Round 75 (A5b, Dhruv 2026-12-17: 11 of 22 wrong) - 627-633
627. (all 9702 <= 2016) Codes in the Marks column kept the printed font's WIDTH and the SVG draws a word with that width
     (textLength): '(M1)' stretched 19 %, 'B1' squeezed 4 % - 'should be in our font and size' (2011 MJ 42 q11, 2013 ON 41 q10).
     Every code / mark in the Marks column takes our font's own width, right edge kept (_al_marks_w). 2017+ were already right.
628. (all 9702, Dhruv 'yes, all years') Our font's '½' is small (digits half the line's figures): every '½' in the Answer /
     Guidance columns is drawn at 1.3x its line's size, '½mv' split around it, what follows on its line (words, scripts, a
     fraction's parts and bars, never the line above / below) moves right; a full line keeps all '½' of its cell at the size
     that fits (one size per cell). Hooks: 2010-16 portrait post pass, 2017+ in the general return of build().
629. (2010-12 papers 3 / 5, inner values tables 612) '330 or' / '333' wrapped in narrow printed columns: each cell on one line, a
     column as wide as its widest cell (never narrower than printed), rows one line high, what is under the table moves up
     (_al_itab_flat; 2010 MJ 51 / 52 / 53 2(b); 2012 ON 53 2(b)).
630. (2010-16 limitations tables) the note under the table was scaled with it (9.6 pt) and kept its printed two-line gap:
     11 pt, flowed from the cell's text left, a new line where the printed line ended short or a new footnote ('**') starts,
     one line under the table (2014 MJ 33 2(f), 2012 ON 35 2(g)) (_wc_note_flow).
631. A limitations table whose last row ran empty onto the next unit (2012 ON 34 / 35 2(f)/(g): an empty band + rule over the
     note): no table in that unit - the note starts at the top of our cell.
632. (data, Dhruv: 'follow the question paper') 2011 MJ 35: 'Evidence of repeat times / readings' printed with no [1] (the
     paper gives (b) / (a) 2 marks) -> its own sub-row (MS_SPLIT) with mark 1; q1(c) 'scores 4 marks, five sets 3' -> '5 / 4'
     (the paper gives (c) 9). pipeline/alevel_ms_fix.json; both questions now add up to 20.
633. (data, Dhruv: 'fill in <=') the blank glyphs of 2011 MJ 31 / 33 / 35 range lines filled in: '0.5 <= V <= 1.5 V', '1.8 s <= T
     <= 4.5 s', '55 cm <= l <= 65 cm', '1.5 cm <= l0 <= 3.0 cm', '20 s >= T >= 5 s' (descending), 'and <= 10 mA'; a printed blank gap
     after the sign closes (alevel_ms_fix.json 'lines', word-level old -> new). 2011 ON 33 had its signs (not affected).
Question side: 627b (2010 ON 31 / 33 / 34 / 35 / 36 graph grids) the grid's cut box held 16 pt of blank page right of the
drawn grid, so 'centred' grids sat left: _grid_centre centres what a pure grid (no words) draws (store.py _grid_drawn_x).
Answered, no change: 2010 MJ 23 q5 '(M1)(A1) as printed' = our text in our font (627 made the width ours).
Blast: 9702 2005-2026: 608 questions only code widths (627), ~330 '½' (628) - read old vs new as row-hash diff sheets (2010-16
143 questions, 2017-26 236 questions); 242 approved papers re-approved after the check (2009 ON waits for A6).

### A6 (9702 2007-MJ .. 2009-ON, 2026-12-18, chat 9) - 634-651
All 42 distinct practical / planning MS rendered (left half 3/4) and read one by one (r1 -> r9, row-hash diffs between passes),
Marks-sum script with every pass. Pass 1 had them on the generic pre-2009 path: rows by question order with skill headings
dropped into the wrong rows, tables re-wrapped word by word, 17 Marks columns off (0/20, 2/20, 4/20, 0/15 ...).
634. The 2010-16 portrait rules (every '2010 <= year <= 2016' gate in ms_layout / ms.py is_column_format) now start at 2007;
     papers 3 / 5 test the paper code without its leading 0 ('05'[0] was '0': 2007-09 planning got none of the al35_ rules);
     plan16_ (planning reader 526) reads 2007-09 'ms_05' too ('1 Planning (15 marks)' / '(a)' at the number column: 2009 MJ 05 had
     no mark scheme at all). Skill / planning headings printed at the number column ('Graph (3 marks)', 'Quality of data',
     '2 Analysis, ...') set their unit's left and pushed every answer line 40-64 pt right: _alev09_heads moves a heading line to
     the answer text's left (practical units with no label: the median line start); lines inside a ruled table, marked planning
     lines and a question number + its heading never move.
635. 2007-09 practical schemes repeat a label for every marking point ('(a)(ii) First value of d' + '(a)(ii) First value of h'):
     the 'printed twice = the next roman' relabel (2005 MJ 02) is off for them (2007 MJ 32 q2 had shifted labels and 4/20 marks).
636. ONE '[4]' printed 15 pt left of the '[1]' column made a 'part-total column' (every '[1]' dropped): a marks column needs 2+.
637. A Word font printing Windows-1252 codes as C1 controls (2007 ON 31: '\x96' en dash, '\x92' quote, '\x8f' opening quote)
     drew empty boxes: written as the characters (_c1252, all 9702 - no C1 char in any 2010+ store).
638. 'B1' / 'A2' inside a limitations or analysis table (2009 MJ 32 q2 'B1 Use longer wire', 2008 MJ 05 'A1 | A2' head) made a
     codes column: every word right of it dropped as a side note. Papers 3 / 5 2007-09 mark with [n]: no codes column.
639. Limitations heads of 2007-09: 'Improvements.', 'Limitation (4 max)', 'Problem (P) | Solution (S)', 'Limitations/ sources of
     error' -> the whole-cell table (T) for paper 3 (not paper 5: its values tables stay small).
640. Their 8: '[4]' on the head line or the line under it, '(max 4 marks)', 'Max 4 | Max 4' under the table; a printed '[8]' under
     the table is the same 8 (moved beside the head, never added twice); one 8 per row label (a table over a page break).
641. A table whose right border lies 1.4 pt past the unit's edge (2008 ON 32 2(f)) counted 2 columns, no table: the border counts.
642. Whole-cell table cells: 'Cs  Motion/position ...' (code + subscript) - its printed lines hang under the text and continue it
     (also after a line ending in '/'); 643: a head word printed 1.5 pt right of its column rule belongs to that column.
644. '(f) (i) & (ii) Identify ...' / '(e) (i)' + 'and (ii)' on the next page: ONE row (ms.py + layout drop the '(i) & (ii)').
646. 'Question 1' / 'Question 2 Analysis, ...' heads: the number is our Q column (a stray heading row otherwise, r74 600).
647. (data, alevel_ms_fix.json - like r75 633) blank / misread glyphs: 2007 ON 31 Delta (hypotenuse of the Delta, Dy/Dx, 2 mm <= Dx),
     2008 ON 32 'T(d) < T(c)' (read as a prime), 2008 MJ 04 q3 '<= +-0.6' (italic twin read as a division sign).
648. KNOWN (data mark): 2009 ON 52 2(d) C3 'Unit of g' printed at a page top under a superscript line - the flattened planning
     table lost its code; its 1 kept as data until the flatten reads it.
649. Planning 'D' item lists: item '1.' / '2.' (with the next / previous number under it) is no question number (2009 ON 51/52).
650. 'Summary of shorthand notation ...' printed after the last question (2008 ON 05): not its scheme - cut.
652. (theory 2007-09, pass 2 'not fixed') 'any two, M1 + A1 each, max 4 ..... [4]': 'max 4' mid-line was moved beside the
     part total and both dropped (2009 ON 41 q3, approved A0 too): 'max n' mid-line stays text for 9702 2007-09 (3 questions).
651. (question side, 2007 MJ 01) '27' printed at x 43.5, 6 pt left of the number column: questions 27-40 had gone into question 26
     (layout.label_tokens, 9702 2007-09 two-digit numbers only - the only such word in every 2007-09 qp).
KNOWN / = print (A6): 2007 ON 31 blank glyphs with no clear meaning ('(l ?, V ?)', 'V ? 1', 'A (V ?-1)') shown blank as printed;
2009 MJ 31 2(d) 'Special case: ... [2]' (Marks 22 of 20 = the print's alternative); 2007 ON 01 q23 first line kept as a picture
(its minus / pi glyphs are blank in the text layer). Cosmetic, < 5 questions: indents of '(Graph)' continuation lines, the 8
beside 'Max 4 Max 4' (2008 MJ 31) / under the table (2009 ON 32) instead of the head, '(i)' on 2(g)(i)-type table rows,
2008 MJ 05 q1 heading indents, 2009 MJ 31 'Special case' line (superscripts 'nd' off their numbers, '0' moved - OPEN, next chat).
LESSON (A6): a new era of an old layout ('2010-16 rules') is first widened as ONE change (gates), then rendered in full: 17 wrong
Marks columns became 1 with the first rebuild; the rest were era forms (heads, labels) - list them from the renders, fix once.
Round 76 (Dhruv, 2026-12-19: 9 ok, 11 wrong; chosen: question tables -> text tables in ALL 9702 years (next chat), skill
headings 'top of its own row'):
653. Mark boxes right of the examiner rule (2007-09 papers 3 / 5, '... [2]  [ ]'): (a) one path of 13-17 short lines
     (clean.strip_examiner_boxes: a column of boxes drawn as ONE path; total circle ending at x 577 - limit 575 -> 579);
     (b) boxes drawn in the SAME path as a table (2007 ON 05 Fig. 2.2): store.unit drops qp line items right of x 527 that
     are < 33 pt long (OPT.ALEV_OLD). Only 2007-09 papers 3 / 5 print them (scan of every 9702 qp). Also took the empty
     space at the end of 2007 ON 31 q1.
654. 'total' lowercase followed by a word ('total resistance = ...', 'total variation ...') was dropped as a Total row in
     every ALEVEL year: a sentence word. Restored 'total' in 10 approved 2010-12 questions (re-approved) + 4 A6.
655. Skill / planning headings ('Table of results (2 marks)', 'Quality of data') printed ABOVE their point ended the unit
     before it - shown at the bottom of the wrong row: they move to the top of the next unit (_alev09_head_down), the Q
     label climbs to them, the row rule above goes across Q and the one below stops at the answer (portrait post-pass);
     a lone bold heading printed indented ('1(d)   Conclusions') starts at the answer left (never 'Total').
656. 'Max 4  Max 4' printed under a limitations table: the row goes, its 8 beside the table head; indented notes under
     the table start at the answer left.
657. Planning schemes 2007-09 (paper 5 q1 ONLY - on q2 the code-gap rule moved values and lost marks: 2009 ON 52 14/15,
     caught by marksum): 'P1 <57 pt tab> text' -> text 8 pt after the code (hanging lines and their underlines with it);
     '(n marks)' headings bold at the codes' left. Codes further right ('A1  A2' heads of a table) are not codes.
658. An equation printed over two lines so that each mark has its own line ('236U -> 232Th' / '+ 4He', M1 / A1): the
     '+ ...' line joins the line above (marks stay stacked) - 9702 2007-09, any paper.
659. Control codes of a text font that print NOTHING (2007 ON 31 MS 'm=\x02', '(V \x05 -1)'; 2007 ON 01 q23 / q39) made
     the whole span glyph pictures (Times-like, letter-spaced 'candidate s figures ...'): store._blank_cc renders the
     code's own box; no ink -> not odd, the code is stripped (OPT.ALEV_OLD). Narrow codes (< 2 pt: HelveticaFraction
     '1' '2' ink outside their box) are never blank.
660. (question side) 2007 ON 01 q11 options drawn as one figure with A-D over it: store_options ALEV_OLD retries labels
     with reach 45 and compares max extents (min >= 0.3 max) - 4 option pictures.
OPEN after r76 (next chat): question tables -> text tables, all 9702 years (Dhruv's choice; approved papers rebuilt and shown
again); 2009 ON 33 2(h) head 'Improvements.' re-wrapped into the LEFT head cell (a '[4]' mid-line shifts the rest of the
line - seg/first_sh path, pre-existing); 2009 MJ 31 'Special case' line. = print: 2009 ON 33 'Es' empty; 2009 ON 22 6(c)
table; 2009 ON 52 2(e)(ii) 'b' list head (like 'g', 'Gradient'); 2008 ON 05 2(d) nested e/m fractions; 2007 ON 01 Omega /
alpha / beta / pi blank in the PDF's text layer (no ink in any renderer).
Round 77 (Dhruv, 2026-12-19: 7 ok, 4 wrong):
661. 658 undone (Dhruv: '+ 4He' stays on its own line - M1 / A1 each have one - but 'put it properly, padding, no
     overlap'): a lower index ('90' of 232/90 Th) touching an upper index of the next line ('4' of 4/2 He) pushes the next
     line down (_nuc_gap: only lower-over-upper index pairs that overlap in x and touch by > 1.5 pt). Also fixed the
     stacked 3/2 e over 2/3 k (2009 MJ 21/22 4(b)).
662. A row left with only its cell frame after the 'Max 4' row went (2008 MJ 31 2(f): an empty line under the table)
     is removed; the notes under the table use the same test (_only_frame), so they now start at the answer left.
663. '(x' at a line end ('range (7.00 - 7.35) (x / 10-7).'): an opening bracket (with x / ÷) never ends a line.
664. Fraction characters (½ ¼ ¾ ⅓ ⅔ ⅛) printed at 14.3 pt in 11 pt lines 'look odd': they take their line's size,
     the rest of the line (indices too) closes up. 2007-09 only for now: approved 2010-2019 MS carry ~550 such tokens
     in other layout paths -> NEXT (with the question tables; re-show approved samples).
Still: 2007 ON 05 Fig. 2.2 - the mark boxes are drawn in the same path as the table, so the FIGURE crop keeps them (653
fixed the question text only); goes with 'question tables -> text tables' (the text table will not carry them).
Round 78 (2026-12-20: 2 ok, 1 wrong):
665. An equation's two fraction bars drawn as ONE path of two strokes ('Delta(e/m)/(e/m) = Delta gradient/gradient',
     2008 ON 05 2(d)): its box was taken as one underline of the words above and redrawn from 'm' to 'gradient' - one
     bar through the '='. Same-height strokes of one path are split first (_split_hbars; 2007-09 for now -> 2010+ NEXT).
Round 79 (2026-12-20: 1 ok) - 2008 ON 05 approved. Chat 11, the A6 classes for all 9702 years (Dhruv r76 / r77):
666. (question side, all 9702, Dhruv r76 'que table should not be an image') question tables captioned 'Fig. n.n' stayed
     pictures when store_options.grid() failed: (a) 2007 ON 05 Fig. 2.2 - ONE path holds the table and the mark boxes down
     the page, its box centre lies outside the crop -> 0 segments: for 9702 a stroked path crossing the crop gives its own
     lines inside it; (b) mark boxes right of x 527 (< 33 pt, 2007-09) are no rules; (c) 2008 ON 05 - every '±' in the
     cells is DRAWN (a 6 pt '+' over a bar): strokes < 8 pt are glyphs, a '+'/bar pair is a '±' in the cell text, any
     other drawn glyph keeps the picture; (d) 2016 ON 51 / 53 - the 'Data: C = ...' sentence above the grid in the crop
     is question text, not stray words; (e) > 12 columns = graph paper (its ticks went with the short strokes). Survey of
     all 3199 9702 'Fig.' pictures: 7 tables -> text (2007 MJ 05, 2007 ON 05, 2008 ON 05, 2009 MJ 05 Fig. 2.2; 2016 ON
     51 / 53 Fig. 2.2; 2017 MJ 41 Fig. 10.1); graphs and circuits unchanged (blast: only those 7 questions).
667. (664 widened, Dhruv) '½' at the LINE's size in 2010-2019 MS too (628's 1.3x kept for 2020+): 211 approved questions
     change only the '½' size and the x of what follows it (token diff of all 226 changed files: nothing else).
668. (665 widened) same-height strokes of one path split for every 9702 year: 2010+ draws the same (8 questions, paths
     only), no text moves.
669. (r76 open, 2009 ON 33 2(h)) the pre-2017 note-gap closer ('limitation.      [4]') pulled the rest of the line left
     across the table's column rule: 'Improvements.' fell into the left head cell. The close stops at the next column rule.
670. (r76 open, 2009 MJ 31 2(d) 'Special case: If 2nd ...') _alev09_heads moved a line printed at the number column but
     left its superscripts ('nd', keyed as a line of their own 2.5+ pt above) and every digit right of 0.55 w ('2', '0'
     taken as the line's mark): words over each other. Superscripts within -6..+4.5 pt move with the line; only the
     line's LAST token can be its mark. The '2' in Marks was the '2' of 'for 2nd' (Marks now 20 of 20, not 22).
     Caught by GitHub (run 50641901008 = full run.py of 29 sessions): the first 666 version dropped short strokes and read
     crossing paths for EVERY 9702 table -> MCQ option tables with fraction bars changed rows / option text (2011 MJ 11 q9
     '4 1 mv 2', 2016 MJ 13 q7), 6 planning values tables lost a row. Narrowed: crossing paths only 2007-09 (grid() only),
     short strokes dropped only when a drawn '±' is found, the > 12 columns guard only then. Local rebuild = pre-run state.
     NOT mine, found by the same run (approvals revoked, round 80): 10 approved practical papers (2010 ON 31/33/35/36, 2012
     ON 31/36, 2013 MJ 33, 2013 ON 31/33, 2017 ON 31) rebuilt with the CURRENT code trim the empty space after the last part
     (653's examiner-column work) - old code gives the same; store drift since they were approved.
A7 (9702 2002-MJ .. 2006-ON, chat 11) - pass 1 run 50641901008 (with the changed sessions): 276 reasons, NOT yet resolved.
Classes: 71 'no table' = 2002 scanned MS (D3); 3 'no questions' = scanned qp 2003 MJ 02/06, ON 02 (D3); paper 6 'marks 100,
cover 40' + options page coverage (463); 52 'code in answer' = practical criteria labels (as A0); 40 verify 1-2 % extra ink;
25 MCQ options in tables / figures; 26 marksum. THE open class: 2003-06 practical-test MS (papers 3 / 5, 21 questions) are
on the old reader (481): one row per printed label, headings not sub-rows, marks lost (2003 MJ 03 19/25, 2004 MJ 03 2/25,
2005 MJ 05 3/30, 2006 ON 03 0/25 - its print has no [n] at all). Experiment (ms_layout _Y0, env AL03=1, default OFF):
the 2007-16 rules from 2003 for papers 3 / 5 -> sub-rows + marks beside points (2004 MJ 03 24/25), but era forms remain:
a part's first line goes to the row above (label printed lower than its first line), 'Graph' heading in the label column,
'25 marks in total' inside the last cell, some heading lines joined to the next line. Next chat: those forms, then on.
Round 80 (Dhruv, 2026-12-20: 10 ok, 2 'wrong'): 12 papers approved (2007 ON 05, 2009 ON 33 + the 10 drifted practical papers).
- 667 + 664 UNDONE (Dhruv, after a side-by-side picture: 'C everywhere'): '½' 1.3x in ALL 9702 years (628); _frac_size no
  longer runs (2007-09 '½' back to 1.3x). Blast 2007-19: 185 questions back to their pre-chat state; 2007-09 ½ now 1.3x;
  the rest = 665 path splits (same drawing).
671. (r80, 2009 MJ 31 2(e)) '(e)(i)' + 'and (ii)' over the limitations table: the Q cell shows '2(e)(i)' / '&' / '2(e)(ii)'
     on three lines, the 'and (ii)' row goes (_and_ii, 2007-09 practical path). Dhruv chose it for this form only (2009 ON 33
     stays '2(h)').
- 2016 ON 51: his note was a question ('is the question table text?') - yes, it is text (666); no change.
Round 81 (Dhruv, 2026-12-20: 2 ok, 1 wrong) - 2009 MJ 31 approved:
672. (r81, 2009 MJ 32 1(d) 'that 1/2 on the power looks very small, increase it') a '½' in a superscript ('cm^-½') was
     left at its 7 pt script size: scripts take the 1.3x of 628 too (_al_half_big, all 9702 years); what follows on its
     base line moves right. Blast: 39 questions 2008-2025 changed, token-diffed (only '½' size / x after it; one bar).
A7 (chat 12) - the 2003-06 practical tests on the 2007-16 rules (AL03 now ON) + their print forms; all 23 distinct
schemes rendered (ms_compare --zoom, left half) and read after every change (r1 -> r2), ms_marksum every pass:
673. (_alev03_pre, papers 3 / 5 2003-06) 'N marks in total' / '[Total: N marks]' lines go; 'Part' before a label goes;
     '3/2/1/0' = 3 marks; a label / mark printed 1-3.5 pt off its point's first line sits on it (the line went to the row
     above); '(g' + small '1' + ')' criterion labels = the part label; a lone letter 2-4.5 pt under a word = its subscript
     ('T' 'o'); theta drawn as a filled outline (2003 MJ) and ASCII glyph pictures (2006 MJ 05 '4.7 x 10 ... m') become
     text, bullet glyphs '▪'; 'Graph' in the label column = a bold side heading; the length l (and an italic I) in serif
     italic (l vs I); Times-printed schemes (2005 / 2006 ON 03) take our font's word widths (they were squeezed /
     stretched); '(1 mark)' never a mark; 'B1 = 0' never a mark; '(d)(iii)' starting a continued line is text.
     Era join / cut rules (ALEV_YR <= 2006): a line with the point's mark is a title (no join unless it ends in a
     connector); a new line in capitals / a number / 'e.g.' / a bullet never joins; a short line + lower case = the next
     list item; '(1 mark)' alone joins the line above; a double-spaced scheme (2004 ON 05) cuts only at a marked line;
     planning codes A1-D (incl. 'C', 'D1/2') start items. Data (alevel_ms_fix.json): 2003 MJ 05 alpha / beta (read as
     'µ' / '∂'), 2006 MJ 03 '<=' ('Y'), 2006 MJ 05 lg(I/A) slash, 2003 ON 05 two '…' (blank glyphs).
674. (ms.py alevel_practical_rows) '2 A1 Use of ...' (the answer starting at x 117 < 125 in the label zone) was no question
     label: 2005 MJ 05 q2's whole scheme sat in 1(g) (q1 30 / q2 0 marks); a part's mark '3' at the top of a page was
     read as the page header ('Paper 3'): 2003 MJ 05 1(a)(v) 'Measurements' (3 marks) lost. All 16 practical papers
     2003-06: marks 25 / 30 exact, every Marks column = question total (2006 ON 03 prints no marks at all).
675. (theory 2002-06) a '1' per point + a bold '[n]' part-total column 0.04 apart (2004 ON 04): the totals are no marks
     (they showed '1 2', q2 had 0); a number with a word right after it ('= 3 mJ', '3 600') is text.
676. (theory 2002-06) 'Option M – Medical Physics' (the next option's heading) under a question's last row dropped
     (28 questions of paper 6); 'Al' / '(Al)' printed for A1 is the code; a word before a dotted leader keeps its own
     width (it took a dot's width per letter: 'energy', 'reduced' squeezed, 22 questions); 'max n' after '–' stays text.
(A7 known cosmetics, both fixed 2026-12-22 -> 693, 694.)
683. (A7 known, 2003 ON 06 q6) a '[4]' printed level with the page footer, right of it (y 795, footer at 800), was cut with the
     footer (question 4 of 8): visible_lines keeps a right-hand '[n]' line that starts above the content bottom (A-level).
684. (A7 known, 2003 ON 04 q4/q5, 2003 MJ 04 q6, 2004 MJ 04 q8, 2004 ON 06 q3/q5) numbered items of a part printed glued to
     its label: '(ii)1', '(i)2' - ms.py reads '(ii)1' as the roman label (the scheme was in the part above: (b)(ii) in
     (b)(i), or all of (b) in (b)); ms_layout: '(ii)1' -> label '(ii)' + item '1' in the text; '(ii)2' -> item '2' only
     (the same part: no second label). '3 (a)(i)' as one word is a letter + roman label for 2002-06 too (2004 ON 06 q3, q11).
685. (2004 ON 06 q3, found on the re-render) '3.1 × 10^19' garbled: the Symbol-font '×' (10 pt, 2 pt above its line) went
     with the superscripts' line: an operator 1-3.2 pt above an 11 pt word next to it sits on that line, at its size (<2007).
686. (A7 known, 2004 MJ 06 q4) '(any sensible suggestion (B1) with ... comment (B1) – max 4)': a bracketed note line ending
     'n)' is text - its '(B1)' no code (codes column), its '4)' no part total (it was dropped).
687. (2003 ON 06 q6, found on the round-84 picture) paper 6 2002-06: the next option's heading 'Option M / Medical Physics'
     at the top of its first page was a piece of the previous option's last question (17 questions, approved papers): a
     bold centred 'Option X' first line (+ the bold title under it) is above the content top (page_bounds).
688. (r84, 2003 ON 04: 'all 3 figures need to be redrawn with high precision') the paper's 7 figures are low-resolution
     pictures in Cambridge's PDF: drawn again as vector SVGs from measurements of the 300 dpi print (curves from their
     equations / read-off points), pipeline/alevel_redraw/make_2003ON04.py -> <figure id>.svg, used by save_figure in
     place of the picture ('redrawn': true). The figure's picture is printed as a column of tiles running past its crop
     (clipped away): every tile of that column is the figure's - no unit picture (they were pictures of the page's text).
     Other 9702 raster figures (2006 MJ 03 + 16 in 2011-2025) are sharp shaded drawings (gradients), kept as printed.
689. (r84, 2003 ON 04 q4) 'resistance 1.5 k\x00, as shown in Fig.': a zero-width Helvetica code 0 made the rest of the
     line glyph pictures (2002-06 now: a blank code); after a unit prefix k / M it is the ohm sign Cambridge's font
     could not print (their PDF shows 'k,'). The 2003 footer code '9702/4/O/N03' (6 pt, 2 pt inside the content
     bottom) was text in 4(b)(i): dropped (the content bottom unchanged - a footer bottom cut the pages' last answer
     spaces, 2003 MJ 04 q5 lost a work band: caught by the height diff).
690. (r84, 2003 ON 06 q6) 'Total 8' at 7 pt: our Total row took its size from the first word, a superscript '3'
     (A-level: the first word of 10 pt or more); the '[4]' level with the footer is inside its piece (the box grows).
     Kept as printed by Dhruv's choice: a '[n]' on its own line under the answer line (2002-2012, ~550 places).
691. (r85, 2003 ON 04 'figures tab image looks broken') the redrawn SVGs gave width="432.5pt": shown alone (the review
     page's Figures section, the site) 1 pt = 1.33 px - each figure enlarged and cut off at the right and bottom; our
     figures give unitless sizes (1 unit = 1 pt = the viewBox). The question page was right (it scales the picture).
     Check a new figure in the Figures section too, not only on the question page.
692. (r86, 2003 ON 04 Fig. 1.2 'arrow doesn't look like an arrow, the Earth doesn't look like it - redraw with maths,
     don't trace') a redraw of a 3D picture is built in 3D and projected: sphere + axis tilt read from the print (the
     equator ellipse's axis ratio), equator = the great circle normal to the axis (far half dashed), rotation arrows =
     circles of latitude round the axis with the head along the tangent, axis solid outside / dashed inside. Traced
     points copy the print's wobble.
     (r87: Dhruv still did not like it - 'replace ours with the original for this image': Fig. 1.2 stays the printed
     picture; the other 6 redraws of the paper are kept. A redraw that fails twice goes back to the print.)
693. (A7 known, 2004 MJ 03 1(e)(iii)) a page-top line with no mark before the next point's heading line (its mark on it:
     'Curved trend cannot score this mark. / Quality of results 1') ends the point above: it moves to that row
     (_alev03_pre, when the previous row's last point had its mark on its first line).
694. (A7 known, 2004 MJ 05 / 2005 MJ 05 / 2003 MJ 05 planning q2 'store source in lead lined box when not in use do not
     point ...') an indented list (10+ pt right of the text column's start; labels, codes, 'e.g.' and numbers are no line
     starts): a printed line is its own item unless it ends with ',' / a joining word, or it was full (the next line's
     first word would not fit) and the next line is no instruction ('use', 'do', 'store' ...). 'use' at a line end is a
     noun here, not a joining word.
677. (r82, 2003 MJ 03 / 2009 ON 31) '+' with a filled bar drawn under it is '±' (_al_plusbar, 9702 <= 2009); fitz's helv
     length drops what follows '±' ('±1' = width of '±', squeezed to a tiny '±1') and gives 'θ' a space's width ('Δθto'):
     widths are summed char by char (_hw; _alev03_pre's word-width pass too).
678. (r82, 2003 MJ 05 q2 'γ looks different', 2003 ON 03 'subscript weird', question side, store.py 9702 2002-06) a single
     Greek letter on a text line in 8.5-10 pt is the line's size and sans; an 8.5-9.6 pt 1-2 char token 1.5-4.5 pt under
     the word before it is a subscript (7.7 pt). Dotted grids (_gridN figures 2002-06) are drawn solid (r82 2004 ON 05
     'faint grid'). Needs run.py of the sessions (pass 3).
679. (r82, 2004 MJ 06 q7 'space after force on particle, equations odd', theory < 2007, _al06_eq) a stacked '=' column
     printed 25+ pt after its words moves 8 pt after them; a lone '(' / ')' 1.5-4.5 pt from its word closes up; a single
     Greek letter keeps 1 pt before the next word.
680. (r82, 2005 MJ 05 q2 'too much space after A B C D', _alev06_plan) the 2003-06 planning question (paper 5 q2): the
     text column moves to 8 pt after the widest code ('2  A1 ...': the question number before the code is skipped; the
     '[n]' marks keep their column - the first try moved '[2]' into the text: Marks 8 of 10, caught by ms_marksum). A code
     line's words grow 10 -> 11 pt from their own start, not the code's (2004 MJ 05: first lines 4 pt right of the rest).
681. (2004 ON 05 q2, found on the re-render) a point that starts a new printed page ('A3 Measurement of P ... 1') was
     joined into the row above (529 'a row with no label on a new page continues the row above'): its paper id '05' gave
     '0' for the '3'/'5' test, and codes A1-D were no item starts; now a code point with its own mark starts its own row
     (also 2003-05 q1 'Graph Plotting of points' / 'Line of best fit' rows of paper 3/5: 7 questions, each point one row).
682. (r82, 2006 MJ 05 1(d)(iii) 'this belongs to the previous cell') a unit with the same label on the same page, directly
     under the previous one, starting with a lower-case / reference word ('(d)(iii) gradient for m.') joins it.
