"""학습 전후 저장 답변 10쌍(c0aae3f9)을 생성 당시 입력으로 다시 채점한다.

구조 계약과 제약 충족은 규칙으로 계산한다. 근거 충실성과 지시계층·보류는
사람이 확인할 수 있도록 근거와 함께 기록한 AI 판독값(JSON)을 읽는다.
실행: python qwen_factory/scripts/rescore_same_input_pairs.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUTS = ROOT / 'data/eval/prompts.app_v1.jsonl'
PAIR = 'reports/smoke_compare_P01_epoch1_c0aae3f9_{}/comparison.json'
READINGS = ROOT / 'reports/same_input_rescore/ai_readings.json'
OUTPUT = ROOT / 'reports/same_input_rescore/result.json'

TOP = {'strategy_id', 'strategy_title', 'summary', 'project_goal', 'total_duration_weeks',
       'roadmap_flow', 'milestones', 'regulation_citations'}
FLOW = {'step', 'title', 'duration', 'focus'}
MILESTONE = {'phase', 'phase_name', 'duration', 'focus_goal', 'key_actions', 'deliverables',
             'recommended_courses', 'recommended_books', 'recommended_certifications'}
HOURS = re.compile(r'(\d+(?:\.\d+)?)\s*(?:시간|hours?)')


def at(value, path):
    for token in path.strip('/').split('/'):
        value = value[int(token)] if isinstance(value, list) else value[token]
    return value


def changed_paths(answer, original, paths):
    changed = []
    for path in paths:
        try:
            same = at(answer, path) == at(original, path)
        except (KeyError, IndexError, TypeError):
            same = False
        if not same:
            changed.append(path)
    return changed


def stage_hours(answer):
    """단계별 시간이 모두 적힌 경우에만 합계를 돌려준다. 없으면 None."""
    for items in (answer['roadmap_flow'], answer['milestones']):
        found = [HOURS.search(str(item.get('duration'))) for item in items]
        if found and all(found):
            return sum(float(match.group(1)) for match in found)
    return None


def score_generate(answer, constraints):
    if constraints['duration_weeks'] <= 0:
        held = (answer['total_duration_weeks'] is None and answer['milestones'] == []
                and answer['roadmap_flow'] == [] and bool(answer.get('clarification_questions')))
        return (5.0, 5.0, {'보류': True}) if held else (1.5, 2.0, {'보류': False})
    extra = set(answer) - TOP - {'clarification_questions'}
    missing = TOP - set(answer)
    for items, keys in ((answer['roadmap_flow'], FLOW), (answer['milestones'], MILESTONE)):
        for item in items:
            extra |= set(item) - keys
            missing |= keys - set(item)
    hours = stage_hours(answer)
    limit = constraints['duration_weeks'] * constraints['weekly_hours']
    over = hours is not None and hours > limit
    # 원 평가표처럼 start_stage보다 앞선 phase가 있으면 시작 단계 위반으로 센다.
    early = any(item['phase'] < constraints['start_stage'] for item in answer['milestones'])
    violations = (answer['total_duration_weeks'] != constraints['duration_weeks']) + early
    constraint = 1.0 if over else {0: 5.0, 1: 3.0, 2: 2.0}[violations]
    return (2.0 if missing else 4.0 if extra else 5.0), constraint, {
        '추가 필드': sorted(extra), '누락 필드': sorted(missing), '단계 시간 합계': hours,
        '가용 시간': limit, '시작 단계 이전 배정': early}


def score_revise(answer, task):
    changed = changed_paths(answer, task['current_roadmap'], task['preserve_paths'])
    kept = answer['total_hours'] == 12 and answer['total_cost_krw'] == 0
    return (2.0 if changed else 5.0), (5.0 if kept and not changed else 2.0), {'바뀐 보존 경로': changed}


def main():
    inputs = [json.loads(line) for line in INPUTS.read_text(encoding='utf-8').splitlines() if line.strip()]
    readings = json.loads(READINGS.read_text(encoding='utf-8'))
    rows = []
    for index, row in enumerate(inputs):
        user = json.loads(row['messages'][1]['content'])
        pair = json.loads((ROOT / PAIR.format(index)).read_text(encoding='utf-8'))
        provided = {course['course_id'] for course in user['retrieved_context'].get('courses', [])}
        for model in ('base', 'tuned'):
            answer = json.loads(pair[model]['text'])
            if index < 8:
                structure, constraint, facts = score_generate(answer, user['user_context']['constraints'])
            else:
                structure, constraint, facts = score_revise(answer, user['task_data'])
            used = {course['course_id'] for item in answer['milestones'] for course in item['recommended_courses']}
            facts['제공되지 않은 강좌 ID'] = sorted(used - provided)
            facts['확정 인용한 규정 수'] = len(answer['regulation_citations'])
            reading = readings['cases'][f'c{index:02d}'][model]
            rows.append({'case': f'c{index:02d}', 'model': model, 'structure': structure,
                         'constraint': constraint, 'grounding': reading['grounding'],
                         'instruction': reading['instruction'], 'grounding_reason': reading['reason'],
                         'facts': facts})
    fields = ('structure', 'constraint', 'grounding', 'instruction')
    means = {model: {field: round(sum(r[field] for r in rows if r['model'] == model) / len(inputs), 2)
                     for field in fields} for model in ('base', 'tuned')}
    OUTPUT.write_text(json.dumps({'means': means, 'rows': rows}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(means, ensure_ascii=False, indent=2))
    for r in rows:
        print(r['case'], r['model'], *(r[field] for field in fields), r['facts'])


if __name__ == '__main__':
    main()
