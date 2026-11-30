import io
import os
import pickle
from pathlib import Path
import session_state

SAVE_PATH = Path(__file__).resolve().parent / 'saves' / 'progress.pkl'
FIELDS = ('engine_level', 'reputation', 'currency', 'control_scheme',
          'sound_volume', 'vehicle_color', 'vehicle_model', 'owned_vehicles', 'cleared_stages', 'hired_agents', 'owned_weapons', 'equipped_weapon')
load_message = ''
active_slot = 1

class DataUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module == 'save_game' and name == 'GameSave':
            return GameSave
        raise pickle.UnpicklingError('Unsupported save object')

def validate(data):
    if type(data) is not dict or data.get('version') not in (1, 2, 3, 4):
        raise ValueError('Unsupported save format')
    values = data['state']
    if type(values) is dict and data['version'] == 1:
        values = dict(values)
        # 기존 저장에는 소유 목록이 없으므로 기본 밴과 선택된 차량을 보존한다.
        if 'owned_vehicles' not in values:
            model = values.get('vehicle_model')
            values['owned_vehicles'] = ('van',) if model == 'van' else ('van', model)
    if type(values) is dict and data['version'] < 3:
        values = dict(values)
        values.setdefault('cleared_stages', ())
        values.setdefault('hired_agents', ())
    if type(values) is dict and data['version']<4:
        values=dict(values)
        values.setdefault('owned_weapons', ())
        values.setdefault('equipped_weapon', None)
    if type(values) is not dict or set(values) != set(FIELDS):
        raise ValueError('Invalid save fields')
    for key, low, high in [('engine_level',1,10), ('sound_volume',0,100),
                           ('currency',0,10**18), ('reputation',0,10**18)]:
        if type(values[key]) is not int or not low <= values[key] <= high:
            raise ValueError('Invalid '+key)
    for key, allowed in {
        'control_scheme': ('arrows','wasd'),
        'vehicle_color': ('black','red','pink','white','gold','silver','blue'),
        'vehicle_model': ('van','luxury_sedan','sports_car_01','sports_car_02')}.items():
        if values[key] not in allowed:
            raise ValueError('Invalid '+key)
    owned = values['owned_vehicles']
    allowed_models = ('van','luxury_sedan','sports_car_01','sports_car_02')
    if (type(owned) is not tuple or not 1 <= len(owned) <= 4
            or any(type(model) is not str or model not in allowed_models for model in owned)
            or len(set(owned)) != len(owned) or 'van' not in owned
            or values['vehicle_model'] not in owned):
        raise ValueError('Invalid vehicle ownership')
    cleared = values['cleared_stages']
    agents = values['hired_agents']
    if (type(cleared) is not tuple or len(cleared)>10
            or any(type(n) is not int or not 1<=n<=10 for n in cleared)
            or len(set(cleared))!=len(cleared)):
        raise ValueError('Invalid cleared stages')
    if type(agents) is not tuple or agents not in ((), ('city',), ('city','desert'), ('city','desert','rural')):
        raise ValueError('Invalid agents')
    owned_weapons=values['owned_weapons']
    if (type(owned_weapons) is not tuple or len(owned_weapons)>4
            or any(type(k) is not str or k not in ('oil','gun','mine','cannon') for k in owned_weapons)
            or len(set(owned_weapons))!=len(owned_weapons)
            or (values['equipped_weapon'] is not None and values['equipped_weapon'] not in owned_weapons)):
        raise ValueError('Invalid weapon ownership')
    return values


class GameSave:
    """게임 진행과 설정만 보관하는 저장용 객체."""

    def __init__(self):
        for key in FIELDS:
            setattr(self, key, getattr(session_state, key))

    def __getstate__(self):
        # pickle.dump가 자동 호출한다. 임시 속성 등이 추가되어도 저장하지 않는다.
        data = {'version': 4, 'state': {
            'owned_weapons': self.owned_weapons,
            'equipped_weapon': self.equipped_weapon,
            'cleared_stages': self.cleared_stages,
            'hired_agents': self.hired_agents,
            'owned_vehicles': self.owned_vehicles,
            'currency': self.currency,
            'reputation': self.reputation,
            'vehicle_model': self.vehicle_model,
            'vehicle_color': self.vehicle_color,
            'engine_level': self.engine_level,
            'control_scheme': self.control_scheme,
            'sound_volume': self.sound_volume,
        }}
        validate(data)
        return data

    def __setstate__(self, data):
        # pickle.load는 __init__ 대신 이 메서드로 검증된 정보만 복원한다.
        self.__dict__.update(validate(data))

    def apply(self):
        values = validate(self.__getstate__())
        for key, value in values.items():
            setattr(session_state, key, value)


def slot_path(slot, reading=False):
    if type(slot) is not int or slot not in (1,2,3):
        raise ValueError('Invalid save slot')
    path = SAVE_PATH.parent / f'slot_{slot}.pkl'
    # 최초 저장 파일은 슬롯 1의 이전 데이터로 취급한다.
    if reading and slot == 1 and not path.exists() and SAVE_PATH.exists():
        return SAVE_PATH
    return path

def read_slot(slot):
    with slot_path(slot, reading=True).open('rb') as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError('Oversized save')
    saved = DataUnpickler(io.BytesIO(raw)).load()
    if type(saved) is dict:
        legacy = GameSave.__new__(GameSave)
        legacy.__setstate__(saved)
        saved = legacy
    if type(saved) is not GameSave:
        raise ValueError('Invalid save object')
    saved.__getstate__()
    return saved

def slot_summary(slot):
    try:
        saved = read_slot(slot)
    except FileNotFoundError:
        return '비어 있음'
    except (OSError, ValueError, TypeError, KeyError, EOFError, pickle.UnpicklingError):
        return '불러올 수 없는 저장 파일'
    names = {'van':'기본 밴','luxury_sedan':'고급 세단',
             'sports_car_01':'스포츠카 1','sports_car_02':'스포츠카 2'}
    return f'{names[saved.vehicle_model]} / 엔진 Lv.{saved.engine_level} / ${saved.currency:,}'

def save(slot=None):
    global active_slot
    slot = active_slot if slot is None else slot
    path = slot_path(slot)
    data = GameSave()
    data.__getstate__()
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    try:
        with temporary.open('wb') as stream:
            pickle.dump(data, stream, protocol=pickle.HIGHEST_PROTOCOL)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        active_slot = slot
    finally:
        if temporary.exists():
            temporary.unlink()

def load(slot=1):
    global load_message, active_slot
    try:
        saved = read_slot(slot)
    except FileNotFoundError:
        load_message = '빈 슬롯입니다. 다른 슬롯을 선택하세요.'
        return False
    except (OSError, ValueError, TypeError, KeyError, EOFError, pickle.UnpicklingError):
        load_message = '불러오지 못했습니다. 다른 슬롯을 선택하세요.'
        return False
    saved.apply()
    active_slot = slot
    load_message = f'슬롯 {slot}의 게임을 불러왔습니다.'
    return True


def delete_slot(slot):
    """선택한 슬롯만 삭제한다. 현재 플레이 중인 상태는 변경하지 않는다."""
    path = slot_path(slot)
    # 슬롯 1의 옛 파일이 다시 나타나지 않도록 이전 형식도 함께 제거한다.
    # 이전 파일부터 지워야 실패했을 때 현재 슬롯 파일이 보존된다.
    if slot == 1:
        SAVE_PATH.unlink(missing_ok=True)
    path.unlink(missing_ok=True)
