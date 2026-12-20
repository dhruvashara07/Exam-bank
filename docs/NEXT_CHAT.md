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
the PIPELINE track; read docs/ALEVEL_PLAN.md (sections 3b-7, then 8 FIRST), PROGRESS 'PIPELINE NEXT', ERROR_PATTERNS 517-665
and MS_TABLE_RULES (9702 lines). Section 5 (usage budget) applies.
Task 1 - close A6: read round 79 on the shared review page (https://claude.ai/artifact/8YDJDKJCXfURh5QFLnpTw8,
feedback_r79; 2008 ON 05 2(d)) and approve 2008 ON 05 when ok. Held: 2007 ON 05, 2009 MJ 31, 2009 ON 33.
Task 2 - classes found in A6 that also touch approved years (one GitHub-checked change, then a review round of approved
samples, re-approve): (a) question tables printed as 'Fig.' pictures -> real text tables in ALL 9702 years (Dhruv's
choice r76): grid() fails on 2007 ON 05 Fig. 2.2 (0 segments at the stored box; mark boxes in the same path) and 2008 ON 05
(text drawn as lines); (b) 664 fraction characters at 14.3 pt -> line size for 2010-2019 MS (~550 tokens, other layout
paths); (c) 665 split fraction bars (one path, two strokes) for 2010+; (d) 2009 ON 33 2(h) head re-wrap and 2009 MJ 31
'Special case' line -> approve those, and 2007 ON 05 after (a).
Task 3 - batch A7: 9702 2002-MJ .. 2006-ON (ALEVEL_PLAN: one-digit papers 1-6, 2002-06 practical test 3 / 5 totals 25,
scanned papers listed in 3b, old paper 6 options - ask me). Full cycle (PLAYBOOK 1a): GitHub pass 1, reasons as classes,
render every distinct practical / planning MS (ms_compare --zoom, left half, 3/4) + ms_marksum before the round and after
every change, data diff of changed files, golden 0, freeze 0, push with pipeline/push.sh, pass 2, round on the review page,
approve, docs. Ask me with options only for real decisions. Keep messages short.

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
