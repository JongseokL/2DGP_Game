"""차량 색상과 무관하게 차종별 검게 탄 이미지를 공유한다.
파괴 판정 코드에서 mark_destroyed(vehicle)를 호출하면 기존 draw 경로가 전환된다.
체력, 피해량, 게임 오버 규칙은 이 이미지 모듈에서 결정하지 않는다.
"""
import json
import math
from pathlib import Path
from pico2d import load_image

ROOT = Path(__file__).resolve().parent/'assets/images/wrecks'
_images = {}
_clips = None
_civilian_types = {}

def register_civilian(image, filename):
    for kind in ('car_01','compact','sedan','suv','truck'):
        if filename.startswith('civilian_'+kind+'_'):
            _civilian_types[id(image)] = 'civilian_'+kind
            return
    raise ValueError('Unknown civilian type: '+filename)

def kind_for(car):
    if hasattr(car, 'vehicle_model'):return None
    if hasattr(car, 'vehicle_kind'):
        return 'police_'+car.vehicle_kind
    if getattr(car, 'is_roadblock', False):return 'police_bus'
    return _civilian_types.get(id(car.image))

def mark_destroyed(car):
    if kind_for(car) is None:raise ValueError('Unregistered vehicle')
    car.destroyed = True

def draw_if_destroyed(car, angle=0.0):
    global _clips
    if hasattr(car, 'vehicle_model') or not getattr(car, 'destroyed', False):return False
    kind=kind_for(car)
    if kind is None:raise ValueError('Unregistered destroyed vehicle')
    if _clips is None:_clips=json.loads((ROOT/'clips.json').read_text(encoding='utf-8'))
    if kind not in _images:_images[kind]=load_image(str(ROOT/(kind+'_burnt_v1.png')))
    if kind.startswith('civilian_') and not hasattr(car,'tile') and getattr(car,'direction',1)==-1:
        angle=math.pi
    _images[kind].clip_composite_draw(*_clips[kind],angle,'',car.x,car.y,car.width,car.height)
    return True
