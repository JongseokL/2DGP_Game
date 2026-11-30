import os
import time
from pathlib import Path
from pico2d import (load_image, load_font, get_events, clear_canvas, update_canvas,
                    get_canvas_width, get_canvas_height, SDL_KEYDOWN, SDL_QUIT,
                    SDL_MOUSEBUTTONDOWN, SDLK_RETURN, SDLK_ESCAPE, SDLK_LEFT, SDLK_RIGHT)
import save_game

active = False
phase = 'confirm'
selected = 0
closing = False
started = 0.0
image = font = None

def request(exit_after=False):
    global active, phase, closing, selected, started, image, font
    if active:
        return
    root = Path(__file__).resolve().parent
    if image is None:
        image = load_image(str(root/'assets/images/ui/saving_screen_v1.png'))
        font = load_font(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf'),26)
    active, closing, selected = True, exit_after, 0
    phase = 'confirm' if exit_after else 'saving'
    started = time.perf_counter()

def tick():
    global active, phase, selected, started
    import game_framework
    for event in get_events():
        action = None
        if event.type == SDL_KEYDOWN:
            if event.key in (SDLK_LEFT, SDLK_RIGHT): selected = 1-selected
            elif event.key == SDLK_RETURN: action = selected
            elif event.key == SDLK_ESCAPE: action = 1
        elif event.type == SDL_MOUSEBUTTONDOWN and event.button == 1:
            x,y=event.x/get_canvas_width(),event.y/get_canvas_height()
            if .69 <= y <= .82:
                if .18 <= x <= .49: action=0
                elif .51 <= x <= .84: action=1
        elif event.type == SDL_QUIT and phase == 'confirm':
            action = 0
        if phase in ('confirm','error') and action is not None:
            if action == 1:
                active=False
                return
            phase='saving';started=time.perf_counter()
    # Present the saving image for at least one frame before writing the file.
    if phase == 'saving' and time.perf_counter()-started >= .15:
        try:
            save_game.save()
            phase='success'
        except Exception as error:
            print('Save failed:',error)
            phase='error'
        started=time.perf_counter()
    if phase == 'success' and time.perf_counter()-started >= .8:
        active=False
        if closing: game_framework.running=False
        return
    w,h=get_canvas_width(),get_canvas_height()
    clear_canvas()
    image.draw(w/2,h/2,w,h)
    messages={'confirm':'게임 내용을 저장하고 종료할까요?', 'saving':'저장 중입니다...',
              'success':'저장이 완료되었습니다.', 'error':'저장 실패: 저장 위치와 여유 공간을 확인하세요.'}
    font.draw(w*.18,h*.40,messages[phase],(255,215,110))
    if phase in ('confirm','error'):
        labels=('저장 후 종료' if phase=='confirm' else '다시 시도', '취소')
        for i,label in enumerate(labels):
            font.draw(w*(.20+i*.34),h*.24,('▶ ' if selected==i else '')+label,
                      (255,190,35) if selected==i else (230,230,230))
    update_canvas()
