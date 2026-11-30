import io
import os
import pickle
from pathlib import Path
import session_state

SAVE_PATH = Path(__file__).resolve().parent / 'saves' / 'progress.pkl'
FIELDS = ('engine_level', 'reputation', 'currency', 'control_scheme',
          'sound_volume', 'vehicle_color', 'vehicle_model')
load_message = ''

class DataUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if module == 'save_game' and name == 'GameSave':
            return GameSave
        raise pickle.UnpicklingError('Unsupported save object')

def validate(data):
    if type(data) is not dict or data.get('version') != 1:
        raise ValueError('Unsupported save format')
    values = data['state']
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
    return values


class GameSave:
    """게임 진행과 설정만 보관하는 저장용 객체."""

    def __init__(self):
        for key in FIELDS:
            setattr(self, key, getattr(session_state, key))

    def __getstate__(self):
        # pickle.dump가 자동 호출한다. 임시 속성 등이 추가되어도 저장하지 않는다.
        data = {'version': 1, 'state': {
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


def save():
    data = GameSave()
    data.__getstate__()  # 파일을 열기 전에 저장할 값을 검증한다.
    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = SAVE_PATH.with_suffix('.tmp')
    try:
        with temporary.open('wb') as stream:
            pickle.dump(data, stream, protocol=pickle.HIGHEST_PROTOCOL)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, SAVE_PATH)
    finally:
        if temporary.exists():
            temporary.unlink()

def load():
    global load_message
    if not SAVE_PATH.exists():
        return False
    try:
        with SAVE_PATH.open('rb') as stream:
            raw = stream.read(65537)
        if len(raw) > 65536:
            raise ValueError('Oversized save')
        saved = DataUnpickler(io.BytesIO(raw)).load()
        if type(saved) is dict:
            # 기존 딕셔너리 형식의 저장 파일도 계속 불러온다.
            legacy = GameSave.__new__(GameSave)
            legacy.__setstate__(saved)
            saved = legacy
        if type(saved) is not GameSave:
            raise ValueError('Invalid save object')
        saved.__getstate__()
    except (OSError, ValueError, TypeError, KeyError, EOFError, pickle.UnpicklingError):
        load_message = '저장 파일을 불러오지 못했습니다. 기본 상태로 시작합니다.'
        return False
    saved.apply()
    load_message = '저장한 게임을 불러왔습니다.'
    return True
