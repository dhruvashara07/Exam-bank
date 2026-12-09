"""One entry per syllabus. Everything that differs between subjects lives here, so the rest of the
pipeline never hard-codes a syllabus number.

    0625  Physics                         papers 1/2 multiple choice, 3/4 theory, 5 practical, 6 ATP
    0607  Cambridge International Maths   no multiple choice: 1/2 short answer or non-calculator,
                                          3/4 long answer or calculator, 5/6 investigation (and modelling)
    0620  Chemistry                       same paper numbering as physics; takes the PHYSICS path everywhere
                                          except code gated with is_chem (docs/CHEM_PLAN.md)
    9702  AS & A Level Physics            1 MCQ, 2 AS structured, 3 practical, 4 A Level structured, 5 planning
                                          (2002-2006: 3/5 practical tests, 4 A2 structured, 6 options); PHYSICS path +
                                          is_alevel gates + shared chemistry rules by name (docs/ALEVEL_PLAN.md)

Maths-only code asks is_maths() / maths_path(), never 'not physics' (a third subject must not fall into it).

Physics is frozen (all years approved): never change a physics value here; golden.py guards it.
"""
import re

SUBJECTS = {
    '0625': {'subject': 'Physics', 'slug': '0625-physics', 'mcq_papers': (1, 2), 'maths_text': False},
    '0607': {'subject': 'International Mathematics', 'slug': '0607-international-mathematics',
             'mcq_papers': (), 'maths_text': True},
    '0620': {'subject': 'Chemistry', 'slug': '0620-chemistry', 'mcq_papers': (1, 2), 'maths_text': False, 'chem': True},
    # AS & A Level Physics (docs/ALEVEL_PLAN.md): the PHYSICS path + the rules listed in 'rules' (each a gate that was
    # chemistry-only and is shared with 9702 by name: subjects.rule(syl, name)); its own paper types and totals.
    '9702': {'subject': 'Physics', 'slug': '9702-physics', 'mcq_papers': (1,), 'maths_text': False, 'alevel': True,
             'board_exam': 'cambridge-as-a-level', 'exam': 'AS & A Level',
             'rules': frozenset({'data_sheet', 'ms_max_mark', 'ms_labels', 'ms_no_header', 'ms_guidance_frame',
                                 'ms_max_n', 'ms_map_all', 'ms_marksum'})},
}

# Board-exam folder of every syllabus without its own 'board_exam' (bank/<board_exam>/<slug>/...): unchanged since 0625.
IGCSE = {'board_exam': 'cambridge-igcse', 'exam': 'IGCSE'}

# 9702 paper types by cover title (else by paper number; one-digit papers before 2007 had another syllabus).
ALEVEL_TYPES = {1: 'mcq', 2: 'as_structured', 3: 'advanced_practical_skills', 4: 'a_level_structured',
                5: 'planning_analysis_evaluation'}
ALEVEL_OLD_TYPES = {1: 'mcq', 2: 'as_structured', 3: 'practical_test', 4: 'a2_structured', 5: 'practical_test',
                    6: 'options'}
ALEVEL_TOTAL = {'mcq': 40, 'as_structured': 60, 'advanced_practical_skills': 40, 'a_level_structured': 100,
                'planning_analysis_evaluation': 30, 'a2_structured': 60, 'options': 40}


def board_exam(syl):
    """'cambridge-igcse' (0625 0607 0620) / 'cambridge-as-a-level' (9702): the bank/ and store/ folder above the subject."""
    return SUBJECTS.get(str(syl)[:4], {}).get('board_exam', IGCSE['board_exam'])


def exam(syl):
    return SUBJECTS.get(str(syl)[:4], {}).get('exam', IGCSE['exam'])


def store_root(syl):
    """store/<board_exam>/<slug> (relative to the repo root, as the session tools glob it)."""
    return f"store/{board_exam(syl)}/{subject(str(syl)[:4])['slug']}"


def is_alevel(syl_or_id):
    return SUBJECTS.get(str(syl_or_id)[:4], {}).get('alevel', False)


def rule(syl_or_id, name):
    """A rule first written for chemistry that another subject shares by name (ALEVEL_PLAN 4): chemistry has them all."""
    s = SUBJECTS.get(str(syl_or_id)[:4], {})
    return bool(s.get('chem')) or name in s.get('rules', ())


