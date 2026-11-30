"""에이전트 고용 화면: 방향키/Enter 및 마우스 지원."""
import os
from pathlib import Path
from pico2d import (load_font,get_canvas_width,get_canvas_height,get_events,clear_canvas,update_canvas,draw_rectangle,
    SDL_QUIT,SDL_KEYDOWN,SDL_MOUSEMOTION,SDL_MOUSEBUTTONDOWN,SDLK_ESCAPE,SDLK_RETURN,SDLK_LEFT,SDLK_RIGHT,SDLK_UP,SDLK_DOWN)
import game_framework
import session_state
import progression
selected=0
font=small=heading=None
message=''

def init():
    global selected,font,small,heading,message
    selected=0;message=''
    path=str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf')
    heading=load_font(path,38);font=load_font(path,25);small=load_font(path,19)

def boxes():return ((.08,.65,.33,.73),(.375,.65,.625,.73),(.67,.65,.92,.73),(.38,.85,.62,.93))

def activate(index):
    global message
    if index==3:
        import hub_mode
        game_framework.change_mode(hub_mode);return
    if progression.hire(index):message=progression.AGENTS[index][1]+' 고용 완료 · 새 지역 진입 가능'
    else:message=progression.hire_reason(index)

def handle_events():
    global selected
    for e in get_events():
        if e.type==SDL_QUIT:game_framework.quit();return
        if e.type==SDL_KEYDOWN:
            if e.key==SDLK_ESCAPE:activate(3);return
            if e.key==SDLK_RETURN:activate(selected);return
            if e.key in (SDLK_LEFT,SDLK_UP):selected=(selected-1)%4
            if e.key in (SDLK_RIGHT,SDLK_DOWN):selected=(selected+1)%4
        if e.type in (SDL_MOUSEMOTION,SDL_MOUSEBUTTONDOWN):
            x,y=e.x/get_canvas_width(),e.y/get_canvas_height()
            for i,(l,t,r,b) in enumerate(boxes()):
                if l<=x<=r and t<=y<=b:
                    selected=i
                    if e.type==SDL_MOUSEBUTTONDOWN and e.button==1:activate(i);return

def update():pass

def render():
    w,h=get_canvas_width(),get_canvas_height();clear_canvas()
    draw_rectangle(0,0,w,h,15,20,28,filled=True)
    heading.draw(w*.08,h*.90,'에이전트 고용',(245,245,245))
    font.draw(w*.08,h*.82,f'누적 명성  {session_state.reputation}',(255,200,70))
    small.draw(w*.08,h*.77,'고용 비용 없음 · 명성 소모 없음 · 이전 스테이지 클리어 필요',(170,185,200))
    for i,(key,name,role,required,first) in enumerate(progression.AGENTS):
        l,t,r,b=boxes()[i]
        draw_rectangle(l*w,h*.38,r*w,h*.72,28,36,48,filled=True)
        font.draw((l+.018)*w,h*.66,name,(245,245,245))
        small.draw((l+.018)*w,h*.59,role,(170,185,200))
        small.draw((l+.018)*w,h*.51,f'필요 명성  {required}',(255,200,70))
        region=('도시 4~5','사막 6~7','시골 8~10')[i]
        small.draw((l+.018)*w,h*.44,region+' 스테이지',(210,220,230))
    for i,(l,t,r,b) in enumerate(boxes()):
        active=i==selected
        draw_rectangle(l*w,(1-b)*h,r*w,(1-t)*h,*( (255,190,35) if active else (45,53,65)),filled=True)
        label='돌아가기' if i==3 else progression.hire_reason(i) or '고용하기'
        small.draw((l+.018)*w,(1-(t+b)/2)*h,label,(20,23,28) if active else (240,240,240))
    small.draw(w*.08,h*.21,message or '완주 명성: 스테이지 1~10에서 각각 10~100 획득',(200,210,220))
    update_canvas()

def finish():
    global font,small,heading
    font=small=heading=None
