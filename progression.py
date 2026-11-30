"""명성 자격, 에이전트 고용과 순차 스테이지 해금."""
import session_state as state

AGENTS = (
    ('city', '윤서진', '도시 정보 브로커', 60, 4),
    ('desert', '카림 하산', '사막 운송 중개인', 150, 6),
    ('rural', '한도윤', '시골 밀수 경로 안내인', 280, 8),
)

def hire_reason(index):
    key, name, role, required, first = AGENTS[index]
    if key in state.hired_agents:return '고용 완료'
    if index and AGENTS[index-1][0] not in state.hired_agents:return '이전 에이전트 고용 필요'
    if state.reputation < required:return f'명성 {required} 필요'
    return ''

def hire(index):
    if not 0 <= index < len(AGENTS) or hire_reason(index):return False
    state.hired_agents += (AGENTS[index][0],)
    return True

def lock_reason(stage):
    for key, name, role, required, first in reversed(AGENTS):
        if stage >= first:
            if key not in state.hired_agents:return f'{name} 고용 필요'
            break
    if stage > 1 and stage-1 not in state.cleared_stages:return f'스테이지 {stage-1} 클리어 필요'
    return ''

def unlocked(stage):
    return 1 <= stage <= 10 and not lock_reason(stage)
