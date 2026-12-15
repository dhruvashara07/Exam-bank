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

## 1b. Old vs current = the change register (Dhruv 2026-12-14: "not something to guess")
`docs/SYLLABUS_CHANGES_0625.md` + `syllabus/0625/change_register.json`: every objective of 2011 (E1), 2016-2022 (E2) and
2023-2029 (E3, current) with the years it was in the syllabus and what was removed / added in 2016 and 2023
(objective-level, two independent mappings per step, every difference settled; inputs in `syllabus/0625/changes/`).
**Tagging rule:** current content -> current objective id; content that is not (or only partly) current -> its own
old objective id from the paper's era list (`E1:...` for 2002-2015 papers, `E2:...` for 2016-2022). The loader
accepts only old ids the register lists as removed / partly removed, and groups them (`taxonomy.json` 'removed',
regenerated from the register: 14 groups). **Implied = current** (Dhruv 2026-12-15): an old objective that the current syllabus no longer writes but still implies (a current student can answer it, e.g. 'state Hooke's law', 'mass resists change in motion', diode as rectifier, speed of sound in solids) counts as current and is tagged with the current ids; list with reasons: `syllabus/0625/changes/implied_current.json` (17 items). A part that also needs truly removed content (e.g. a transistor in the circuit) stays old. 2002-2010 and 2012-2015 booklets are not yet verified (asked Dhruv for them).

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

## 4c. Decisions (Dhruv, 2026-12-15: why current / old, and how deep the filter goes)
- **Why we mark current / old:** so a student never has to guess whether a question is in their syllabus. Decided **by
  content, not by year** (Dhruv chose it over "strictly 2023+"): a question from any year whose content is in today's
  syllabus is current; removed content is marked; added content simply has no old questions. Most topics are the same
  since 2011 and are good to go. (Physics & Maths Tutor's current-syllabus topic questions also use pre-2023 papers.)
- **Implied = current** (1b): a current student can answer it -> current.
- **Topics with big changes** (tell Dhruv, decide how to show them on the website): 2.2 Thermal properties
  (thermometers, thermal capacity, latent heat removed 2023), digital electronics / logic gates (removed 2023;
  transistors, capacitors 2016), 1.8 Pressure (barometer / manometer removed), 4.1 Magnetism (magnetising methods
  removed), 6 Space physics (new 2023: only 2023+ questions), 2.3 Thermal energy transfer (about 5 objectives added 2023).
- **For now we only label** (current / not in the current syllabus) - nothing is hidden or deleted. Hiding is a website
  matter for later: Dhruv wants a "current only" filter / button / card on the website. Not part of the tagging work.
- **Mixed questions:** under every topic they test, whole question, main topic first (as section 4).
- **Filter depth: unit -> topic, then subtopic where Cambridge has one** (Claude's call 2026-12-15 after a test; Dhruv
  asked "do we need subtopic?"). Test on the 384 pilot parts: two blind passes agree on the topic 362 / 383 and on the
  subtopic 356 / 383, so subtopic costs almost no accuracy. 11 topics have no subtopic (1.1-1.4, 1.6, 1.8, 3.1, 3.3,
  3.4, 4.1, 4.4): already narrow, the topic says what kind of question it is. The other 13 mix very different question
  types (3.2 Light = mirrors / refraction / lenses / dispersion; 4.5 = induction / generator / motor / transformer;
  2.3 = conduction / convection / radiation; 1.7 = energy stores / work / energy resources / power), so they get a
  second, optional subtopic filter. Tags already carry the subtopic: no extra work. Dhruv can still say "topic only".
- **Dhruv does not check topic codes.** His check = a page per topic with question pictures ("which one does not
  belong?"), plus a student "wrong topic?" button on the website later.

## 5. Where the tags live (safe with the pipeline running in parallel)

- Tags are **not** written into bank/ (the pipeline rebuilds those files). They live in
  `topics/0625/<session>_<paper>.json` (e.g. `2024-MJ_41.json`):
  `{qid: {"<part path>": {"obj": [objective ids, main first], "codes": [derived], "ps": [...], "ctx": [...], "level": "core|extended", "kw": [...candidates], "by": "claude|dhruv", "conf": 0-1, "note": "..."}}}`
  (MCQ part path = question number). Tools: `pipeline/topics_extract.py` (compact text of a paper for tagging),
  `pipeline/topics_tags.py` (load a .tags line file -> json, check every leaf tagged / codes valid, stats; never
  overwrites `by: dhruv`), `pipeline/topics_review.py` (review page). The .tags working files stay in out/ (not stored). and are merged into the question
  documents at publish (MongoDB sync; schema 5 adds `topics` per node, STORE_DESIGN rule 10).
- A rebuild that changes a question's parts is caught: the merge reports parts with tags but no node (and nodes without
  tags) -> re-tag only those.

## 6. How the tagging is done (method v2, Dhruv 2026-12-09: "you check only 10-20 items per batch")

Per batch (lessons in `docs/TOPIC_LESSONS.md` - read before every batch; rules in `docs/TOPIC_RULES.md`):
1. Inputs: `raw_store.py fetch 0625/<session>/<paper>` (qp + ms), then `topics_extract.py` (text + bank MS),
   `topics_pics.py` (picture of every question from the PDF + ms PDF as text: the bank MS is EMPTY for ~60% of
   pre-2016 parts) and `out/topics/0625/objectives_list.txt` (every objective with its id; `topics_tags.py 0625 objlist`).
2. **Level comes from the paper, never from the part** (Dhruv 2026-12-14): `syllabus/0625/paper_levels.json`
   (official booklets): 2016+ papers 1 / 3 Core, 2 / 4 Extended; 2002-2015 papers 1 / 2 Core, 3 Extended; papers 5 / 6
   'both' (sat by all). `topics_tags.py` sets it on load. What is tagged per part: unit / topic / subtopic (main
   first), current vs old (old code), practical skills on papers 5 / 6, keywords. Objective ids (`<subtopic>.<printed
   number>`, e.g. 4.3.3.1) may still be used - they make the subtopic choice precise - but subtopic codes alone are fine.
   Format v2 in `topics_tags.py`.
3. **Two independent passes**: Claude (pass 1) and a blind subagent (pass 2, brief `topics/0625/passes/BRIEF_pass2.md`,
   one agent per era, it sees pictures of every MCQ / figure part). `topics_compare.py` lists DIFF / MINOR parts;
   Claude settles each against the syllabus wording + mark scheme and logs it in `topics/0625/passes/<batch>_resolutions.tsv`.
4. Check: the verify sheet (every part's main objective text next to its keywords) is read once - it catches wrong ids.
5. Still unclear -> examiner report / web, then only what stays unclear goes to Dhruv.
6. Dhruv's round = a **check page**, not every part: rule questions (one answer fixes many parts), the parts Claude
   could not settle, and ~10 random parts (accuracy estimate). Fewer random checks as accuracy holds.
7. Dhruv's corrections always win (`by: dhruv`); duplicates share tags (`same_as`).

## 6b. Check page (topics track's own artifact)
https://claude.ai/artifact/Pxih5gDxfcj5h4VB1hnWR3 (Dhruv's own account; slug in `topics/0625/review.json`). Separate from
the paper review page. Built from a spec `topics/0625/review_<batch>.json` by `pipeline/topics_review.py` (question
picture + Claude's tag in words + one-tap options), then publish_files to the same slug (the db declaration stays).
Answers: `db_list` slug, collection = spec batch (doc id = item id: {choice, note}).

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
  (That first page asked Dhruv to review all 384 parts - too many; he did not finish it. Superseded by v2 below.)
- 2026-12-09 (T0 restart, method v2 - section 6): objective-level tags, pictures, blind pass 2, compare. Found and fixed
  page-break artefacts in objectives_E3.json (page headers read as objectives -> numbers shifted in 7 subtopics; ids now
  = printed numbers). Passes agreed on 319 / 384 parts outright, 43 minor (order / extra line), 22 differences - all
  settled (topics/0625/passes/). vs the first try: topic changed on 9 parts, Core / Extended on 35 (level was the weak
  point). Final tags: topics/0625/<session>_<paper>.json; v1 kept in topics/0625/archive_T0v1/. Coursebook (3rd ed.,
  Dhruv's scan) OCR'd: 287 glossary terms + index -> syllabus/0625/coursebook_vocab.json (terms only, for keywords).
  Check page T0b: 5 rule questions, 2 unclear parts, 10 random parts.
- 2026-12-14 (later): Dhruv: old vs current must come from the syllabus changes, organised, no guessing. Built the change
  register (1b): booklets word-compared inside eras (2016-2022 one content, 2023-2029 one content); objectives parsed
  (2011: 234, 2016-22: 289, current: 324); 4 blind mappings (2011->2016 and 2016->2023, both directions, two agents
  each): agreed on 98% of old->new lines; 10 differences settled (changes/resolve.py). Result: 8 objectives removed in
  2016, 25 removed + 13 partly removed in 2023. Findings vs the old hand-made list: 'gas laws' (Cambridge's 2023
  note) removes NO objective of 2011 / 2016-22 (all gas objectives are in 2.1.3) -> code E2-2.1.4 dropped; extra
  2023 removals Cambridge does not list: micrometer, latent heat, magnetising / demagnetising, charging by induction,
  thermometer sensitivity, light-sensitive / temperature alarm circuits, diode as rectifier, inertia ('mass resists
  change in motion'), energy dissipation. T0 tags re-pointed to register ids (20 parts); 2019 Q34 (rectifier) and
  2012 P31 6(b) (thermometer sensitivity) are now off-syllabus. Check page cut to 11 items.
- 2026-12-14: Dhruv: Core / Extended is fixed by paper number per year - check the official paper list, not the
  syllabus, per part. Verified from the booklets (2011, 2016-18, 2020-21, 2023-25, 2026-28) + 2005 P1 cover ->
  syllabus/0625/paper_levels.json; practical 5 / 6 = both (Dhruv). Pilot levels reset from it (no re-tagging). Check
  page T0b cut to 14 items (level questions R6, R7, U1 removed). Next: read T0b answers, write TOPIC_RULES.md, then T1
  (include papers 1 and 3: the pilot had only one Core paper).
- 2026-12-15: Dhruv rule 'implied = current' (TOPICS_PLAN 1b). Register rebuilt (14 removed groups; 2016 partial
  losses now grouped under their 2002-2015 section). Re-pointed 2019-MJ/21 Q34 (diode rectifier -> current) and
  2012-MJ/31 Q11(b)(c) (main = transistor switching, removed 2016). All 12 pilot papers: 0 problems.
