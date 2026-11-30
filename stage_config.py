# 스테이지 1: 기본 왕복 8차로 맵과 기존 교차로.
STAGE_NUMBER = 1
STAGE_NAME = '기본 도로'
START_REWARD = 10_000
POLICE_MIN = 2
POLICE_MAX = 2

POLICE_ENGINE_LEVEL = 1

POLICE_SPEED_MULTIPLIER = 1.1
POLICE_REACTION_DELAY = 0.15


STAGE_SETTINGS = {
    1: {'name':'기본 도로', 'reward':10_000, 'police_count':2, 'engine_level':1},
    2: {'name':'기본 도로', 'reward':20_000, 'police_count':3, 'engine_level':2},
}

def select_stage(number):
    global STAGE_NUMBER, STAGE_NAME, START_REWARD, POLICE_MIN, POLICE_MAX, POLICE_ENGINE_LEVEL
    settings = STAGE_SETTINGS[number]
    STAGE_NUMBER = number
    STAGE_NAME = settings['name']
    START_REWARD = settings['reward']
    POLICE_MIN = POLICE_MAX = settings['police_count']
    POLICE_ENGINE_LEVEL = settings['engine_level']
