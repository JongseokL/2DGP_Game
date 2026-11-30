"""스테이지 시작 연출. 시작 지급액은 확정 전까지 None으로 둔다."""
import math
import os
from pathlib import Path
from pico2d import (load_font, load_image, get_canvas_width, get_canvas_height,
                    get_events, clear_canvas, update_canvas, draw_rectangle,
                    SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE)
import game_framework
import session_state
from car import Car

START_BONUS = None
BONUS_DURATION = 2.0
INTRO_DURATION = 5.5
elapsed = 0.0
initial_currency = 0
bonus = 0
transitioned = False
player = police = heading = font = small = None

def init():
    global elapsed, initial_currency, bonus, transitioned, player, police, heading, font, small
    elapsed=0.0;transitioned=False
    initial_currency=session_state.currency
    bonus=START_BONUS if type(START_BONUS) is int and START_BONUS>0 else 0
    player=Car(session_state.engine_level)
    police=load_image(str(Path(__file__).resolve().parent/'assets/images/vehicles/police_compact_sheet_v1.png'))
    path=str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf')
    heading=load_font(path,46);font=load_font(path,30);small=load_font(path,20)

def handle_events():
    for event in get_events():
        if event.type==SDL_QUIT:
            game_framework.quit();return
        if event.type==SDL_KEYDOWN and event.key==SDLK_ESCAPE:
            import hub_mode
            game_framework.change_mode(hub_mode);return

def update():
    global elapsed, transitioned
    elapsed += game_framework.frame_time
    if elapsed>=INTRO_DURATION and not transitioned:
        transitioned=True
        import play_mode
        # 연출 취소로 보상을 반복 수령하지 않도록 실제 주행 진입 시 한 번 지급한다.
        session_state.currency += bonus
        play_mode.engine_level=session_state.engine_level
        game_framework.change_mode(play_mode)

def draw_player(x,y):
    if player.vehicle_model=='van':
        crop=(492,35,270,552);width,height=37,76
    else:
        crop=(418,0,418,627);width,height=56,86
    player.image.clip_composite_draw(*crop,-math.pi/2,'',x,y,width,height)

def render():
    w,h=get_canvas_width(),get_canvas_height()
    clear_canvas();draw_rectangle(0,0,w,h,0,0,0,filled=True)
    # 첫 장면: 금액 숫자가 올라가면서 합계로 이동한다.
    progress=min(1.0,elapsed/BONUS_DURATION)
    counted=round(bonus*(1-(1-progress)**3))
    if elapsed<BONUS_DURATION:
        draw_rectangle(w*.16,h*.59,w*.84,h*.67,35,125,155,filled=True)
        draw_rectangle(w*.14,h*.44,w*.86,h*.59,24,27,32,filled=True)
        font.draw(w*.21,h*.62,'STAGE START BONUS',(235,245,255))
        text='지급액 미정' if START_BONUS is None else f'+ ${counted:,}'
        heading.draw(w*.23,h*.51+math.sin(progress*math.pi)*12,text,(255,215,105))
        small.draw(w*.16,h*.35,f'보유 ${initial_currency:,}',(170,180,190))
        if bonus:small.draw(w*.54,h*.35,f'→ ${initial_currency+counted:,}',(245,245,245))
        draw_player(w*(.22+.55*progress),h*.24)
    else:
        chase=elapsed-BONUS_DURATION
        controls='W / A / S / D' if session_state.control_scheme=='wasd' else '방향키 ↑ ↓ ← →'
        small.draw(w*.16,h*.84,f'이동  {controls}     브레이크  '+('S' if session_state.control_scheme=='wasd' else '↓'),(220,225,235))
        small.draw(w*.16,h*.79,'오일 O    지뢰 I    총알 P    |    ESC 돌아가기',(180,190,200))
        draw_rectangle(w*.15,h*.61,w*.85,h*.71,35,39,45,filled=True)
        heading.draw(w*.34,h*.65,'GET READY!' if chase<2.7 else 'GO!',(255,215,100))
        # 오른쪽으로 달아나는 플레이어와 서로 다른 간격으로 따라오는 경찰차.
        depart=max(0,chase-2.7)*w*.8
        px=w*.72+math.sin(chase*2.8)*w*.025+depart
        py=h*.42+math.sin(chase*3.2)*h*.04
        draw_player(px,py)
        for i in range(7):
            x=w*(.12+(i%3)*.17)+math.sin(chase*3+i)*w*.025+depart
            y=h*(.25+(i%3)*.08)+math.sin(chase*3.2+i*.7)*h*.025
            if i>=3:y-=h*.08
            if i>=6:y+=h*.25
            frame=0 if int(chase*8+i)%2==0 else 2
            police.clip_composite_draw(frame*418,627,418,627,-math.pi/2,'',x,y,53,81)
            light=(255,50,65) if frame==0 else (50,135,255)
            draw_rectangle(x-4,y-3,x+4,y+3,*light,filled=True)
        small.draw(w*.16,h*.12,'경찰의 추격을 피해 목적지까지 달리세요.',(160,170,185))
    update_canvas()

def finish():
    global player,police,heading,font,small
    player=police=heading=font=small=None
