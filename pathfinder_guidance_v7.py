"""PATHFINDER v7: learner-led examples, staged scaffolding, and trusted discovery links.

The 90 curated example cards are *draft teaching examples*, not verified job standards.
No live scraping, background requests, or third-party user data transfer occurs here.
"""
import html
import json
import re
from pathlib import Path

LINKAREER_ACTIVITY_URL = 'https://linkareer.com/list/activity'
GUIDED_QIDS = {'Q03', 'Q04', 'Q05', 'Q07', 'Q09', 'Q10', 'Q13'}

# ON-GIL P0-2 expanded for full 7-step version:
# 목표 레벨은 도전 수준이지 작성 지원을 받을 자격이 아닙니다.
WRITING_GUIDES = {
    'Q01': {
        'lead': '1~2문장 권장 · 경험이 없어도 괜찮아요.',
        'points': [
            '수업·동아리·아르바이트·개인 프로젝트 등 관련 경험 한 가지',
            '그 경험에서 내가 직접 맡아 해본 역할이나 행동 한 가지',
        ],
        'cases': [
            {'title': '수업·팀 프로젝트 경험이 있는 경우', 'text': '전공 수업 팀 프로젝트에서 설문 응답 50건을 정리하고 기초 통계를 요약해 봤어요.'},
            {'title': '개인·아르바이트 경험이 있는 경우', 'text': '동아리 홍보물을 만들면서 반응이 좋았던 게시물 특징을 간단히 메모해 본 적이 있어요.'},
        ],
        'deep_q': '그 경험에서 다른 사람의 도움 없이 내가 스스로 판단해 처리했던 부분은 무엇이었나요?',
    },
    'Q03': {
        'lead': '1~2문장 권장 · 지금 혼자 할 수 있는 작은 행동부터 적어보세요.',
        'points': [
            '도움 없이 스스로 수행할 수 있는 구체적 행동 한 가지',
            '어느 범위나 수준까지 혼자 해낼 수 있는지',
        ],
        'cases': [
            {'title': '기초 단계인 경우', 'text': '주어진 자료를 읽고 핵심 내용을 3줄로 요약하거나 표로 정리할 수 있어요.'},
            {'title': '실습 경험이 있는 경우', 'text': '공개 데이터를 열어 결측치를 확인하고 기본 그래프 2개까지는 혼자 만들 수 있어요.'},
        ],
        'deep_q': '그 행동을 다른 과제나 새로운 주제로 바꿔도 혼자 해낼 수 있을까요?',
    },
    'Q04': {
        'lead': '1~2문장 권장 · 막히는 순간을 솔직하게 적어보세요.',
        'points': [
            '시작·실행·검증 중 어느 단계에서 가장 막히는지',
            '그때 부족하다고 느끼는 기준·도구·방법 한 가지',
        ],
        'cases': [
            {'title': '관련 경험이 있는 경우', 'text': '자료는 모을 수 있지만 어떤 기준으로 핵심 원인을 좁혀야 할지 판단하기 어려워요.'},
            {'title': '처음 시작하는 경우', 'text': '아직 직접 해본 적은 없어요. 어떤 도구와 예제로 첫 연습을 시작해야 할지 막막해요.'},
        ],
        'deep_q': '가장 최근에 막혔던 순간을 떠올리면, 무엇 하나만 알았어도 다음으로 넘어갈 수 있었을까요?',
    },
    'Q05': {
        'lead': '1~2문장 권장 · 4주 안에 연습 가능한 한 가지로 좁혀보세요.',
        'points': [
            '이번 달 가장 먼저 보완하고 싶은 구체적 행동 한 가지',
            '그 행동을 먼저 고른 이유(직무 연관성 또는 현재 막힘 해소)',
        ],
        'cases': [
            {'title': '막힘 해소가 우선인 경우', 'text': '데이터를 모은 뒤 핵심 지표 2~3개를 고르고 한 문장으로 해석하는 연습을 먼저 하고 싶어요.'},
            {'title': '기본기 다지기가 우선인 경우', 'text': '아이디어를 나열하는 데서 벗어나 타깃 사용자와 문제를 한 문장으로 정의하는 힘을 키우고 싶어요.'},
        ],
        'deep_q': '보완하고 싶은 점이 여러 개라면, 왜 이 한 가지를 이번 달 최우선으로 골랐나요?',
    },
    'Q07': {
        'lead': '1~2문장 권장 · 아래 세 요소를 스스로 확인해 보세요.',
        'points': [
            '행동: 4주 뒤 무엇을 직접 수행할 것인가?',
            '결과물: 무엇을 완성하거나 눈으로 보여줄 것인가?',
            '완료 기준: 어떤 상태면 목표를 달성했다고 볼 것인가?',
        ],
        'cases': [
            {'title': '처음 시작하는 경우', 'text': '공개 데이터 1개를 이용해 차트 2개를 만들고, 각 차트의 핵심 해석을 3줄씩 정리해 설명할 수 있어요.'},
            {'title': '경험이 있는 경우', 'text': '관심 분야 사례 3건을 비교해 문제 정의서 1쪽을 완성하고, 동료 1명에게 명확성 피드백을 받아요.'},
        ],
        'deep_q': '지금 세운 목표가 4주 안에 현실적인 이유는 무엇인가요? 달성 여부를 판정할 가장 엄격한 기준은 무엇인가요?',
    },
    'Q08': {
        'lead': '한 문장 권장 · 제3자가 봐도 완료 여부를 알 수 있게 적어보세요.',
        'points': [
            '확인할 결과물의 형태·분량(예: 1쪽 보고서, 코드 1건)',
            '통과 기준(예: 체크리스트 항목 충족, 동료 피드백 1회)',
        ],
        'cases': [
            {'title': '자가 점검 기준', 'text': '1쪽 요약본을 완성하고 내가 정한 체크리스트 4개 항목을 모두 충족하면 완료로 본다.'},
            {'title': '외부 피드백 기준', 'text': '결과물을 동료 1명에게 공유해 핵심 내용이 1분 안에 이해된다는 피드백을 받으면 달성으로 본다.'},
        ],
        'deep_q': '이 기준이 너무 느슨하거나 반대로 4주 안에 지나치게 엄격하지는 않나요?',
    },
    'Q09': {
        'lead': '1~3개 활동 권장 · 강의 듣기보다 직접 만드는 행동을 포함하세요.',
        'points': [
            '직접 수행할 실습 행동(조사·비교·작성·구현·발표 등)',
            '활동을 마친 뒤 남길 작은 산출물이나 기록',
        ],
        'cases': [
            {'title': '20~30분 단위 활동', 'text': '1) 공개 사례 2건의 핵심 구조 비교표 만들기\n2) 내 과제에 적용할 체크리스트 5개 작성하기'},
            {'title': '한 시간 단위 활동', 'text': '1) 공공데이터 1건 탐색 및 결측치 메모하기\n2) 핵심 지표 시각화 1페이지 작성 후 동료 피드백 1회 반영하기'},
        ],
        'deep_q': '적은 활동 중 4주 목표 달성에 가장 크게 기여하는 핵심 활동 1개는 무엇인가요?',
    },
    'Q10': {
        'lead': '1~2문장 권장 · 정확한 시간이 어렵다면 요일·시간대와 대안을 적어보세요.',
        'points': [
            '언제·순서: 몇 주차, 무슨 요일과 시간대에 무엇부터 할지',
            '얼마나: 무리 없는 1회 소요 시간(분/시간)',
            '대안: 일정이 밀릴 때 옮길 예비 시간(선택)',
        ],
        'cases': [
            {'title': '평일 중심 일정', 'text': '1~2주차 화·목 저녁 8시 40분 사례 분석 → 3~4주차 수요일 저녁 1시간 초안 작성·수정 (못 하면 토요일 오전으로 이동)'},
            {'title': '주말 중심 일정', 'text': '매주 토요일 오전 10시 50분(탐색 25분 + 정리 25분), 시험 주간에는 20분 요약으로 축소 실행'},
        ],
        'deep_q': '이번 달 시간표에서 이 일정을 방해할 가능성이 가장 큰 상황과 그때의 최소 대안은 무엇인가요?',
    },
    'Q13': {
        'lead': '한 문장 권장 · 오늘·내일 20~40분 안에 끝낼 수 있는 크기로 잡으세요.',
        'points': [
            '바로 시작할 가장 작은 행동 하나',
            '시작에 필요한 자료·도구 한 가지',
        ],
        'cases': [
            {'title': '20분 시작 행동', 'text': '오늘 저녁 20분 동안 분석할 공개 사례 1건을 찾아 핵심 항목 5줄 메모하기'},
            {'title': '40분 시작 행동', 'text': '내일 공강 시간에 데이터셋 1개를 열어 컬럼 의미와 결측치 현황 정리하기'},
        ],
        'deep_q': '이 첫 행동을 시작할 때 망설이게 만드는 장애물이 있다면 지금 무엇을 미리 준비해 둘 수 있을까요?',
    },
    'Q14': {
        'lead': '1~2문장 권장 · 계획을 다시 읽어보고 수정할 지점을 적어보세요.',
        'points': [
            '분량·일정이 과하거나 모호해 보이는 부분 한 가지',
            '현실적으로 줄이거나 구체화할 조정 방향',
        ],
        'cases': [
            {'title': '분량 조정', 'text': '3주차에 시험이 겹쳐 사례 분석을 3건에서 2건으로 줄이고 핵심 비교에 집중하려 해요.'},
            {'title': '기준 구체화', 'text': '완료 기준이 추상적이어서 동료 1명에게 3가지 항목으로 피드백 받는 절차를 추가하려 해요.'},
        ],
        'deep_q': '처음 보는 사람이 내 계획을 읽었을 때 가장 먼저 물어볼 모호한 부분은 어디일까요?',
    },
}


