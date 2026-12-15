# Topic tagging - lessons (read before every topics batch)

Each batch adds what went wrong and the rule that prevents it. Rules Dhruv confirms move to docs/TOPIC_RULES.md.
Accuracy line per batch at the bottom.

## T0 (pilot, 12 papers, 384 parts) - 2026-12-09

1. **Level was my weak point, not topic.** First try: topic wrong on 9 parts, Core / Extended wrong on 35. Fix: tag the
   exact syllabus line (objective id), let the level follow from it. Never guess Core / Extended from the paper.
2. **Sufficiency:** list only the lines a candidate NEEDS. If Core knowledge answers it, it is Core, even on paper 4
   (e.g. 'wavelength falls in glass' = Core 3.1.7(b)). Exception: a Supplement line that names the exact task
   (sonar depth from echo time = 3.4.12) -> Extended. (Pending Dhruv: R7.)
3. **Content given in the question does not count** (formula, 'k = G', 'r = R / d') -> no Supplement line for it.
4. **Practical papers 5 / 6 are taken by everyone** -> Core unless the part needs a Supplement fact not given. Testing
   'proportional' is a skill (PS.4.5 + PS.C4), not 4.2.4.5. (Pending Dhruv: R6.)
5. **Read the mark-scheme points**, not just the question: 'liquids incompressible' gives a mark for repulsive forces
   = S6 (2.1.2.6) -> Extended. Pre-2016 bank MS text is often empty: use out/topics/0625/ms/*.txt.
6. **Look at the picture for every MCQ.** Text-only tagging missed what MCQs with diagrams asked (2012 Q8 handle = moments,
   Q4 newtons = weight, 2019 Q23 eclipse = EM speed).
7. **The nearest precise line beats the obvious one:** p.d. across a length of wire at constant current = 4.3.3.1, not
   only 4.2.4.3; compressibility = 2.1.1.1 'distinguishing properties'.
8. **A practical measurement skill is never off-syllabus.** Thermometer readings are PS.3.1 + PS.C7 even though
   'measurement of temperature' (E2-2.2.2) left the theory syllabus.
9. **Old-code tier = tier in the paper's own era syllabus** (demagnetisation: Core in 2002-2015, Supplement 2016-22).
10. **Check ids against the text, always.** objectives_E3.json had page headers read as objectives (numbers shifted
    in 7 subtopics); I used shifted ids from memory (echo 3.4.9 instead of 3.4.8). The verify sheet (objective text next
    to keywords) catches this - run it every batch.
11. Blind pass 2 found real errors in my pass (4.3.3.1, 2.1.1.1, 2.1.2.6, 1.8.1 resultant force) and I found errors in
    its (old code for thermometer readings, Supplement for practical parts). Two passes are worth it.

## T0 follow-up - 2026-12-14 (Dhruv)

12. **Level is a property of the paper, not of the part.** I spent effort judging Core / Extended per part from the
    syllabus (lessons 1-4 were about that). Dhruv: the paper decides it (paper 1 / 3 Core, 2 / 4 Extended, 5 / 6 both;
    2002-2015: 1 / 2 Core, 3 Extended). Checked in the official booklets -> paper_levels.json. Lessons 1-4 now only
    matter for choosing the right subtopic, not the level.
13. **Before designing a per-item judgement, ask whether a fixed fact already decides it** (paper structure, era,
    paper type) and check that fact in an official source first.

14. **Old vs current is a lookup, never a judgement.** I decided it per part from memory and from Cambridge's short
    change note, and was wrong (rectifier, thermometer sensitivity) and inconsistent (codes made up as I went, 'gas
    laws' code with no content). Now: the change register (docs/SYLLABUS_CHANGES_0625.md), built from every booklet,
    objective by objective, two blind passes. Cambridge's own change list is incomplete - always compare objectives.
15. **Tag old content with the paper's own syllabus id** (E1:... / E2:...), so it can be checked against that booklet.
16. **'Not written' is not 'removed'.** Before calling old content off-syllabus, ask: can a student of the
    current syllabus answer it? If yes it is current (Dhruv 2026-12-15); keep the list in changes/implied_current.json.
    Ask Dhruv in plain words with a real example question, never in register jargon.

Accuracy: T0 pass 1 vs pass 2 agree 319 / 384 (83%), +43 minor; Dhruv's random check: pending (T0b).
