"""스테이지 1 시작 보상과 추격 준비 연출."""
import math
import random
import stage_config
import os
from pathlib import Path
from pico2d import (load_font, load_image, get_canvas_width, get_canvas_height,
                    get_events, clear_canvas, update_canvas, draw_rectangle,
                    SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE)
import game_framework
import session_state
from car import Car

START_BONUS = stage_config.START_REWARD
police_count = 1
BONUS_DURATION = 2.0
INTRO_DURATION = 4.8
elapsed = 0.0
initial_currency = 0
bonus = 0
transitioned = False
player = police = police_bus = heading = font = small = None

def init():
    global elapsed, initial_currency, bonus, transitioned, player, police, police_bus, heading, font, small
    global police_count, START_BONUS
    START_BONUS = stage_config.START_REWARD
    police_count=random.randint(stage_config.POLICE_MIN,stage_config.POLICE_MAX)
    elapsed=0.0;transitioned=False
    initial_currency=session_state.currency
    bonus=START_BONUS if type(START_BONUS) is int and START_BONUS>0 else 0
    player=Car(session_state.engine_level)
    police=load_image(str(Path(__file__).resolve().parent/'assets/images/vehicles/police_compact_sheet_v1.png'))
    police_bus=load_image(str(Path(__file__).resolve().parent/'assets/images/vehicles/police_bus_sheet_v1.png'))
    path=str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf')
    heading=load_font(path,44);font=load_font(path,28);small=load_font(path,17)

def handle_events():
    for event in get_events():
        if event.type==SDL_QUIT:
            game_framework.quit();return
        if event.type==SDL_KEYDOWN and event.key==SDLK_ESCAPE:
            import stage_select
            game_framework.change_mode(stage_select);return

def update():
    global elapsed, transitioned
    elapsed += game_framework.frame_time
    if elapsed>=INTRO_DURATION and not transitioned:
        transitioned=True
        import play_mode
        # 연출 취소로 보상을 반복 수령하지 않도록 실제 주행 진입 시 한 번 지급한다.
        session_state.currency += bonus
        play_mode.engine_level=session_state.engine_level
        play_mode.police_count=police_count
        game_framework.change_mode(play_mode)

def smooth(value):
    value = max(0.0, min(1.0, value))
    return value * value * (3.0 - 2.0 * value)


def centered(face, size, text, y, color):
    # 짧은 한글/영문 제목을 화면 중심에 맞춘다.
    units = sum(1.0 if ord(char) > 127 else .56 for char in text)
    face.draw((get_canvas_width() - units * size) / 2, y, text, color)


def tint(color, opacity):
    return tuple(round(component * max(0.0, min(1.0, opacity))) for component in color)


def draw_player(x, y):
    if player.vehicle_model == 'van':
        crop = (492, 35, 270, 552)
        width, height = 36, 74
    else:
        crop = (418, 0, 418, 627)
        width, height = 49, 82
    player.image.clip_composite_draw(*crop, -math.pi/2, '', x, y, width, height)


def render():
    w, h = get_canvas_width(), get_canvas_height()
    clear_canvas()
    draw_rectangle(0, 0, w, h, 0, 0, 0, filled=True)
    # 검은 바탕, 흰 제목, 금색 강조선만 사용한다.
    if elapsed < BONUS_DURATION:
        alpha = smooth(elapsed / .35) * (1 - smooth((elapsed - 1.65) / .35))
        counted = round(bonus * smooth((elapsed - .3) / 1.1))
        title = '시작 지원금' if bonus else '보유 금액'
        amount = f'+ ${counted:,}' if bonus else f'${initial_currency:,}'
        centered(small, 17, title, h*.65, tint((145,151,160), alpha))
        centered(heading, 44, amount, h*.56, tint((245,245,245), alpha))
        draw_rectangle(w*.47, h*.49, w*.53, h*.492,
                       *tint((228,180,82), alpha), filled=True)
        if bonus:
            centered(small, 17, f'보유 ${initial_currency+counted:,}', h*.43,
                     tint((145,151,160), alpha))
    else:
        chase = elapsed - BONUS_DURATION
        alpha = smooth(chase / .3) * (1 - smooth((chase - 2.35) / .45))
        centered(small, 17, f'STAGE {stage_config.STAGE_NUMBER:02d} · {stage_config.STAGE_NAME}', h*.70, tint((228,180,82), alpha))
        title = '출발 준비' if chase < 2.05 else '출발'
        centered(heading, 44, title, h*.61, tint((245,245,245), alpha))
        controls = 'WASD' if session_state.control_scheme == 'wasd' else '방향키'
        centered(small, 17, f'{controls} 이동   /   O · I · P 무기', h*.22,
                 tint((125,132,143), alpha))
    # 화면 왼쪽에서 진입해 대열을 유지하다가 함께 오른쪽으로 가속한다.
    entry = smooth((elapsed - .15) / 1.05)
    exit_progress = max(0.0, (elapsed - 3.85) / .95)
    offset = -(1-entry)*w*.95 + exit_progress**2*w*1.05
    lane = h*.36
    # 속도선은 차량 뒤의 짧은 선으로만 표현한다.
    for i in range(8):
        x = w*.18 + ((i*83 - elapsed*130) % (w*.61))
        y = lane - h*.07 if i % 2 else lane + h*.07
        draw_rectangle(x, y, x+18, y+1, 23,27,33, filled=True)
    draw_player(w*.70+offset, lane)
    for i, (x, y) in enumerate(((.51,.36), (.34,.41), (.20,.31), (.48,.47), (.32,.28), (.56,.28))[:police_count-stage_config.POLICE_BUS_COUNT]):
        # 시트의 실제 경광등 프레임 사용. 별도 색 사각형은 덧그리지 않는다.
        frame = 0 if int(elapsed*5+i)%2 == 0 else 2
        left = 99 if frame == 0 else 884
        police.clip_composite_draw(left, 677, 270, 552,
                                   -math.pi/2, '', w*x+offset, h*y, 32,69)
    for bus_index in range(stage_config.POLICE_BUS_COUNT):
        left=140 if int(elapsed*5+bus_index)%2==0 else 910
        bus_y=h*(.48-.10*bus_index) if stage_config.POLICE_BUS_COUNT>=4 else h*(.41-.12*bus_index)
        police_bus.clip_composite_draw(left,635,200,610,-math.pi/2,'',w*.10+offset,bus_y,26,86)
    centered(small, 17, 'ESC  돌아가기', h*.08, (75,81,90))
    update_canvas()


def finish():
    global player,police,police_bus,heading,font,small
    player=police=police_bus=heading=font=small=None
