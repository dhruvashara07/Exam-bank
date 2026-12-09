# Topics, units and keywords (physics 0625 first)

Started 2026-12-08 (Dhruv). Read this before any topic or keyword work. Every chat that touches topics updates this
file (section 9 log + whatever changed) before it ends.

## 1. The syllabus versions of 0625 (checked online 2026-12-08)

Cambridge prints a new syllabus booklet every 1-3 years, but the **content** changed only twice in our range:

| Era | Exam years | Booklets we have (release `syllabus-0625`) | Content |
| --- | --- | --- | --- |
| E1 | 2002-2015 | 2011 only (yearly booklets; 2002-2010 and 2012-2015 not found online) | 5 sections, 'Core / Supplement' bullets |
| E2 | 2016-2022 | 2016-2018, 2019 (v3) + update, 2020-2021 (v2), 2022 (v1), 2016 changes outline | revised 2016: coursework paper withdrawn; capacitors / transistors and cathode rays / oscilloscope removed; momentum added. 2019-2022: wording only |
| E3 | 2023-2029 | 2023-2025 (v2) + update, 2026-2028 (v2) + update, 2029 (v1) | revised 2023: 6 units, numbered objectives; removed digital electronics, gas laws, measurement of temperature, barometers / manometers, thermal capacity; added absolute temperature, EM-spectrum communications, kWh, space physics. 2026 and 2029: same content (word diff checked) |

So there are 3 syllabus eras, and **E3 is the current one** (2023-2029). Our papers: E1 3892 questions, E2 5350,
E3 2730 (11972 questions, 25668 answerable parts).

Files: `syllabus/0625/sources.json` (where each PDF came from), `syllabus/0625/manifest.json` (stored copies),
`pipeline/syllabus_fetch.py` (`... 0625` in the Action 'Syllabus'; `... 0625 --get` downloads them to out/syllabus/0625).

## 2. The official names (levels confirmed by Dhruv 2026-12-08)

