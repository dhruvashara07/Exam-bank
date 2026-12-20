# Mark-scheme tables: types, rules and guidelines (portrait layout)

Status: rules APPROVED in principle by Dhruv (2026-11-03, answers in section 6); prototype built, samples sent, waiting for his look. Numbers come from a scan of every stored mark-scheme row
(2013 – 2026). Goal: one portrait table per mark scheme (like the question paper), column widths set by their content.

## 1. What tables exist (landscape era 2016 MJ – 2026 MJ: 9,007 rows; older years are already portrait)

| Type | What it looks like | Rows | Share |
|---|---|---|---|
| **T1 Standard** | Question \| Answer \| Marks (3 columns; some papers also draw a closing border) — theory and practical | ~8,390 | 93% |
| **T2 With guidance** | Question \| (MP label) \| Answer \| Marks \| Guidance (4–5 columns); practical papers 5/6 and a few theory papers | ~500 | 5.5% |
| **T3 Table inside the answer** | the Answer cell holds its own table, 6–18 columns (values, tick tables) | ~30 | 0.3% |
| **T4 Row with a picture** | a drawing / graph / logic gate in the answer | ~100 | 1.1% |
| **T5 Unusual** | dashed lines, white boxes, fraction bars, columns not detectable | ~130 | 1.4% |
| **T6 Old portrait era** | 2013 – 2016 FM mark schemes: already portrait, columns by position, mostly no vertical rules | ~2,900 rows | — |
| **T7 Multiple-choice key** | Papers 1 and 2: one letter per question (stored as `answer`, drawn by us) | — | — |
| **T8 Scans** | 2002 ON: page pictures | — | — |

## 2. How much space the columns really need (T1, all rows)

| Column | Content (widest line) | Printed width now |
|---|---|---|
| Question label ("3(b)(ii)") | typical 32 pt; 90% ≤ 36; 99% ≤ 43 | 58 – 64 pt |
| Marks ("B1", "C1 A1" stacked) | typical 14 pt; 90% ≤ 15 | 45 – 50 pt |
| Answer | wraps; 50% of rows fit in < 260 pt, 5% need > 580 pt | 610 – 625 pt |

So about 35 pt of the 523 pt page is wasted by the two narrow columns; the answer column gets that space back.

## 3. Rules for column widths (all types)
1. **Width follows content.** column width = widest line in that column + 12 pt padding (6 each side).
2. **Same widths for every row of one mark scheme** (one question, or one worksheet page) so it reads as ONE table.
   Widths are taken from the widest content of the whole mark scheme, not row by row.
3. **Defaults (T1):** question column 48 pt (widen to content + 12 if a label is longer, e.g. "10(b)(iii)"); marks column 34 pt;
   Answer = everything else (about 441 pt on a 523 pt page, was ~415).
4. **Header row** (only if we show one): at its own widths "Question" needs 54 pt and "Marks" 36 pt. Option: write "Q" / "Marks" or draw the header once at the top. (Question to Dhruv.)
5. **T2:** the label/marks columns follow rule 1. Remaining width is shared by Answer and Guidance in proportion to
   their demand (widest-line p90), each at least 120 pt so lines never become one word per line; an MP-label column
   ("MP1 variable chosen") = content + 12.
6. **T3 (table in the answer):** each inner column = widest cell + 8 pt; if the total is wider than the Answer column, shrink
   columns down to their longest single word; if still too wide → scale the row to fit (rule 12).

## 4. Rules for the content inside cells
1. Text keeps the printed font size (11 pt like the question paper) and style (bold, italic, underline, sub/superscript, colour).
2. Lines are re-wrapped at the column width. A line that runs to the right edge continues on the next; a short line is a hard break (lists stay lists).
3. Gaps inside a line are kept, so equations stay as printed ("P = 1.2 × 2.8 × 260 = 870 W").
4. Sub/superscripts stay glued to their word; underlines move with their words (split per line when the phrase wraps).
5. Bullets and "(a)", "(i)", "1." start a new paragraph with a hanging indent.
6. Blank lines between marking points stay; each mark ("B1") stays level with the first line of its marking point.
7. Right-aligned text ("Total: 7") stays right-aligned in the Answer column.
8. A row grows only as tall as its text needs; a row is not split across pages unless taller than a page.
9. Table borders keep their colour (black or the light grey of 2016/2025) and are redrawn for the new width.
10. **Row with a picture (T4):** picture keeps its own size (shrunk only if wider than the Answer column); text wraps around/above it. (Prototype still scales the whole row to 72% — to be fixed.)
11. Question label stays centred in its column, as printed.
12. **Fallback:** anything the rules cannot handle (T5, unknown marks) is scaled to fit the page and listed in the review with the reason. Target: under 3% of rows (prototype: 2.8%).

