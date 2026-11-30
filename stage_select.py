"""좌우 탐색형 스테이지 선택. 미구현 스테이지는 시작할 수 없다."""
import os
from pathlib import Path
from pico2d import (load_image, load_font, get_canvas_width, get_canvas_height,
    get_events, clear_canvas, update_canvas, draw_rectangle, SDL_QUIT,
    SDL_KEYDOWN, SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN, SDLK_LEFT, SDLK_RIGHT,
    SDLK_UP, SDLK_DOWN, SDLK_RETURN, SDLK_ESCAPE)
import game_framework
import stage_config
import progression
from stage_reputation import REPUTATION_REWARDS

STAGES = tuple({'number':number, 'name':stage_config.STAGE_SETTINGS.get(number, {}).get('name', '준비 중'),
                'unlocked':number in stage_config.STAGE_SETTINGS} for number in range(1,11))
selected = 0
focus = 'start'
preview = lock_image = title_font = font = small = None

def init():
    global preview,lock_image,title_font,font,small,focus
    root=Path(__file__).resolve().parent
    preview={number:load_image(str(root/'assets/images/maps'/stage_config.map_assets(number)[0]))
             for number in stage_config.STAGE_SETTINGS}
    lock_image=load_image(str(root/'assets/images/ui/stage_locked_v1.png'))
    path=str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf')
    title_font=load_font(path,38);font=load_font(path,26);small=load_font(path,18)
    focus='start'

def buttons():
    return {'left':(.04,.40,.12,.60),'right':(.88,.40,.96,.60),
            'start':(.55,.65,.81,.75),'back':(.06,.86,.25,.94)}

def hit_test(x,y):
    x,y=x/get_canvas_width(),y/get_canvas_height()
    return next((key for key,(l,t,r,b) in buttons().items() if l<=x<=r and t<=y<=b),None)

def activate(action):
    global selected,focus
    if action=='left':selected=max(0,selected-1)
    elif action=='right':selected=min(len(STAGES)-1,selected+1)
    elif action=='back':
        import hub_mode
        game_framework.change_mode(hub_mode);return True
    elif action=='start' and progression.unlocked(STAGES[selected]['number']):
        stage_config.select_stage(STAGES[selected]['number'])
        import stage_intro
        game_framework.change_mode(stage_intro);return True
    return False

def handle_events():
    global focus
    for event in get_events():
        action=None
        if event.type==SDL_QUIT:
            game_framework.quit();return
        if event.type==SDL_KEYDOWN:
            if event.key==SDLK_ESCAPE:action='back'
            elif event.key in (SDLK_LEFT,SDLK_RIGHT):
                action='left' if event.key==SDLK_LEFT else 'right'
                focus='start'
            elif event.key in (SDLK_UP,SDLK_DOWN):focus='back' if focus=='start' else 'start'
            elif event.key==SDLK_RETURN:action=focus
        elif event.type==SDL_MOUSEMOTION:
            focus=hit_test(event.x,event.y) or focus
        elif event.type==SDL_MOUSEBUTTONDOWN and event.button==1:
            action=hit_test(event.x,event.y)
        if action and activate(action):return

def update():pass

def render():
    w,h=get_canvas_width(),get_canvas_height()
    clear_canvas();draw_rectangle(0,0,w,h,10,14,20,filled=True)
    title_font.draw(w*.16,h*.88,'스테이지 선택',(245,245,245))
    small.draw(w*.16,h*.82,'PURSUIT  /  SELECT STAGE',(145,155,170))
    stage=STAGES[selected];unlocked=stage['unlocked'] and progression.unlocked(stage['number'])
    draw_rectangle(w*.15,h*.22,w*.85,h*.76,24,30,39,filled=True)
    if unlocked:
        # 원본의 가로세로 비율을 유지한 맵 미리보기.
        image=preview[stage['number']]
        pw=w*.34;ph=pw*image.h/image.w
        image.draw(w*.34,h*.50,pw,ph)
    else:
        lock_image.draw(w*.34,h*.51,w*.21,w*.21)
        small.draw(w*.28,h*.31,'LOCKED',(125,135,150))
    small.draw(w*.55,h*.69,f"STAGE {stage['number']:02d}",(230,185,80))
    title_font.draw(w*.55,h*.61,stage['name'],(245,245,245))
    if unlocked:
        small.draw(w*.55,h*.53,f"시작 보상  ${stage_config.STAGE_SETTINGS[stage['number']]['reward']:,}",(200,210,220))
        settings=stage_config.STAGE_SETTINGS[stage['number']]
        pursuit=f"소형 {settings['police_count']}대"
        if settings.get('bus_count',0):pursuit+=f" · 경찰 버스 {settings['bus_count']}대"
        small.draw(w*.55,h*.48,pursuit+' 추격',(160,175,190))
    else:
        small.draw(w*.55,h*.53,progression.lock_reason(stage['number']),(160,175,190))
    small.draw(w*.55,h*.42,f"완주 명성  +{REPUTATION_REWARDS[stage['number']]}",(230,185,80))
    labels={'left':'〈','right':'〉','start':'게임 시작' if unlocked else '잠김','back':'돌아가기'}
    for key,(l,t,r,b) in buttons().items():
        disabled=(key=='left' and selected==0) or (key=='right' and selected==len(STAGES)-1) or (key=='start' and not unlocked)
        active=focus==key and not disabled
        bg=(230,185,80) if active else (32,40,52)
        fg=(15,20,27) if active else (80,90,105) if disabled else (230,235,245)
        draw_rectangle(l*w,(1-b)*h,r*w,(1-t)*h,*bg,filled=True)
        font.draw((l+.018)*w,(1-(t+b)/2)*h,labels[key],fg)
    for index in range(len(STAGES)):
        x=w*(.5+(index-(len(STAGES)-1)/2)*.025)
        color=(230,185,80) if index==selected else (65,75,90)
        draw_rectangle(x-4,h*.16-3,x+4,h*.16+3,*color,filled=True)
    small.draw(w*.36,h*.07,'← → 선택   ·   Enter 시작   ·   ESC 돌아가기',(130,145,160))
    update_canvas()

def finish():
    global preview,lock_image,title_font,font,small
    preview=lock_image=title_font=font=small=None
