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
the PIPELINE track; read docs/ALEVEL_PLAN.md (sections 3b-7, then 8 FIRST), PROGRESS 'PIPELINE NEXT', ERROR_PATTERNS 600-670
+ the 'A7' block, and MS_TABLE_RULES (9702 lines). Section 5 (usage budget) applies.
Task 1: read round 80 on the shared review page (https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8, feedback_r80); if ok
approve 2007 ON 05, 2009 MJ 31, 2009 ON 33 and re-approve the 10 practical papers PROGRESS lists; fix what is wrong as classes.
Task 2: batch A7 (9702 2002-MJ .. 2006-ON). Pass 1 is done (review/claude/A7_reasons.json, 276 open). First the 2003-06
practical-test MS (papers 3 / 5, 21 questions): turn on the 2007-16 rules (ms_layout _Y0, AL03) and fix the era forms listed
in ERROR_PATTERNS 'A7' (first line before the label, 'Graph' heading, '25 marks in total', heading joins); render all 21
(ms_compare --zoom, left half, 3/4) + ms_marksum after every change; 2005 ON 03/05 (approved A0) change with them - re-show.
Then resolve every reason as classes, golden 0, freeze 0, push, pass 2 (A7 + the 2010-19 sessions), round, approve, docs.
Ask me with options only for real decisions (also: '½' at line size in 2020-26 too?). Keep messages short.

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