def render_writing_criteria(st, qid):
    """Render always-visible writing criteria above the input (independent of goal level)."""
    guide = WRITING_GUIDES.get(qid)
    if not guide:
        return
    items = ''.join(f'<li>{html.escape(point)}</li>' for point in guide['points'])
    st.markdown(
        '<div class="og-criteria">'
        '<div class="og-criteria-title">이렇게 작성하면 좋아요</div>'
        f'<div class="og-criteria-lead">{html.escape(guide["lead"])}</div>'
        f'<ul>{items}</ul>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_writing_examples(st, state, config, qid):
    """Render optional collapsed examples right below the input."""
    guide = WRITING_GUIDES.get(qid)
    if not guide:
        return
    cases = list(guide.get('cases', []))
    if qid == 'Q09':
        job = state.get('job_title', '')
        skill = state.get('skill', '')
        task = config.get('jobs_db', {}).get(state.get('job_category', ''), {}).get(job, {}).get('task', '')
        cards, curated = examples_for(job, skill, task)
        if cards and curated:
            first_card = cards[0]
            cases = [{
                'title': f'선택한 역량 예시 · {first_card.get("title", "실습 활동")}',
                'text': f'{first_card.get("action", "")} (결과물: {first_card.get("evidence", "기록")})',
            }] + cases
    with st.expander('작성 예시가 필요해요 (선택)', expanded=False):
        for case in cases:
            st.markdown(f"**{case['title']}**")
            st.write(case['text'])
        st.caption('예시는 그대로 옮기기보다 나의 경험·시간·과제로 바꿔 보세요.')


def render_ai_feedback_card(st, feedback, title='AI 피드백'):
    """Render structured {g, i, q} AI feedback with distinct badges, or fallback text."""
    if not feedback:
        return
    if isinstance(feedback, dict):
        g = str(feedback.get('g') or feedback.get('good') or '').strip()
        i = str(feedback.get('i') or feedback.get('improve') or '').strip()
        q = str(feedback.get('q') or feedback.get('question') or '').strip()
        rows = []
        if g:
            rows.append(
                '<div class="og-fb-item">'
                '<span class="og-fb-tag good">잘한 점</span>'
                f'{html.escape(g)}</div>'
            )
        if i:
            rows.append(
                '<div class="og-fb-item">'
                '<span class="og-fb-tag improve">가장 중요한 개선점</span>'
                f'{html.escape(i)}</div>'
            )
        if q:
            rows.append(
                '<div class="og-fb-item">'
                '<span class="og-fb-tag question">수정 질문</span>'
                f'{html.escape(q)}</div>'
            )
        if rows:
            st.markdown(
                '<div class="og-fb-card">'
                f'<div class="og-fb-title">{html.escape(title)}</div>'
                + ''.join(rows)
                + '</div>',
                unsafe_allow_html=True,
            )
            return
        fallback_msg = feedback.get('message') or feedback.get('raw') or ''
        if fallback_msg:
            st.info(str(fallback_msg))
            return
    st.info(str(feedback))


def load_example_data():
    path = Path(__file__).with_name('pathfinder_examples_v6.json')
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return {'cards': [], 'mapping_to_existing_db': {}}


_DATA = load_example_data()


def _fallback_examples(job, skill, task):
    """Provide six action-first *general* examples when a job has no curated cards."""
    simple = skill.split('›')[-1].strip() if '›' in skill else skill
    prefix = f'{job} 분야의 {simple}'
    return [
        {'id': 'generic-1', 'title': '핵심 개념 찾아보기',
         'action': f'{prefix}와 관련된 핵심 용어 3개를 찾아 내 말로 설명하기',
         'evidence': '용어 설명 카드 3개', 'estimated_effort': '30분'},
        {'id': 'generic-2', 'title': '실제 사례 살펴보기',
         'action': f'"{task}"와 연결되는 사례 2개를 찾고 공통점과 차이점 기록하기',
         'evidence': '사례 비교표 한 장', 'estimated_effort': '40분'},
        {'id': 'generic-3', 'title': '작은 모의 과제 해보기',
         'action': f'{simple}을 연습할 수 있는 간단한 가상 과제를 직접 수행하기',
         'evidence': '직접 작성한 결과물 1개', 'estimated_effort': '50분'},
        {'id': 'generic-4', 'title': '과정 점검하기',
         'action': f'{simple} 과제에서 잘된 점 2개와 어려운 점 1개를 기록하기',
         'evidence': '점검 메모 3개', 'estimated_effort': '20분'},
        {'id': 'generic-5', 'title': '피드백 받아 수정하기',
         'action': f'{simple} 결과물을 동료·선배에게 보여주고 의견 한 가지 반영하기',
         'evidence': '수정 전후 비교', 'estimated_effort': '40분'},
        {'id': 'generic-6', 'title': '다음 목표 설계하기',
         'action': f'{simple}을 다음에 적용할 상황 1개를 정하고 단계별 실행 방법 작성하기',
         'evidence': '다음 실행 계획 1쪽', 'estimated_effort': '30분'},
    ]


def examples_for(job, skill, task=''):
    mapping = _DATA.get('mapping_to_existing_db', {}).get(job, {})
    names = [human for human, originals in mapping.items() if skill in originals]
    if job == '마케팅·홍보' and '생성형 AI 활용' in skill and '생성형 AI 활용' not in names:
        names.append('생성형 AI 활용')
    cards = [item for item in _DATA.get('cards', [])
             if item.get('job') == job and item.get('skill') in names]
    if cards:
        return cards[:6], True
    return _fallback_examples(job, skill, task), False


def render_example_cards(st, state, config):
    job = state.get('job_title', '')
    skill = state.get('skill', '')
    task = config.get('jobs_db', {}).get(state.get('job_category',''), {}).get(job, {}).get('task', '')
    examples, curated = examples_for(job, skill, task)
    st.markdown('### 무엇부터 해볼까요?')
    st.caption('정답이나 필수 활동이 아닙니다. 나에게 맞는 활동을 골라 수정해 보세요.')
    label = '선택한 역량에 맞는 활동 예시 6개' if curated else '시작을 돕는 공통 활동 예시 6개'
    with st.expander(label, expanded=False):
        if not curated:
            st.caption('이 직무·역량의 전문가 검수 예시는 준비 중입니다. 아래는 범용 학습 활동의 예시입니다.')
        for i, e in enumerate(examples):
            st.markdown(f"**{i+1}. {e.get('title','활동')}**")
            st.write(e.get('action',''))
            st.caption(f"만들 결과물: {e.get('evidence','자기점검 기록')} · 예상 시간: {e.get('estimated_effort','직접 조정')}")
            if st.button('내 학습 활동 초안에 참고하기', key=f'guide_card_{job}_{skill}_{i}'):
                new = e.get('action','').strip()
                old = state.answers.get('Q09', '').strip()
                updated = f'{old}\n- {new}' if old else f'- {new}'
                state.answers['Q09'] = updated
                # Q09 is rendered after the example area: widget state is safe to set now.
                st.session_state['input_Q09'] = updated
                st.info('초안에 추가했어요. 그대로 따르기보다 본인의 시간·경험에 맞게 수정해 주세요.')
            st.divider()


def _needs_detail(answer):
    a = (answer or '').strip()
    if not a:
        return 'blank'
    if len(a) < 22 or any(x in a for x in ('잘하고 싶', '열심히', '꾸준히', '많이 배우', '그냥', '공부할 거', '모르겠')):
        return 'vague'
    return 'detailed'


def _simple_skill(skill):
    return (skill or '선택한 역량').split('›')[-1].strip()


def _features(answer):
    """Transparent rule-based checks; NOT objective skill measurement."""
    a = (answer or '').strip()
    return {
        'blank': not bool(a),
        'vague': len(a) < 22 or any(x in a for x in ('잘하고 싶', '열심히', '꾸준히', '많이 배우', '그냥', '공부할 거', '모르겠')),
        'action': any(x in a for x in ('비교', '분석', '작성', '만들', '정리', '기획', '실행', '제안', '연습', '측정', '설명', '발표', '검토', '개선', '구현', '찾', '조사', '피드백', '수집', '수행')),
        'result': any(x in a for x in ('비교표', '요약표', '표를', '표로', '차트', '도표', '보고서', '기획안', '초안', '결과물', '문서', '발표자료', '콘텐츠', '포트폴리오', '시안', '목록', '카드', '대시보드', '제안서', '기록', '파일', '메모')),
        'measure': bool(re.search(r'\d+\s*(?:개|건|회|쪽|명|분|시간|주|일|건수|%)|완료|체크리스트|검증|평가|피드백', a)),
        'time': bool(re.search(r'\d+\s*(?:주|일|시간|분|월)|(?:월|화|수|목|금|토|일)요일|(?:이번|다음)\s*주|매주|주차|오전|오후', a)),
    }


def make_scaffold(qid, answer, job, skill, stage=1, example=None, context=None):
    """Context-aware two-stage guiding questions, never a scored assessment."""
    context = context or {}
    a = (answer or '').strip()
    flags = _features(a)
    short = _simple_skill(skill)
    earlier = {
        'Q03': context.get('Q01'),
        'Q04': context.get('Q01'),
        'Q05': context.get('Q04'),
        'Q07': context.get('Q05'),
        'Q09': context.get('Q07'),
        'Q10': context.get('Q09'),
        'Q13': context.get('Q09') or context.get('Q07'),
    }.get(qid, '')
    ref = f" 앞에서 적은 '{str(earlier).strip()[:60]}' 내용을 떠올려 보세요." if earlier else ''

    if stage == 1:
        if qid == 'Q03':
            if flags['blank'] or flags['vague']:
                return f"{short} 역량과 연결되는 경험에서 **내가 직접 한 행동 한 가지**는 무엇인가요?{ref}"
            return '그 행동은 누구의 도움 없이 어디까지 수행할 수 있었나요? 실제 결과를 한 문장으로 적어 보세요.'
        if qid == 'Q04':
            return f"{short}와 관련해 지금 막히는 지점을 **시작·실행·검증** 중 어디라고 느끼나요?{ref}" if flags['vague'] else '직접 해본 과정 중 어느 순간에 멈췄는지, 그때 부족했던 자료나 방법을 떠올려 보세요.'
        if qid == 'Q05':
            return f"보완할 점이 여러 개라면 **4주 내에 연습 가능한 한 가지 행동**을 먼저 골라볼까요?{ref}"
        if qid == 'Q07':
            if not flags['action'] or flags['vague']:
                return f"4주 후 {short} 역량을 활용해 **어떤 행동을 직접 수행**하고 싶나요?{ref}"
            if not flags['result']:
                return '그 행동을 수행한 뒤 **보여줄 수 있는 결과물**은 무엇인가요? (표, 보고서, 기획안 등)'
            if not flags['measure']:
                return '목표를 달성했다는 것을 **무엇으로 확인**할 수 있나요? 횟수·개수·검토 기준 등을 생각해 보세요.'
            return '지금 정한 목표가 4주 안에 현실적으로 가능한가요? 시간이 부족하면 어느 부분을 줄일 수 있을까요?'
        if qid == 'Q09':
            if not flags['action'] or flags['vague']:
                return f"강의 듣기에서 끝나지 않도록, **직접 해볼 실습 행동**은 무엇인가요?{ref}"
            if not flags['result']:
                return '활동을 마친 뒤 어떤 기록이나 산출물이 남을까요?'
            return '이 활동은 앞에서 세운 목표에 어떻게 연결되나요? 필요한 선행 연습은 없나요?'
        if qid == 'Q10':
            if not flags['time']:
                return f"첫 활동을 **몇 주차, 무슨 요일**에 시작할 수 있나요?{ref}"
            if not flags['measure']:
                return '매번 몇 분 또는 몇 시간씩 실행할 수 있나요? 시험·과제 일정과 겹치지 않나요?'
            return '계획을 실행하지 못하는 주가 생긴다면, 최소한으로 유지할 활동은 무엇인가요?'
        if qid == 'Q13':
            return f"지금 20분만 쓸 수 있다면, 자료 찾기·도구 열기·첫 초안 중 **무엇부터 시작**하겠나요?{ref}"
        return '가장 작은 실행 행동 하나를 골라볼까요?'

    if example and qid in ('Q05','Q07','Q09'):
        return (f"예시: **{example.get('title', '작은 학습 활동')}** — "
                f"{example.get('action', '')} \n\n이 예시를 복사하지 말고 자신의 시간·경험에 맞게 어떻게 바꿀지 생각해 보세요.")
    second = {
        'Q03': f"{short}을 활용해 10분 안에 시도할 수 있는 활동을 한 가지 떠올리고, 어느 부분까지 혼자 해낼 수 있을지 적어보세요.",
        'Q04': '문제가 시작·실행·검증 중 한 단계에 있다면, 그 단계에서 필요한 도움이나 도구는 무엇인가요?',
        'Q05': '중요도와 실행 가능성, 두 가지 기준으로 어려움 한 가지를 비교해 본다면 무엇을 선택할까요?',
        'Q07': '예: 공개 자료 3건을 비교하고 결과를 한 쪽 표로 정리해, 내가 정한 2가지 기준으로 확인하기. 내 목표에서는 무엇을 바꾸면 좋을까요?',
        'Q09': '자료 1개 찾아보기 → 작은 결과물 만들기 → 스스로 체크하기, 이 중 이번 주에 할 한 활동은 무엇인가요?',
        'Q10': '예: 화·목요일 30분씩 조사, 토요일 40분씩 초안 수정. 내 실제 시간표에는 어떻게 배치할 수 있나요?',
        'Q13': '예: 오늘 15분 동안 자료 1개를 찾고 제목을 메모하기. 내 계획의 첫 행동은 무엇인가요?',
    }
    return second.get(qid, '원하는 결과물을 하나 정하고 가장 작은 실행 행동부터 적어보세요.')


def render_unified_help(st, state, config, qid, ai_callback=None):
    """Single guidance panel for default, staged and optional API AI help."""
    q = config.get('questions', {}).get(qid, {})
    guided = qid in GUIDED_QIDS
    job = state.get('job_title', '')
    skill = state.get('skill', '')
    answer = state.get('answers', {}).get(qid, '')
    task = config.get('jobs_db', {}).get(state.get('job_category', ''), {}).get(job, {}).get('task', '')
    guide = WRITING_GUIDES.get(qid, {})

    with st.expander('도움받기 · 한 단계 더 생각해 보기 / AI 피드백 (선택)', expanded=False):
        st.caption(q.get('default_hint', '직접 수행할 수 있는 작은 행동부터 생각해 보세요.'))
        if guide.get('deep_q'):
            st.markdown(f"**한 단계 더 생각해 보기:** {guide['deep_q']}")
        if not guided:
            return

        import hashlib
        signature = hashlib.sha1(f'{job}::{skill}::{qid}'.encode('utf-8')).hexdigest()[:12]
        stage_key = f'ongil_hint_stage_{qid}_{signature}'
        ai_key = f'{qid}_{signature}'
        left, right = st.columns(2)
        with left:
            first_clicked = st.button('1차 · 질문 받기', key=f'ongil_first_{ai_key}', use_container_width=True)
        with right:
            second_clicked = st.button('2차 · 예시 보기', key=f'ongil_second_{ai_key}', use_container_width=True)
        if first_clicked:
            st.session_state[stage_key] = 1
        if second_clicked:
            st.session_state[stage_key] = 2
        stage = st.session_state.get(stage_key, 0)
        if stage:
            examples, _ = examples_for(job, skill, task)
            prompt = make_scaffold(qid, answer, job, skill, stage=stage,
                                   example=examples[0] if stage == 2 and examples else None,
                                   context=state.get('answers', {}))
            st.info(prompt)
            st.caption('규칙 기반 도움말입니다. 역량의 실제 수준을 판정한 결과가 아니며, 답을 복사할 필요도 없어요.')

        api_key = state.get('openai_api_key', '').strip()
        if ai_callback and q.get('ai_prompt'):
            st.divider()
            if api_key:
                st.caption('아래 버튼을 누를 때에만 현재 문항과 관련 이전 답변이 외부 AI API로 전송됩니다. 매번 잘한 점 1개·가장 중요한 개선점 1개·수정 질문 1개를 제시해요.')
                if st.button('AI 피드백 받기 · 잘한 점 / 개선점 / 수정 질문 (선택)', key=f'ongil_ai_{ai_key}', use_container_width=True):
                    with st.spinner('목표 레벨과 작성 내용을 바탕으로 AI 피드백을 준비하고 있습니다...'):
                        reply = ai_callback(qid, job, skill, answer, api_key)
                    state.setdefault('ai_hints', {})[ai_key] = {
                        'answer': answer,
                        'feedback': reply,
                    }
                cached = state.get('ai_hints', {}).get(ai_key)
                if isinstance(cached, dict):
                    if cached.get('answer') == answer:
                        fb = cached.get('feedback') if 'feedback' in cached else cached.get('message', '')
                        render_ai_feedback_card(st, fb, title=f'AI 피드백 ({q.get("label", qid)})')
                    else:
                        st.caption('답변이 수정되어 이전 AI 피드백은 숨겼어요. 필요하면 다시 받아 보세요.')
            else:
                st.caption('AI 피드백은 선택 기능입니다. API Key가 없어도 작성 기준·예시·1~2차 질문을 모두 사용할 수 있습니다.')

        if stage or isinstance(state.get('ai_hints', {}).get(ai_key), dict):
            choice = st.radio('힌트 활용 방식', ['참고하여 내가 직접 수정하기', '내 답변 유지하기', '다른 관점으로 생각하기'],
                              key=f'ongil_hint_choice_{ai_key}')
            if choice == '다른 관점으로 생각하기':
                st.caption('예상보다 시간이 절반만 있다면 어느 활동을 먼저 남기겠나요?')
            elif choice == '참고하여 내가 직접 수정하기':
                st.caption('위 입력칸에서 내 말로 수정해 보세요. 자동으로 답변을 바꾸지는 않습니다.')


def render_stage_scaffold(st, state, config, qid):
    """Backward-compatible entry point; prefer render_unified_help."""
    return render_unified_help(st, state, config, qid)


def render_linkareer_panel(st, state, config):
    job=state.get('job_title','')
    skill=state.get('skill','')
    task=config.get('jobs_db', {}).get(state.get('job_category',''),{}).get(job,{}).get('task','')
    cards, _=examples_for(job,skill,task)
    words=[]
    for card in cards[:3]:
        words.extend(card.get('external_search_keywords',[]))
    if not words:
        words=[job,skill.split('›')[-1].strip()]
    words=list(dict.fromkeys(words))[:4]
    with st.expander('관련 대외활동·프로젝트 찾기 (선택)',expanded=False):
        st.write('다음 키워드로 링커리어에서 공고를 찾아 목표에 맞는지 확인해 보세요.')
        st.write(' · '.join(words))
        st.markdown(f'[링커리어 대외활동 목록 열기]({LINKAREER_ACTIVITY_URL})')
        st.caption('실시간 공고를 수집하거나 마감일을 검증한 추천은 아닙니다. 공고 원문에서 조건·일정·개인정보 요청을 확인해 주세요.')
        st.text_input('관심 있는 활동 링크를 기록해 두기 (선택)',key='saved_activity_url_v7',
                      placeholder='https://linkareer.com/...')
        st.text_area('이 활동이 나의 목표에 맞는 이유 (선택)',key='saved_activity_reason_v7',height=75)


def render_plan_summary_cards(st,state):
    a=state.get('answers',{})
    blocks=[('현재와 개선할 점','Q05'),('4주 목표·완료 기준','Q07'),
            ('학습 활동','Q09'),('일정','Q10')]
    columns=st.columns(2)
    for i,(title,qid) in enumerate(blocks):
        with columns[i%2]:
            with st.container(border=True):
                st.markdown(f'**{title}**')
                st.write(a.get(qid,'').strip() or '아직 작성하지 않았어요.')
    st.caption('위 내용은 자동 채점이 아니라 작성한 내용을 요약한 것입니다.')


def render_ethics_disclosure(st):
    st.info('이 서비스는 진로 적합성을 판정하지 않습니다. 제안·예시는 직접 검토하고 수정할 수 있습니다.')
    st.caption('실명·학번·연락처 등 개인정보를 입력하지 마세요. API Key를 통한 AI 기능은 외부 서비스로 학습 답변을 전송할 수 있으므로 사용 전 전송 내용을 확인하세요. 이 시연에서는 저장·보유·삭제 정책이 실제 서비스 운영 시 별도 확정되어야 합니다.')
