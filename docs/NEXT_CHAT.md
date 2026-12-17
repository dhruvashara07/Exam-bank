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
the PIPELINE track; read docs/ALEVEL_PLAN.md (sections 3b-7, then 8 FIRST), PROGRESS 'PIPELINE NEXT', ERROR_PATTERNS 517-599
and MS_TABLE_RULES (9702 2010-2016 lines). Section 5 (usage budget) applies.
Task: (1) round 74 is on the shared review page (https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8): read my answers
(feedback_r74), fix what is wrong as classes (re-render every distinct 2012-16 practical / planning MS + ms_marksum after each
change, data diff), close the round, approve A5a (9702 2012-MJ .. 2014-ON). (2) Then batch A5b (2010-2011; pass 1 may already
be built - BATCH_LOG / PROGRESS say): full cycle (PLAYBOOK 1a), render every distinct practical / planning MS (ms_compare --zoom,
left half, 3/4) before the round and after every change, golden 0, freeze 0, push with pipeline/push.sh, pass 2, round on the
same page, approve, docs.
Ask me with options only for real decisions. Keep messages short.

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