## 5. Checks (instead of the pixel check, which cannot compare a re-wrapped table)
- every word of the original row is present, same order; nothing past the right margin;
- marks total of the portrait row = marks total of the original;
- widths: no cell narrower than its longest word;
- spot-check pictures of ~10 rows per year, all fallback rows listed.

## 6. Dhruv's answers (2026-11-03, 13:2x IST)
1. Header row: **once at the top** of each mark scheme, short names ("Q", "Answer", "Marks", "Guidance").
2. Old portrait years (2013 – 2016 FM): **keep as printed**.
3. Rows with a picture: **natural size** (shrunk only if wider than the Answer column); text wraps; picture beside text -> scale fallback.

## 6b. Built and measured (prototype `pipeline/ms_portrait.py`, viewer `pipeline/ms_portrait_view.py`)
- Column widths per mark scheme from content (rule 3): question column 40 – 48 pt for 96% of questions (was 58 – 64), marks column 34 pt
  for nearly all (was 45 – 50); labels centred, marks right-aligned, header once at the top.
- All 9,007 landscape rows (2016 MJ – 2026 MJ): 8,778 (97.5%) re-wrapped; 229 (2.5%) scale to fit:
  100 unknown rules (dashed/white boxes), 57 drawn symbol in the row, 42 fraction bar, 18 table inside a cell, 8 picture with text beside it,
  4 other. Word check: 0 problems. Row height grows x1.00 (median), x1.26 (95%), x1.83 (max).

## 7. Plan
1. (done) Dhruv's answers. 2. (done) `ms_portrait.py` updated: widths by content, picture rows, header once. 3. Sample pictures sent; on approval store the portrait layout (`layout_p`) per row in `store.py build`; verify; year by year from 2016 MJ.

## 8. Our own consistent layout (Dhruv 2026-11-03/05) — `pipeline/ms_layout.py`, stored as `ms_p` per question
- Not a copy of the printed table: every year looks the same.
- Header: built by us, grey, once at the top: **Q | Answer | Marks** (| **Guidance** when the paper has that column).
  Printed names ("Question", "Expected answer", "Mark") are mapped; only their order is used.
- Frame: black left and right border on every row, a line under every row.
- Rows are first trimmed to their own table (empty page margins beside the printed table are dropped), then re-wrapped.
- Total: its own last row, "Total" right-aligned next to the Marks column, the number in the Marks column.
  If the mark scheme prints no total (2016 MJ 43), our Total row uses the question's marks.
- Cut: the mark-scheme row cut follows the real table edges left and right (ms.py), so nothing printed is lost.
- Ignored when recognising the table: the sliver of the grey header row above the first row on a page, white cell backgrounds.
- MCQ options that are separate drawings: the printed letter A–D is not part of the picture (the page shows the letter).

## 9. Rows the re-wrap cannot handle (Dhruv, round 13, 2026-11-05)
Fractions, inner tables, drawn symbols: the row is laid out cell by cell, but it must look like every other row.
- Font size stays the normal size of the mark scheme (never shrunk); the row grows taller instead.
- The answer cell is handled band by band (its sub-rows): sub-row lines run across Answer (and Marks where printed), never past the frame.
- An inner table is redrawn at the normal font size with narrower columns (each column at least as wide as its content).
- A text-only band that is too wide is re-wrapped into the Answer column.
- Only a band with a drawing/fraction that still cannot fit is shrunk (none left in 2016-2019).
- Rows keep the mark scheme's printed order (2017 ON 41 Q8: 8 Hydroelectric (a)(b)(c), 8 Tidal flow (a)(b)(c) ...); heading rows like
  "8  Hydroelectric" put the number in the Q column and the text in the Answer column.