Cambridge's own levels in E3: **unit** 1-6, **topic** x.y, **subtopic** x.y.z (some topics have none), then numbered
learning objectives (Core / Supplement) under each. Full list: `syllabus/0625/taxonomy.json` (77 nodes, Cambridge's wording; FINAL). Tags use the finest level
(subtopic where one exists); filters can show unit, topic or subtopic.

1 Motion, forces and energy · 2 Thermal physics · 3 Waves · 4 Electricity and magnetism · 5 Nuclear physics ·
6 Space physics.

## 2b. Old syllabuses mapped onto the current list (checked 2026-12-08)
`syllabus/0625/eras.json`: every heading of the 2016-2022 booklet (59) and of the 2011 booklet (60) -> the current code
its content now sits under, or an old-syllabus code (E2-x.y / E1-x.y, section 3). `syllabus/0625/objectives_E3.json`: the 332 current learning objectives
(Core / Supplement) per subtopic - the reference when tagging. Found while checking: Cambridge's 2023 list of removals
is not complete. Single objectives went too (charging by induction is in 2016-2022 but not in 2023+), and 'gas laws'
removed means the pressure / temperature laws (pV = constant stays, 2.1.3). So off-syllabus is decided per part
against the objectives, not only by heading. T0 found 3 more objective-level removals, added as old codes (rule check R1):
E2-2.2.4 latent heat / specific latent heat, E2-1.1 micrometer screw gauge, E2-4.1 methods of magnetising /
demagnetising (11 removed codes now). Demo: topics/0625/demo.json (3 real questions).

## 3. One master list for every year (the key decision)

Every question of every year is tagged with codes from the **current (E3) list**, plus a few extra codes for content
that is not in E3 any more. Those keep their **official name and number from the old syllabus** (Dhruv 2026-12-08):
`E2-4.4 Digital electronics` (2016-2022 numbering), `E1-4.6 Cathode-ray oscilloscopes` (2002-2015 numbering); shown as
'Digital electronics - 2016-2022 syllabus 4.4'. Nothing is discarded: they are only filtered (`removed` in taxonomy.json: digital electronics, thermal capacity, gas laws, barometers,
measurement of temperature; capacitors / transistors and the oscilloscope before 2016). Each code knows the eras it is
valid in. So one tagging pass gives every view:
- **current syllabus** (default): every year's questions, but only parts whose codes are all valid in E3;
- **an old syllabus** (later, if wanted): filter by era E2 or E1 validity;
- **all**: everything, removed-topic parts marked 'not in the current syllabus'.

This is how Save My Exams / Revision Village work too: one current course, old past-paper questions sorted into it,
off-syllabus ones left out. We never delete a question: off-syllabus is a filter, not a removal.

## 4. Tag at the part, list the question

- Tags go on each **answerable part** (leaf: 3(b)(ii)), not only on the question: one question often spans 2-3 topics
  (e.g. a circuit part, then a power / energy cost part). The question gets the union of its parts.
- Each part: 1-3 codes, the first is the **main** one; a code is a subtopic where one exists, else the topic. The
  unit follows from the code.
- MCQ (papers 1 / 2): one part, one or two codes.
- **Topic page** (Dhruv 2026-12-08): a question appears under every topic one of its parts has, always as the **whole
  question exactly as printed** - no greying, no hiding, no reordering of parts (a part depends on the parts before
  it). Only the list order of questions is ours: questions whose main code (most marks) is this topic first, then
  newest first.
- **Worksheet from a topic** (later): whole question by default; option 'only matching parts' keeps the stem and the
  matched parts and renumbers nothing (Cambridge labels stay).
- **Current-syllabus filter**: a question shows when at least one part is in E3; its off-syllabus parts are marked
  'not in the current syllabus' and left out of marks totals / worksheets.

## 4b. Decisions (Dhruv, 2026-12-08, before the pilot)
- **Practical papers (5 / 6)**: each part gets its physics topic code(s) AND a **practical skills** code `PS.*`
  (DONE 2026-12-09: taxonomy.json `practical_skills`, 5 skills PS.1-PS.5 with 34 subskills PS.x.y in the syllabus'
  own words + 12 experimental contexts PS.C1-C12; per part `ps` 1-3 subskills, `ctx` 0-1 context). The PS
  list is built from the syllabus 'Practical assessment' section (experimental contexts + AO3 skills: measuring,
  planning, tables / graphs, analysis, evaluation / precautions), official wording, in taxonomy.json before the pilot.
  A theory-paper part that describes an experiment can carry a PS code too.
- **Core / Extended per part**: every part gets `level: core | extended` (extended = it needs a Supplement objective of
  the current syllabus). Off-syllabus parts take the level of their old syllabus objective.
- **Default view = current syllabus**; questions whose every part is off-syllabus are not shown there, a filter can show
  them. No advance decision needed beyond storing the tags (any view is a filter on the same tags).

## 5. Where the tags live (safe with the pipeline running in parallel)

- Tags are **not** written into bank/ (the pipeline rebuilds those files). They live in
  `topics/0625/<session>_<paper>.json` (e.g. `2024-MJ_41.json`):
  `{qid: {"<part path>": {"codes": [...], "ps": [...], "ctx": [...], "level": "core|extended", "kw": [...candidates], "by": "claude|dhruv", "conf": 0-1, "note": "..."}}}`
  (MCQ part path = question number). Tools: `pipeline/topics_extract.py` (compact text of a paper for tagging),
  `pipeline/topics_tags.py` (load a .tags line file -> json, check every leaf tagged / codes valid, stats; never
  overwrites `by: dhruv`), `pipeline/topics_review.py` (review page). The .tags working files stay in out/ (not stored). and are merged into the question
  documents at publish (MongoDB sync; schema 5 adds `topics` per node, STORE_DESIGN rule 10).
- A rebuild that changes a question's parts is caught: the merge reports parts with tags but no node (and nodes without
  tags) -> re-tag only those.

## 6. How the tagging is done

