# Syllabus change mapping - Cambridge IGCSE Physics 0625 (objective level)

Goal: an exact record of which syllabus content was kept, removed or added between two syllabus versions. This is
NOT guessing: decide only from the objective wording. Work in /home/claude/work. Do not open other agents' folders.

Versions (official Cambridge booklets, already extracted):
- E1 = 2011 booklet (exams 2011; earlier/later years unverified): E1_2011_objectives.txt (ids E1:<section>.<C|S><n>)
- E2 = 2016-2022 (identical content 2016-2022, checked): E2_2016-2022_objectives.txt (ids E2:<section>.<C|S><n>)
- E3 = 2023-2029 (identical content, checked): E3_2023-2029_objectives.txt (ids <subtopic>.<n>, [C]/[S])
The objective lists were parsed from 2-column PDF text and can have small errors (a bullet split or two merged, an
equation's fraction scattered). Where a line looks broken, check the raw booklet text: raw_2011_booklet.txt,
raw_2022_booklet.txt, raw_2023-25_booklet.txt, and say so in the note.

Your pair: OLD -> NEW (given in your task). Do BOTH directions:

1. `map_old_to_new.tsv`, one line per OLD objective, tab-separated:
   old_id <TAB> status <TAB> new_ids (space-separated, may be empty) <TAB> note
   status:
   - KEPT     every idea in the old objective is required by the new objective(s) listed (wording may differ)
   - PARTIAL  part kept (list where), part gone - the note MUST say exactly which words/idea are gone
   - REMOVED  no new objective requires this content - note what it is in a few words
   A new objective that only makes the old idea usable, or implies it without stating it, does not make it KEPT:
   use PARTIAL or REMOVED and say "implied only by <id>" in the note.
2. `map_new_to_old.tsv`, one line per NEW objective:
   new_id <TAB> status <TAB> old_ids <TAB> note
   status: OLD (fully in the old version) | PARTIAL-NEW (note exactly what is new) | NEW (not in the old version)

Rules: ignore Core vs Supplement changes (level is handled elsewhere) - but record "tier C->S" or "S->C" at the
end of the note when it changed. Ignore pure rewording. Be exact: a unit, an equation, a named instrument or
example (e.g. 'micrometer screw gauge', 'thermocouple', 'manometer') counts as content.
Every id of both lists must appear exactly once in its file. Finish with a check that counts lines vs ids.
Final report (under 150 words): counts per status in each direction and the objectives you found hardest.