- A formula printed in the question text beside a figure (2019 MJ 62 Q4 "The equation is: f = uv/(u+v)") is text, never part of the figure.

## 10. Horizontal responsiveness (Dhruv, rounds 15-16, 2026-11-06)
Our mark scheme is the original's landscape table made portrait ("responsive"): keep the original's alignment and design.
- A table or drawing inside an answer cell keeps its original alignment: centred stays centred, left stays left, right stays right.
- Inner tables keep their bottom edge; tables that fill the answer cell meet our column rules (no short lines).
- Side-by-side alternatives ("A | or | B") stay a table at the normal font size; text wraps inside the cells.
- Sub-row lines in the Marks column are kept where the original has them.
- A cell split by a page break is one cell (one Q label, no line across the Q column).

## 11. Figures printed side by side (Dhruv, round 17, 2026-11-06)
- If each figure can be cut out cleanly (its rectangle holds none of the neighbour's drawing or labels): one picture each.
- If not (labels or drawings reach into each other's rectangle): ONE picture of both, named after both ("Fig. 2.2 and Fig. 2.3").
  Nothing printed is ever blanked or removed from a picture.

## 12. Tick boxes (Dhruv, round 19)
A tick sits in the exact centre of its box (drawn as a real ✓, not a picture); the words that label the box start a small
space after it, on the box's middle line. `ms_layout._tidy_boxes`.

## 13. Guidance column (2026 May/June mark schemes; Dhruv, round 20)
Our table is Q | Answer | Marks | Guidance.
- **Column widths.** Q and Marks keep the same fixed widths as in every other year (Q just wide enough for the paper's longest
  label, Marks 40 pt). Answer and Guidance share the rest **in the printed proportion** (printed 306 : 306 -> ours 1 : 1,
  printed 386 : 227 -> ours 270 : 159). Same rule for every paper.
- **Normal font size always.** Text in every column is 11 pt; rows grow instead. An inner table is re-wrapped at normal size;
  if it does not fit the Answer column it may use the whole Answer cell with slimmer cell padding; it is never shrunk below.
- **One cell stays one cell.** A Guidance (or any) cell that spans several Answer sub-rows in the print stays one cell; the
  sub-row line is drawn only across the columns it crosses in the print.
- **Guidance lines up with its Answer line.** Each Guidance paragraph starts level with the Answer line it stood beside in
  the print (or lower, never overlapping the paragraph above).
- **Fractions, roots, brackets.** A fraction (numerator / bar / denominator) is one piece on its line, with room above and
  below; root signs, braces and bracket pieces move with the words they belong to; a tall brace beside a list is stretched
  to the re-wrapped list.
- **Pictures in the Guidance column.**
  1. Pictures printed touching side by side are ONE picture.
  2. A picture keeps its printed size; if wider than the Guidance column it is shrunk to fit, but never below 60 % (so it
     stays readable).
  3. A picture that would need more shrinking than that goes to its own full-width line under the row (below Answer, Marks
     and Guidance), at up to its printed size.
  4. Text printed under a picture follows it directly; nothing overlaps.
- **Ticks.** A tick or cross (dingbat font or colour emoji) is drawn as a real ✓ / ✗ / ✔ in its printed colour, centred where
  it was (rule 12 for tick boxes).

## 14. Old mark schemes without a table (2013 - 2016 FM; Dhruv 2026-11-09: our table, like every year)
- One row per part; labels in the Q column even when printed in a plain font; a bare number is a label only if it is the
  question's number ('92' is an answer). Labels printed together ('(iii)(iv)(v)', '(a)(i)(ii)', '(b)(c)') = one row with
  the combined label; parts joined by one brace ('(d)(i) ... } both B1 (ii)') = one row.
- Cambridge's slips: '(a)(ii)' followed by '(i)' meaning (b)(i) -> the next letter that exists in the question paper.
- The Q column grows when a combined label needs it.
- Marks column: codes bold, '[1]' plain; 'B1 [4]' closed up to fit; 'max.' above its code.
- Underlines, braces, fraction bars stay with their own part's row.
- Symbols drawn with re-encoded fonts ('R' drawn as '=', 'U' as '°') are read by their shape.
- (Round 21) Marks column of old layouts: no brackets ('[1]' -> '1'); a part total printed after the codes ('B1 + B1 [5]')
  is dropped (our Total row has it). Braces are redrawn clean, one per group, never past their own last line.

## 15. F/C column (old core Paper 2 mark schemes, 2003-2004)
Old 0625/02 mark schemes print F or C beside each mark: the grade the mark is aimed at. Dhruv 2026-11-11: not wanted,
remove it (clean.strip_tier_column redacts the letters; nothing else changes).

## 16. Mark schemes 2002-2012 (Dhruv, round 22, 2026-11-11; extended to 2012 in batch 3) - `ms_layout._old_rows` with `pre09`
Printed layout: Question | Scheme | (F/C target grade) | Marks codes | running part total (underlined, '[8]' at the end).
Practical 05 / 06: a numbered list '1.' with a '1' per marking point and 'TOTAL 15' under the question.
Ours: the usual table (Q | Answer | Marks, Total row) and:
- Marks column = the codes column. Its left edge is found per question from where the codes (B1 M1 C1 A1) are printed
  (not a fixed 0.82 of the width: in 2003 papers the codes sit at ~0.80). Codes are never left in the Answer column.
- Part totals are NOT shown: a bare number / '[n]' / '(n)' in the marks area of a question that has codes, the
  totals column right of plain '1' marks (2004 ON 03), a part maximum 'M2'/'M3' right of the codes, and the
  underline that ends a part. 'TOTAL n' and the '1.' heading of a practical question go (our Total row has it).
- No F/C (target grade) column (rule 15). Removed by painting it white + `<pdf>.hide.json` (NOT redaction: it moved
  the next word on the line).
- Side notes right of the codes ('mark alongside diagram') and their braces go; braces inside the answer stay.
- Old table rules, rules under no text and column-rule stubs at a page end go; ours is drawn.
- 'B1+B1' beside a brace goes to Marks; 'B1,' loses its comma.
- One-word labels '10(a)' are labels. A mark-scheme part that the paper does not split is kept (1(a)(i) in the MS,
  1(a) in the paper): the 2013 'missing letter' fix is not used before 2009.
- Cambridge's numbering slips are mapped by hand in `ms.MS_RELABEL` (2003 ON 03 q11: MS a, b, c(i), c(ii) =
  paper a(i), a(ii), b(i), b(ii)).
- 2002 ON mark schemes are scans: shown as page pictures; 2002 ON paper 1 has no mark scheme (no MCQ answers).

## 17. Rows by meaning (old papers 2002-2012; Dhruv round 24)
Every mark-scheme row carries the label of the paper part it marks, worked out by reading the question and the
answer (subject knowledge), not by the printed label alone: a printed '(a)–(e)', '1' or '(b)' that covers several
parts is split into the parts' own rows where the lines can be told apart; one line that marks two parts
('correct e1 3.1 and correct e2 2.4') is split; a mark that really covers several parts keeps a combined label
('2(a)(i)(ii)', '4(b)–(g)', '1(b)(i)–(iii)'). A general note for the whole question keeps the bare number.
Mark codes on one line ('B1 + B1') are stacked. Data: pipeline/ms_map.json; check: ms_align.py list.


## 18. Order and spacing (old papers; Dhruv round 25)
Rows follow the question's part order, whatever order the mark scheme prints them in. A row's label is the part
where its marks are earned. Same label on consecutive rows: label shown once, the line between rows kept.
Inside a row no blank lines (double spacing closed), side notes beside their line, codes stacked without a gap.
Separate parts only when the marks can be separated; one mark for two parts keeps a combined label.

## 19. Order down to the sub-parts (old papers; round 26)
Rows follow the question paper's part order all the way down, not only by letter: a mark scheme that
prints (ii) before (i), or the table headings before the readings, is put back into the paper's order
(`ms_layout`, pre-2013). A combined label ('4(b)(i)(iii)') takes the place of its first part.

## 20. When the marks cannot be separated: Cambridge's grouping, our layout (Dhruv, round 26)
"If separation is hard, do it like the original mark scheme, but with our proper table layout."
Splitting by meaning (rule 17) is only for lines that each clearly mark ONE part. When a printed group mixes
parts so that a line would need a combined label across letters ('2(b)(c)', '4(e)(h)', '4(d)(h)') or a guess
(trace marks, table marks that cover the readings AND their repeats, 'Both sets of temperatures'), keep the
printed group: its label ('4(a)–(f)', '2(b)–(d)', '1(a)(b)(c)'; Cambridge's slips like '(i)–(n)' still corrected
to the paper's parts), its lines in the printed order. Our layout still applies inside it:
- every marking point is its own row with its own mark (the Q cell merged over them, label shown once);
- a heading without a mark ('Table:', 'trace:', 'Graph:') sits in the row of the first marked line under it -
  never a row of its own, never an empty Marks cell;
- no blank lines, no stray brackets or underscores.
Where the printed group leaves a part's block total without a row of its own (2011 ON 51 q4: '(g) ... [3]' is
the table of (g)-(k), printed under '(h)–(j)'), the map starts with `["@original", ""]`: ms_align then does not
ask for that part's row.
Questions done this way: 2005 MJ 05 q4, 2009 ON 05 q2, 2011 MJ 52 q1, 2011 ON 51 q4, 2011 ON 52 q4, 2012 ON 51 q2.

## 21. One mark over several parts: the Marks cell merged (Dhruv, round 26, 2011 MJ 31 q5)
Cambridge's brace with 'all 3  B1' beside the middle part means ONE mark for the three parts together. Our table:
the parts keep their own Q cells and rows, the Marks cell is ONE cell over those rows with the mark in it; the
brace and the words 'all 3' go (`ms_layout._mark_spans`, pre-2013).

## 22. Four values in two printed lines (Dhruv, round 26, 2010 MJ 61 q1)
'l = 29 (mm) and l = 31 (mm)' / 'eA = 14 and eB = 15' answer (a)(i), (a)(iii) and (a)(ii), (a)(iv): each value is
its own row, in the paper's order (i)-(iv), the joining 'and' dropped (map entry with a split word). The pair's
mark goes with its second value.

## 23. Block totals in the question data (Dhruv, round 26, 2011 ON 53 q1)
An old paper prints one bracket after the last sub-part for the whole block ('(a)(i) ... (iv) ... [3]'). The 3 marks
belong to (a), not to (a)(iv): when every sub-part but the last has no mark, the marks are stored on the part
(`extract.block_marks`, pre-2013). The question still looks exactly like the paper; the totals do not change.

## 24. Maths 0607 mark schemes (Dhruv, M0 pilot 2026-11-13)
- Our table is **Q | Answer | Marks | Partial Marks** (the printed 4th column 'Partial Marks': M1 for ..., B1 for ...).
- **Answer and Partial Marks have the same width** (Dhruv: "make answer and partial mark same width ... so it looks
  balanced"); Q and Marks keep the fixed widths of every other year. Code: `ms_portrait.EQUAL_FLEX` (set for maths).
- 2014 schemes print the same 4 columns as a ruled table with no header: our header and our full label per row
  (`ms_layout._maths_ruled`). Still open (PROGRESS): rows with fractions / column vectors / long notes.
- A 2014 ruled table narrower than the cut (2014 ON 51-53) is the same table: its outer borders are no column rules (pattern 347);
  an unlabelled 'Communication in ...' row is a paper communication mark, never part of the question above it.
- (ML) A row holds every picture printed under its label (2014-2016 column layout too, pattern 361); labels stacked beside one
  graph are ONE row (362); a part printed with no label under the row above gets its own row when the marks say so (360).
- Communication marks of investigation papers are paper marks (store paper.json `communication`), never a part's row.

## 25. One font (Dhruv, round 27)
- Question and mark scheme use the same font family (the paper's own: serif for 2014-2024 maths, sans for 2025+), one
  size (11 pt) for all normal text in every column - header, Q labels, answers, marks, partial marks; bold / italic only
  where the paper prints them (codes B1/M1 bold). Superscripts / subscripts / fraction parts keep their printed ratio.
- 'NOT TO SCALE' always belongs to its diagram picture.

## 26. Re-flow long answers (round 27)
- A paragraph the paper printed over several lines in a wider column is re-flowed as one in our Answer / Partial Marks
  column (words keep their font and size; only line breaks change). Lines with fractions, vectors or pictures keep their
  printed lines.

## 27. Spacing and fonts (round 28, Dhruv)
- A line with a fraction (or any stacked maths) has free space above and below it like its surroundings (3 pt more than
  a normal line gap); a row has at least 4 pt above its highest ink. The other text of that line stays at the fraction's
  middle, as printed, in every column.
- Every word we make (Q labels, header, Total) has its real width in the font that draws it - never a guessed width
  (text is stretched to its width). Q labels normal weight; header and Total bold; one family (the paper's: Times).
- A cell picture never cuts through ink and never takes text that is not on its own lines.
- Rows grow in step: when a long answer wraps in our narrower column, every column below that line moves with it, so
  marks and partial marks stay beside their answer line.
- A cell with a drawing (graph, Venn diagram, sketch, shaded table, ruled table) is its printed picture; text lines of the
  cell outside the drawing stay our text. A broken text layer: the whole cell is the picture.
- A row includes everything printed for it: drawings below its last text line and numerators / labels / table bands
  printed above its label line.

## 28. Answer wider than Partial Marks (Dhruv, round 29 - replaces the equal widths of rule 24)
- Answer : Partial Marks = 60 : 40 of the width left by Q and Marks (`ms_maths.ANSWER_SHARE`).
- A table in a cell is its own lines, shading and text placed as ONE rigid block (never wrapped; scaled down only if
  wider than the Answer column) - never a picture. Pictures only for graphs, sketches, Venn diagrams, pasted images.
- No drawing in the Marks column (a printed total underline there is dropped). A cell picture never includes the
  table's own row rule; a pasted screenshot's light grey bands (lighter than 230) are paper.

## 29. Pictures and tables in cells (round 30)
- Pasted picture: paper = white (> 252), a uniform light band, a smooth light area, or the light tone reaching its
  edges. Grids (246-252), pale curves and inner shading stay.
- A table's block also holds its rotated row labels and unruled rows printed right against it (same width).
- Root signs of any size, fraction bars and brackets are text furniture, never a reason to make a cell a picture.
- A heading over a graph is our text; the picture starts under it (never both).

## 30. Similar, not exact (Dhruv, round 30)
- Our mark scheme follows these rules, not the printed line breaks: take extra height when needed; a whole step may
  start on a new line; text is never shrunk to fit (a piece wider than the column wraps between its parts; only a
  table or a single unbreakable formula may scale, never below 60 %).
- Graphs drawn as lines are redrawn by us (sharp, curves darker, light grey grid); pasted screenshots get more contrast.

## 31. Guidance column (Dhruv, M1 2026-11-16)
- 2026 MJ onwards prints Q | Answer | Marks | Partial Marks | Guidance: we show the same 5 columns, Answer : Partial
  Marks : Guidance = 40 : 30 : 30 of the room left by Q and Marks. Rows without a Guidance cell leave it empty.
- A note printed across the table (merged row or a band inside a row) is one full-width cell, never split.

## 32. Similar but proper (Dhruv, round 32)
- A table inside a cell is redrawn clean: one grid of column / row lines, no double edges, no steps where a shaded
  cell meets a rule, shading fills whole cells, an outer edge the print left out is drawn.
- Sub-row lines inside a row are drawn (each answer line beside its mark); a long step with fractions re-flows like
  text ('+ 7.5 oe' joins the line above when it fits).

## 33. Screenshot graphs (Dhruv, round 32)
A graph the MS prints as a calculator screenshot is drawn again from the question's function in the same window:
black and white, light grey grid, axes with the question's labelled ticks, the function(s) in a box top right
(second curve dashed). Data in pipeline/ms_graphs.py SPECS (question id + MS row label).

## 34. Paper 5/6 tasks (Dhruv, round 32)
A task (investigation, modelling) is one record: the intro page as the stem (heading, time advice, picture), then
every printed question with its printed number; one mark scheme with the header once, the section note once and
one Total for the task. Built by pipeline/tasks.py after every store build / ms_rebuild --write.

## 35. M2 additions (2026-11-19)
- Every maths MS ends with our Total row, 5-column (Guidance) schemes too (rule 8).
- One formula wider than its column is scaled to fit (>= 60 %), never clipped; a new marking point (B1 / M1 / FT / If / OR)
  always starts its own line in a re-flow.
- The scheme's text size is the paper's normal MS size (a question that is mostly a small table is not blown up).
- A table in a cell stays one table even when its rows are only cell fills or it touches the cell's left border; a line
  running on past the table's width is text under it, not a table row.
- A sub-row rule is never drawn through a word.

## 36. Round 34 additions (2026-11-22)
- A row rule of a table is pieces that touch; separate boxes in a row ('2 x 5 x [2] x [5]') are never a table row, and no
  outer edge is drawn for a group without a real row rule across it.
- A table shaded in strips: only the whole cell's edges are row lines; column-rule stubs at its ends belong to the rule;
  the right outer edge and the header row's outer edges are drawn like the left.
- Vector brackets (column vectors) made of printed pieces get extenders where the pieces are further apart than a glyph.
- ms_graphs.SPECS: 'tree' specs redraw a completed probability tree (lines + text like the question's); graph specs take
  'xlab' (axis letter) and 'xlow' (numbers under the window).

## 37. RD2 additions (2026-11-24)
- Every blurry or faint MS picture is drawn again (ms_graphs.SPECS): tables as real tables (answers bold, given values grey as
  printed, merged headings), shapes and dots on their own grid / dotty paper, pie charts with the right angles, Venns with the
  numbers in their regions, mapping diagrams, data points (crosses or dots, a smooth curve only where the MS draws one),
  graphs from the question's function on the question's axes. Nothing may spill out of its cell or overlap; text widths are real.
- A text line under a screenshot is never swallowed by the redraw: only the pasted image is replaced.
- What cannot be redrawn reliably goes into ms_graphs.KEPT with the reason, and to Dhruv as a decision.

## Chemistry 0620 (2026-11-26, round 41)
- ONE standard column proportion for every chemistry mark scheme (Dhruv 'no standard proportion'): 3 columns
  Q 47 | Answer 436 | Marks 40; 4 columns (Guidance printed: 2013-2015, 2026) Q 47 | Answer 218 | Marks 40 | Guidance 218.
  A long label or a wide mark may add a few pt; slivers at the table edge stay slivers. Old 2002-2012 text MS: 47 | 436 | 40.
- A drawn formula (atoms as outlines / tiny images / text + bonds) in a cell is ONE vector picture; every other word is text.
- The empty band under a row's content is not kept; text is never shrunk (pictures on their own lines move with the re-wrap).
- Faint pasted pictures are redrawn by hand as clean vector SVG (pipeline/chem_redraw/).

## Chemistry: lines wider than the Answer column (C1, ERROR_PATTERNS 319)
A line of the Answer cell never runs into the Marks / Guidance column: rows kept by the cell / table fallback (and a line the
re-wrap could not break) are passed through ms_layout._wrap_overrun - the words past the column start a new line under it and
the Answer column below moves down (Marks and Guidance stay). A row's drawn structure under its last text line belongs to the
row (317).
- (C1 round 45) An empty Marks cell takes the question paper's marks for that part (320). A Guidance note stays level with the
  Answer line it was printed beside, also after the Answer column re-wraps (321).
- (Chemistry, round 50) Structure pictures in the Answer cell are left-aligned at the text margin, even when printed centred (ERROR_PATTERNS 367).

## Chemistry old text layout (C5, 2012-2014; ERROR_PATTERNS 434)
- An empty Marks cell takes the question paper's [n] (rule 320) in the old layout too - never pushing the sum past the question
  total (a printed '[5]' for several parts stays as printed).
- Numbers that end an answer line ('9th', '1, 2, 4, 5, 6, 7', 'rate of reaction (1)') are answer text; 'max 2 [2]' shows 'max 2';
  a '[1]' glued to its word is split off as the mark.
- Straight rules are never braces; a page-header edge above a row is dropped; arrows in the symbol font (419).
- Cambridge label slips (letters one behind the paper, a part inside another, an unlabelled table row) go into ms_map.json.
- (9702 A4, 517 / 522 / 523) 2010-2016 portrait mark schemes: a printed ruled table inside the answer stays a table (rigid, scaled
  into our Answer column, pieces over a page break lined up; a last column of marks only -> our Marks column); unruled lists are
  re-flowed (hanging indent after 'M' / '7', marks beside the line end, underlines follow their words); an overwide formula line
  with stacked fractions is scaled, never wrapped.
- (9702 r70, 527-530) 2010-2016 portrait: a printed planning table is converted to OUR rows (answer + guidance below, codes ->
  marks 1 each, no printed grid); the practical limitations table IS the cell (outer border = our cell edges); no row divider
  at a printed page break; list marks beside the item's first line.
- 9702 2010-2016 papers 3 / 5 (r71, 531-552): like 2017-19 - one marking point per sub-row (paragraph gap / heading /
  hanging item / second mark), mark beside the point's first line; never cut inside a ruled table (also cell-by-cell and
  one-column), a fraction, an unruled column table, an 'or' line or Guidance under its answer; limitations table = whole
  cell at full font, cells re-wrapped; values table small, our lines; planning uncertainties under their part.
- 9702 2010-2016 papers 3 / 5 (r72, 555-562): REFLOW to the whole Answer cell - a printed line that was full (or ends
  mid-clause) continues on the line above; new items / headings / sentences / '=' lines keep their own line. Extra lines
  instead of squeezing: no formula is ever scaled - wide formulas and column stacks flow onto more lines (blocks whole, a
  break only before a top-level '='); words glued or joined by an operator never part; 10 pt lines at 11 pt; empty bands
  inside a cell closed; tall brackets drawn whole; Verdana 'I' in serif; Greek letters clear of the next word.
- 9702 r73 (563): a bar whose words just above cover < 60 % of it is a fraction bar, not their underline; a small line joined
  onto the line above is never placed again. THE target for every 9702 MS: docs/ALEVEL_PLAN.md section 8 (our layout, their data).
- 9702 A5a (574-598): symbols re-encoded as letters ('Y' <=, '[' >=, 'R' =, '#' <=, U+0336 minus) are written as the symbol;
  formulas are never torn by gap closers (a fraction bar over / under = a formula); root strokes are drawings, not braces;
  every 2012-16 practical / planning Marks column must add up to the question (checked by script with every render pass).
- 9702 r74 (600-604): no stray heading ('Section B') in a row; a table's edges only where its own table is (no top edge in the
  row above, no doubled border, a bottom edge over a note under it); Greek letters at the line size with their scripts clear;
  a tiny stacked 1/2 -> '½'; |b| bars as characters.
- 9702 A5b (605-626, 2010-11): limitations heads '(4)' / '[4]' read as 4 max (never a part-total column); every label form of the
  table ('(f)(i),(ii)', '(i) Problems', none printed -> MS_SPLIT) gives ONE row; marks on a point's FIRST line in 2010-11 (2012-14
  at its end); planning '[E3]' = U3; small values tables keep their rules; tight planning rows by word middles; '|x|' bars as '|'.
- 9702 r75 (627-631): Marks-column codes at our font's width; '½' 1.3x (all years, one size per cell); small values tables one line per cell; notes under limitations tables 11 pt one line under the table; an empty table tail dropped.
- 9702 A6 (634-651, 2007-09): the 2010-16 portrait rules run from 2007 (papers 3 / 5 by code without its leading 0); skill /
  planning headings at the number column are laid at the answer's left; a label repeats per marking point (no relabel); papers
  3 / 5 have no codes column; limitations heads '[4]' / '(max 4 marks)' / 'Max 4 | Max 4' / a printed '[8]' give ONE 8; code +
  subscript cells ('Cs ...') hang; '(i) & (ii)' tables are one row; 'Question N' and 'Summary of shorthand notation' go.
- 9702 chat 11 (666-670): question tables printed as 'Fig.' are text tables (drawn '±' read, mark boxes no rules); '½' 1.3x in all years (r80, scripts too r81 672); a note-gap close never crosses a table column rule; a heading line moved left takes its superscripts, only its last token can be its mark.
- 9702 A7 (673-676, 2002-06): practical tests 2003-06 on the 2007-16 rules + their print forms (labels on the first line,
  '3/2/1/0' = 3, no 'marks in total' row, theta / glyph pictures as text, Times widths ours, lists without full stops
  never joined, double-spaced schemes cut at marks); theory: '[n]' part totals beside '1' marks are no marks, the next
  'Option' heading dropped, leader words at their own width.
