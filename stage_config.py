# 스테이지 1: 기본 왕복 8차로 맵과 기존 교차로.
STAGE_NUMBER = 1
STAGE_NAME = '기본 도로'
START_REWARD = 10_000
POLICE_MIN = 2
POLICE_MAX = 2

POLICE_ENGINE_LEVEL = 1
POLICE_BUS_COUNT = 0

POLICE_SPEED_MULTIPLIER = 1.1
POLICE_REACTION_DELAY = 0.15


STAGE_SETTINGS = {
    1: {'name':'기본 도로', 'reward':10_000, 'police_count':2, 'engine_level':1},
    2: {'name':'기본 도로', 'reward':20_000, 'police_count':3, 'engine_level':2},
    3: {'name':'기본 도로', 'reward':30_000, 'police_count':3, 'bus_count':1, 'engine_level':3},
    4: {'name':'도시 도로', 'map':'city', 'reward':50_000, 'police_count':5, 'bus_count':1, 'engine_level':4},
    5: {'name':'도시 도로', 'map':'city', 'reward':70_000, 'police_count':5, 'bus_count':2, 'engine_level':5},
    6: {'name':'사막 도로', 'map':'desert', 'reward':80_000, 'police_count':5, 'bus_count':3, 'engine_level':6},
    7: {'name':'사막 도로', 'map':'desert', 'reward':100_000, 'police_count':6, 'bus_count':3, 'engine_level':7, 'oncoming_only':True},
    8: {'name':'시골 도로', 'map':'rural', 'reward':120_000, 'police_count':5, 'bus_count':2, 'engine_level':8},
    9: {'name':'시골 도로', 'map':'rural', 'reward':150_000, 'police_count':5, 'bus_count':3, 'engine_level':9},
    10: {'name':'시골 도로', 'map':'rural', 'reward':200_000, 'police_count':6, 'bus_count':4, 'engine_level':10, 'roadblocks':True},
}

def select_stage(number):
    global STAGE_NUMBER, STAGE_NAME, START_REWARD, POLICE_MIN, POLICE_MAX, POLICE_ENGINE_LEVEL, POLICE_BUS_COUNT
    settings = STAGE_SETTINGS[number]
    STAGE_NUMBER = number
    STAGE_NAME = settings['name']
    START_REWARD = settings['reward']
    POLICE_BUS_COUNT = settings.get('bus_count',0)
    POLICE_MIN = POLICE_MAX = settings['police_count']+POLICE_BUS_COUNT
    POLICE_ENGINE_LEVEL = settings['engine_level']


MAP_ASSETS = {
    'rural': ('road_rural_4lane_v1.png', 'road_rural_intersection_v1.png'),
    'desert': ('road_desert_8lane_v1.png', 'road_desert_intersection_v1.png'),
    'basic': ('road_two_way_8lane_ground_detail_v2.png', 'road_intersection_matched_v2.png'),
    'city': ('road_city_8lane_v1.png', 'road_city_intersection_v1.png'),
}

def map_assets(number=None):
    settings = STAGE_SETTINGS[STAGE_NUMBER if number is None else number]
    return MAP_ASSETS[settings.get('map', 'basic')]


def lane_centers(direction):
    # 원본 1448px 맵에서 측정한 차선 중앙 위치.
    if STAGE_SETTINGS[STAGE_NUMBER].get('map') == 'rural':
        return (794, 934) if direction == 1 else (515, 655)
    return (856, 981, 1113, 1247) if direction == 1 else (201, 336, 468, 592)