1. Confirm the list (section 2) with Dhruv. Freeze `taxonomy.json` (status FINAL).
2. Pilot: Claude tags ~4 papers of each era (all paper types: MCQ, theory, practical / ATP) from text + mark scheme,
   with a confidence per part. Dhruv reviews every pilot question on a review page (topic chips, accept / change).
   Every disagreement becomes a rule in `docs/TOPIC_RULES.md` (like ERROR_PATTERNS).
3. Batches by year, newest first (E3, then E2, then E1). Per batch: Claude tags, re-reads low-confidence parts, checks
   counts (every leaf tagged, codes valid, practical questions tagged by the physics they test, not 'practical').
   Dhruv's round per batch: all low-confidence parts + a random sample (like the paper rounds).
4. Duplicates (same question in two variants) share tags (stub `same_as`).
5. Dhruv's corrections always win (`by: dhruv`); Claude never overwrites them.

## 6b. Review page (topics track's own artifact)
https://claude.ai/artifact/Pxih5gDxfcj5h4VB1hnWR3 (Dhruv's own account; slug in `topics/0625/review.json`). Separate from
the paper review page (that one now serves the pipeline track's subject). Per part OK / Change (codes, level, PS, note);
a 'Rule checks' tab (`topics/0625/rule_checks_<batch>.json`) for tagging rules; a code list. Answers: `db_list` with the
slug, collections `<batch>` and `<batch>_rules`. Rebuild: `python3 pipeline/topics_review.py 0625 <batch> <papers>`, then
publish_files to the same slug (the db declaration stays).

## 7. Keywords (after topics)

Decision (Claude, Dhruv left it open): **topics first, keywords second**. During the topic pass Claude also writes
candidate keywords per part (method names, apparatus, laws / equations, named effects: 'ray diagram', 'half-life',
'principle of moments', 'terminal velocity', 'specific heat capacity experiment'), stored but not shown. After the
topic pass Claude merges them into one controlled list (synonyms joined, rare ones dropped); Dhruv reviews **the list
once**, then Claude applies it to every part on its own. Clicking a keyword lists every question that has it.
Why this order: topics are the backbone of filtering and must be right first; a keyword list built after reading every
question once is consistent, a list built question by question drifts.

## 8. Other subjects later

The same files per syllabus: `syllabus/<code>/sources.json` + taxonomy.json, `topics/<code>/`. Chemistry 0620 and
maths 0607 follow 0625 once the method is settled.

## 9. Log
- 2026-12-08: syllabi found and stored (12 PDFs; E1 only 2011). Taxonomy written. Dhruv: unit / topic / subtopic as
  Cambridge's levels (FINAL); a topic page shows whole questions as printed (no greying / reordering).
  Next: the pilot (section 6.2).
- 2026-12-08: era mapping (eras.json), current objectives (objectives_E3.json), removed codes (8), demo of 3 questions
  shown to Dhruv (filter current / 2016-2022 / all, topic picker).
- 2026-12-08: decisions 4b (practical skills codes, core / extended per part, current syllabus by default).
- 2026-12-08: removed content renamed from invented X codes to official old names / numbers (E2-4.4 ...).
- 2026-12-09 (T0): PS list built (syllabus 'Practical assessment', 2026-2028 booklet; 2016-2022 and 2011 skill lists
  checked: same skills, other words). Pilot T0 tagged: 12 papers, 174 questions, 384 parts - E3 2024-MJ 21/41/51/61,
  E2 2019-MJ 21/41/51/61, E1 2012-MJ 11/31/51/61 (MCQ, theory, practical, ATP each era). 36 parts low confidence
  (< 0.8). 3 objective-level removals found -> new old codes (2b). Rule checks R1-R4 for Dhruv. Review page published
  (6b). Found: 60% of E1 non-MCQ parts have EMPTY mark-scheme text in bank/ (4999 of 8308; E2 115, E3 16) - physics
  is frozen, so for E1 batches read the ms PDF text (`raw_store.py fetch`, pdftotext) when a part is unclear.
  Next: read Dhruv's T0 answers, write docs/TOPIC_RULES.md from them, then T1 (E3 batch by year).
