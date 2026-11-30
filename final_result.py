"""10스테이지 완주 후 최종 결과 화면."""
import os
from pathlib import Path
from pico2d import (load_image,load_font,get_canvas_width,get_canvas_height,get_events,clear_canvas,update_canvas,draw_rectangle,
    SDL_QUIT,SDL_KEYDOWN,SDL_MOUSEMOTION,SDL_MOUSEBUTTONDOWN,SDLK_LEFT,SDLK_RIGHT,SDLK_UP,SDLK_DOWN,SDLK_RETURN,SDLK_ESCAPE)
import game_framework
import session_state

result = {}
image = font = small = None
selected = 0

def set_result(profit, reputation_gain, remaining):
    global result
    result={'profit':profit,'reputation_gain':reputation_gain,'remaining':max(0,int(remaining)),
            'currency':session_state.currency,'reputation':session_state.reputation}

def init():
    global image,font,small,selected
    root=Path(__file__).resolve().parent
    image=load_image(str(root/'assets/images/ui/final_clear_v1.png'))
    path=str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf')
    font=load_font(path,27);small=load_font(path,20);selected=0

def buttons():return ((.07,.77,.29,.85),(.31,.77,.53,.85))

def activate(index):
    if index==0:
        import hub_mode
        game_framework.change_mode(hub_mode)
    else:
        import title_mode
        game_framework.change_mode(title_mode)

def handle_events():
    global selected
    for e in get_events():
        if e.type==SDL_QUIT:game_framework.quit();return
        if e.type==SDL_KEYDOWN:
            if e.key==SDLK_ESCAPE:activate(0);return
            if e.key==SDLK_RETURN:activate(selected);return
            if e.key in (SDLK_LEFT,SDLK_RIGHT,SDLK_UP,SDLK_DOWN):selected=1-selected
        if e.type in (SDL_MOUSEMOTION,SDL_MOUSEBUTTONDOWN):
            x,y=e.x/get_canvas_width(),e.y/get_canvas_height()
            for i,(l,t,r,b) in enumerate(buttons()):
                if l<=x<=r and t<=y<=b:
                    selected=i
                    if e.type==SDL_MOUSEBUTTONDOWN and e.button==1:activate(i);return

def update():pass

def render():
    w,h=get_canvas_width(),get_canvas_height();clear_canvas()
    image.draw(w/2,h/2,w,h)
    font.draw(w*.07,h*.61,'마지막 스테이지를 클리어하였습니다.',(245,245,245))
    rows=(('10스테이지 수익',f"${result['profit']:,}"),
          ('획득 명성',f"+{result['reputation_gain']}  /  누적 {result['reputation']:,}"),
          ('보유 금액',f"${result['currency']:,}"),
          ('남은 시간',f"{result['remaining']//60:02d}:{result['remaining']%60:02d}"))
    for i,(label,value) in enumerate(rows):
        y=h*(.53-i*.065)
        small.draw(w*.07,y,label,(180,190,205))
        small.draw(w*.29,y,value,(245,220,150))
    for i,(l,t,r,b) in enumerate(buttons()):
        active=selected==i
        draw_rectangle(l*w,(1-b)*h,r*w,(1-t)*h,*((235,185,65) if active else (30,40,55)),filled=True)
        small.draw((l+.025)*w,(1-(t+b)/2)*h,('메인 화면','타이틀 화면')[i],(20,24,30) if active else (245,245,245))
    update_canvas()

def finish():
    global image,font,small
    image=font=small=None
