# Topics track (0625 units / topics) - its own chat, can run beside the pipeline track
Exam-bank (repo dhruvashara07/Exam-bank). First add the repo with push access. Follow docs/START_HERE.md: you are the
TOPICS track - read docs/TOPICS_PLAN.md first (all of it) and docs/TOPIC_LESSONS.md, never touch pipeline code or
bank/. Section 5 (usage budget) applies.
Task: PROGRESS 'TOPICS NEXT': read my answers on the topics check page (TOPICS_PLAN 6b: db_list, collection T0b),
apply them to topics/0625/*.json as by: dhruv, write docs/TOPIC_RULES.md (rules I confirmed + the lessons), then start
batch T1 (2023+ papers by year, newest first) with method v2 (TOPICS_PLAN 6). Track it with batch_log.py and update
TOPICS_PLAN section 9, TOPIC_LESSONS and PROGRESS before ending. Ask me with options only for real decisions. Keep
messages short.

# Pipeline track: AS & A Level Physics 9702 (its own chat)
Exam-bank (repo dhruvashara07/Exam-bank). First add the repo with push access. Follow docs/START_HERE.md exactly: you are
the PIPELINE track; read docs/ALEVEL_PLAN.md first (sections 3b-7), PROGRESS 'PIPELINE NEXT'. Section 5 (usage budget) applies.
Task 1 (first): fix the 2 pilot papers not approved, as classes, then approve them:
 - 9702 2009-ON 31: q1 part marks add up to 19 of 20 (the MS reader loses one '[1]' of 1(d)(ii); ERROR_PATTERNS 478).
 - 9702 2005-ON 03: old practical-test MS ('Part (b) (ii) ... [2]' text, no table) gives no MS rows for the parts, so the
   MS is not shown (ERROR_PATTERNS 480). Check the other 2002-2006 papers 3 / 5 have the same layout and fix for all.
Task 2: batch A1 of 9702 (2024-FM .. 2026-FM, ALEVEL_PLAN 5) with the full cycle (two passes, Claude check, review round,
fix, approve). In A1's round show the 2 fixed papers and each round-64 fix once (no dotted leaders, examiner column cut,
graph grids as figures, practical part marks, 2026 MS cells / tick table).
Everything 9702-gated; 0625 / 0607 / 0620 must not move (golden 0). Ask me with options only for real decisions.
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
