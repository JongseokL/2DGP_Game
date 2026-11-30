"""누적 명성: 고용에 소비하지 않는 스테이지 진행 자격 수치."""
import session_state

REPUTATION_REWARDS = {stage: stage*10 for stage in range(1,11)}

class StageReputation:
    def __init__(self, stage):
        if stage not in REPUTATION_REWARDS:
            raise ValueError('Unknown stage')
        self.stage = stage
        self.awarded = False

    def complete(self):
        if self.awarded:
            return 0
        reward = REPUTATION_REWARDS[self.stage]
        session_state.reputation += reward
        if self.stage not in session_state.cleared_stages:
            session_state.cleared_stages = tuple(sorted(session_state.cleared_stages+(self.stage,)))
        self.awarded = True
        return reward
