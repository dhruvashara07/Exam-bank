# Blind second tagging pass - 0625 IGCSE Physics (topics track, pilot T0)

You tag exam question parts with the syllabus objectives they test. Work independently: do NOT open anything under
topics/ or out/topics/0625/pass1/ or any *.tags file except the ones you write. Never edit bank/, pipeline/ or docs/.

Inputs (repo /home/claude/exam-bank):
- out/topics/0625/objectives_list.txt - every current-syllabus objective with its id (<subtopic>.<number>, [C] Core /
  [S] Supplement), the old codes for content no longer in the syllabus, and the practical-skill codes (PS.x.y, PS.Cn).
  Read it fully first.
- out/topics/0625/<session>_<paper>.txt - question text, part text and (often) mark scheme text, one leaf per '- path'.
- out/topics/0625/ms/<session>_<paper>.txt - the mark scheme PDF as text (use it where the first file's MS is empty).
- out/topics/0625/pics/<qid>.jpg - picture of the printed question (diagrams!). Look at it for EVERY MCQ and for every
  part whose text mentions a figure, graph, table, diagram or circuit, or that is unclear.

For every leaf part (every '- path' line; MCQ path = question number) write one line:
    <path> ; <objective ids, main first> ; <ps codes + optional context PS.Cn> ; <keyword, keyword> ; <conf 0-1> [; note]
- Objectives: only those a candidate NEEDS to answer the part (usually 1-2, max 3). Read the objective wording
  carefully: Core vs Supplement matters (level is derived from it), so pick the exact numbered line.
- Content not in the current syllabus: use the old code with its old tier, e.g. E2-2.2.4.S. If the needed content is
  in no current objective and no old code fits, write the closest current objective, conf <= .5 and a note
  'OFF? <what is missing>'.
- PS codes: papers 5 / 6 always (1-3 subskills + 0-1 context); theory parts only when they ask about an experiment.
- Keywords: 2-4 exam-style terms a student would search for (syllabus wording preferred).
- conf: your honest probability that the main objective is right AND the tier is right.
- Note: only when something is doubtful (say why, in a few words).
Write out/topics/0625/pass2/<session>_<paper>.tags (e.g. 2024-MJ_41.tags), then run
    python3 pipeline/topics_tags.py 0625 load_to out/topics/0625/pass2 <session>/<paper> out/topics/0625/pass2/<session>_<paper>.tags
and fix every problem it reports (untagged part, bad objective id). Work paper by paper.

Finish with a short report (under 200 words): papers done, number of parts with conf < .7 (ids), and any content you
think is missing from the current syllabus that has no old code yet.
