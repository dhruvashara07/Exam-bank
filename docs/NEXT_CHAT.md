# Topics track (0625 units / topics) - its own chat, can run beside the pipeline track
Exam-bank (repo dhruvashara07/Exam-bank). First add the repo with push access. Follow docs/START_HERE.md: you are the
TOPICS track - read docs/TOPICS_PLAN.md first (all of it), never touch pipeline code or bank/. Section 5 (usage budget)
applies.
Task: PROGRESS 'TOPICS NEXT': build the practical-skills (PS) list from the 0625 syllabus 'Practical assessment'
section, then pilot T0 - tag about 4 papers per syllabus era (2023+, 2016-2022, before 2016; MCQ, theory, practical /
ATP) at part level with codes, PS codes, core / extended and keyword candidates, using the mark scheme too; build a
topics review page for me; after my review write docs/TOPIC_RULES.md. Track it with batch_log.py (batch T0) and update
TOPICS_PLAN section 9 and PROGRESS before ending. Ask me with options only for real decisions. Keep messages short.

# Pipeline track: AS & A Level Physics 9702 (its own chat)
Exam-bank (repo dhruvashara07/Exam-bank). First add the repo with push access. Follow docs/START_HERE.md exactly: you are
the PIPELINE track; read docs/ALEVEL_PLAN.md first, PROGRESS 'PIPELINE NEXT'. Section 5 (usage budget) applies.
Task: 9702 is uploaded (branch store-as-phy -> Releases; check raw/manifest.json and the 'Upload batch' run for files
the filer did not understand). Do ALEVEL_PLAN section 3 before building anything: fetch one session per layout family
and look at every paper type (MCQ 1x, AS 2x, practical 3x, A2 4x, planning 5x, old papers 1-6 of 2002-2008) and its
mark scheme; go through what we learned in maths 0607 and chemistry 0620 and decide which gated rules 9702 needs from
the start; do the IGCSE-path refactor first (board_exam in subjects.py). Write the plan (changes table, pilot sessions,
decisions for me with options), then run pilot A0 with the full cycle. Everything new gated to 9702; 0625 / 0607 /
0620 must not move (golden 0). Tell me the missing PDFs (ALEVEL_PLAN 1). Ask me with options only for real decisions.
Keep messages short.

# Prompt for the next chat
Exam-bank (repo dhruvashara07/Exam-bank). First add the repo with push access. Follow docs/START_HERE.md exactly: git pull,
then every file it lists (chemistry: docs/CHEM_PLAN.md sections 6, 15, 18 first), PROGRESS.md NEXT line first. Section 5
(usage budget) applies.
Chemistry is CLOSED for now (Dhruv, 2026-12-08); use this prompt only when he reopens it.
Task: every chemistry batch (C0-C8) is approved. Do the owed work before the MongoDB push (CHEM_PLAN section 15: rebuild
the approved C0/C1 sessions for 345/346/348, reaction arrows 420 for 2021-MJ 42, 2022-ON 41-43, 2025-MJ 22, 2025-ON
11/22/23; 2015 ON 61 if uploaded): GitHub rebuild, Claude check of the changed pages, re-approve, docs, push. Then ask me
about the MongoDB push. Ask me with options only for real decisions. Keep messages short.
# Maths M3b (only when Dhruv has uploaded 2019 MJ; separate chat, shared account)
Exam-bank (repo dhruvashara07/Exam-bank). First add the repo with push access. Follow docs/START_HERE.md exactly: git pull,
then every file it lists, PROGRESS.md MATHS NEXT line first. Section 5 (usage budget) applies.
Task: maths batch M3b = 2019-MJ (docs/MATHS_PLAN.md section 5). Full cycle (skill exam-batch-cycle): GitHub build, ONE Claude
check round (also: review/queue.json 'store build failed' = 0 for the batch, pattern 340; intro figures of papers 5/6, 338),
picture redraws in the batch itself, my review round, fix as classes (maths-gated), full MS blast after every ms.py change,
golden 0, nothing under 0625/0620, approve, docs, push with pipeline/push.sh, write the NEXT line. Ask me with options only
for real decisions. Keep messages short.
Owed rebuild is DONE (PROGRESS 2026-12-03 end). GitHub dispatches: always 'sessions=0620/<session>' (a bare session rebuilds frozen physics).