def alevel_paper_type(cover, paper, year, old):
    """9702: type by the cover title, else by paper number (old = one-digit paper 2002-2008)."""
    flat = ' '.join(cover.split()).lower()
    if 'multiple choice' in flat:
        return 'mcq'
    if 'planning' in flat:
        return 'planning_analysis_evaluation'
    if 'advanced practical skills' in flat:
        return 'advanced_practical_skills'
    if 'options' in flat and paper == 6:
        return 'options'
    if 'practical test' in flat:
        return 'practical_test'
    if old and int(year) >= 2007:       # 2007-2008: the new syllabus with one-digit file names (4 = A2 100 marks)
        return {4: 'a_level_structured', 5: 'planning_analysis_evaluation'}.get(paper, ALEVEL_TYPES.get(paper, 'paper'))
    return (ALEVEL_OLD_TYPES if old else ALEVEL_TYPES).get(paper, 'paper')


def alevel_level(paper):
    """AS (papers 1-3) or A Level (4-6)."""
    return 'AS' if paper <= 3 else 'A Level'

# 0607 paper kinds by paper number when the cover title does not say (tier comes from '(Core)'/'(Extended)').
MATHS_KIND = {1: 'short_answer', 2: 'short_answer', 3: 'long_answer', 4: 'long_answer',
              5: 'investigation', 6: 'investigation_modelling'}


def subject(syl):
    return SUBJECTS[syl]


def is_physics(syl_or_id):
    return str(syl_or_id)[:4] == '0625'


def is_maths(syl_or_id):
    """Maths text subject (0607): '0607', '0607_2021MJ_41', '0607/2021-MJ/41'."""
    return SUBJECTS.get(str(syl_or_id)[:4], {}).get('maths_text', False)


def is_chem(syl_or_id):
    return SUBJECTS.get(str(syl_or_id)[:4], {}).get('chem', False)


def path_syl(name):
    """Syllabus of a (cleaned / raw) PDF path holding /<syllabus>/<year>-<session>/, else None."""
    m = re.search(r'/(\d{4})/\d{4}-[A-Z]{2}/', (name or '').replace('\\', '/'))
    return m.group(1) if m else None


def maths_path(name):
    """A maths paper's path: /<maths syllabus>/ anywhere in it (was '/0607/' in name)."""
    n = (name or '').replace('\\', '/')
    return any(f'/{k}/' in n for k, v in SUBJECTS.items() if v['maths_text'])


def maths_paper_type(cover, paper):
    """'Paper 4 (Extended)' -> extended_long_answer;  'Paper 2 Non-calculator (Extended)' (2025 syllabus)
    -> extended_non_calculator;  'Paper 6 Investigation and Modelling (Extended)' -> extended_investigation_modelling."""
    m = re.search(r'Paper\s+\d\s+([^\n]+)', cover)
    title = (m.group(1) if m else '').lower()
    tier = 'extended' if 'extended' in title else ('core' if 'core' in title else
                                                      ('extended' if paper % 2 == 0 else 'core'))
    if 'non-calculator' in title or 'non calculator' in title:
        kind = 'non_calculator'
    elif 'calculator' in title:
        kind = 'calculator'
    elif 'modelling' in title:
        kind = 'investigation_modelling'
    elif 'investigation' in title:
        kind = 'investigation'
    else:
        kind = MATHS_KIND.get(paper, 'paper')
    return f'{tier}_{kind}'


def total_from_cover(cover, syl):
    """Total marks printed on the cover. Physics keeps its original (narrow) pattern."""
    if is_physics(syl):
        m = re.search(r'total mark for this paper is (\d+)', cover)
    else:
        m = re.search(r'total (?:number )?(?:of (?:the )?)?marks? for this paper is (\d+)', cover, re.I)
    return int(m.group(1)) if m else None


def current():
    """Syllabus for session-based tools (ms_align, ms_sweep, year_audit, audit): SYL=0607 env, default physics."""
    import os
    return os.environ.get('SYL', '0625')


def mcq_dir(path_or_syl, pv):
    """True when paper <pv> of this syllabus is multiple choice (no mark-scheme table)."""
    syl = str(path_or_syl)[:4]
    pv = str(pv)
    paper = int(pv[1]) if pv[0] == '0' else int(pv[0])
    return paper in SUBJECTS[syl]['mcq_papers']
