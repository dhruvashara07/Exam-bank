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
the PIPELINE track; read docs/ALEVEL_PLAN.md (sections 3b-7, then 8 FIRST), PROGRESS 'PIPELINE NEXT', ERROR_PATTERNS 517-660
and MS_TABLE_RULES (9702 lines). Section 5 (usage budget) applies.
Task: (1) read round 78 on the shared review page (https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8, feedback_r78):
any 'wrong' -> fix as a class; approve 2008 MJ 02/31, 2008 ON 05 when ok. (1b) ERROR_PATTERNS 664 (½ at 14.3 pt) for
2010-2019 MS (other layout paths, ~550 tokens), re-show approved samples. (2) Question tables printed as 'Fig.' pictures -> real text tables in ALL 9702
years (Dhruv's choice r76; ERROR_PATTERNS 'OPEN after r76'): grid() fails on 2007 ON 05 (0 segments at the stored box) and
2008 ON 05 (text drawn as lines) - make it a class, rebuild, show every approved paper whose tables change. (3) 2009 ON 33
2(h) head and 2009 MJ 31 'Special case' line, then approve those two. Then A7 (2002-2006). ERROR_PATTERNS 517-664. 2007 ON 05 (held): Fig. 2.2 table picture keeps mark boxes - solved by the text table.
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
