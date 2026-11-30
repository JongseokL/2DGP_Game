import os
import time
from pathlib import Path
from pico2d import (load_image, load_font, get_events, clear_canvas, update_canvas,
    get_canvas_width, get_canvas_height, draw_rectangle, SDL_KEYDOWN, SDL_QUIT,
    SDL_MOUSEBUTTONDOWN, SDL_MOUSEMOTION, SDLK_RETURN, SDLK_ESCAPE,
    SDLK_LEFT, SDLK_RIGHT, SDLK_UP, SDLK_DOWN)
import save_game

active=False
phase='slots'
selected=0
closing=False
loading=False
slot=1
started=0.0
image=font=None
summaries=[]
message=''

def request(exit_after=False, load=False):
    global active, phase, closing, loading, selected, image, font, summaries, message
    if active: return
    if image is None:
        image=load_image(str(Path(__file__).resolve().parent/'assets/images/ui/saving_screen_v1.png'))
        font=load_font(str(Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/malgunbd.ttf'),24)
    active=True;phase='slots';closing=exit_after;loading=load
    selected=save_game.active_slot-1
    summaries=[save_game.slot_summary(i) for i in range(1,4)]
    message=''

def buttons():
    if phase=='slots':
        right = .75 if loading else .88
        result = [(.06,.43+i*.12,right,.53+i*.12) for i in range(3)]+[(.35,.83,.65,.92)]
        if loading:
            result += [(.78,.43+i*.12,.94,.53+i*.12) for i in range(3)]
        if closing and not loading:
            result[3] = (.58,.83,.88,.92)
            result.append((.06,.83,.55,.92))
        return result
    if closing and phase in ('confirm','error'):
        return [(.06,.70,.34,.80),(.67,.70,.94,.80),(.35,.70,.66,.80)]
    if phase in ('confirm','error','delete_confirm'):
        return [(.15,.70,.49,.82),(.52,.70,.85,.82)]
    return []

def tick():
    global active,phase,selected,slot,started,message,summaries
    import game_framework
    for event in get_events():
        action=None
        bounds=buttons()
        if event.type==SDL_KEYDOWN:
            if event.key==SDLK_ESCAPE:
                if phase=='delete_confirm':
                    phase='slots';selected=slot+3
                    continue
                active=False;return
            if event.key in (SDLK_LEFT,SDLK_UP,SDLK_RIGHT,SDLK_DOWN) and bounds:
                selected=(selected+(-1 if event.key in (SDLK_LEFT,SDLK_UP) else 1))%len(bounds)
            elif event.key==SDLK_RETURN: action=selected
        elif event.type in (SDL_MOUSEMOTION,SDL_MOUSEBUTTONDOWN):
            x,y=event.x/get_canvas_width(),event.y/get_canvas_height()
            hit=next((i for i,(l,t,r,b) in enumerate(bounds) if l<=x<=r and t<=y<=b),None)
            if hit is not None:
                selected=hit
                if event.type==SDL_MOUSEBUTTONDOWN and event.button==1:action=hit
        elif event.type==SDL_QUIT:
            active=False;return
        if action is None:continue
        if closing and not loading and ((phase=='slots' and action==4) or (phase in ('confirm','error') and action==2)):
            active=False
            game_framework.running=False
            return
        if phase=='slots':
            if action==3:active=False;return
            if loading and action in (4,5,6):
                slot=action-3
                if not save_game.slot_path(slot, reading=True).exists():
                    message='이미 비어 있는 슬롯입니다.'
                    continue
                phase='delete_confirm';selected=1
                continue
            slot=action+1
            if loading:
                if not save_game.load(slot):
                    message=save_game.load_message
                    continue
                import audio_settings,session_state,hub_mode
                audio_settings.set_volume(session_state.sound_volume)
                active=False
                game_framework.change_mode(hub_mode)
                return
            phase='confirm';selected=0
        elif phase=='delete_confirm':
            if action==0:
                try:
                    save_game.delete_slot(slot)
                    message=f'슬롯 {slot}을 삭제했습니다.'
                except OSError as error:
                    print('Delete failed:',error)
                    message='삭제하지 못했습니다. 파일 권한을 확인하세요.'
                summaries=[save_game.slot_summary(i) for i in range(1,4)]
            phase='slots';selected=slot+3
        elif phase in ('confirm','error'):
            if action==1:
                phase='slots';selected=slot-1
            else:
                phase='saving';started=time.perf_counter()
    if phase=='saving' and time.perf_counter()-started>=.15:
        try:
            save_game.save(slot);phase='success'
        except Exception as error:
            print('Save failed:',error);phase='error';selected=0
        started=time.perf_counter()
    if phase=='success' and time.perf_counter()-started>=.8:
        active=False
        if closing:game_framework.running=False
        return
    w,h=get_canvas_width(),get_canvas_height()
    clear_canvas();image.draw(w/2,h/2,w,h)
    if phase=='slots':
        title='저장된 게임 불러오기' if loading else ('저장 후 종료 · 슬롯 선택' if closing else '저장 슬롯 선택')
        font.draw(w*.12,h*.62,title,(255,215,110))
        labels=[f'슬롯 {i+1}  |  '+summary for i,summary in enumerate(summaries)]+['취소']
        if loading:labels += ['삭제']*3
        elif closing:labels += ['저장 안 하고 종료']
        if message:font.draw(w*.12,h*.18,message,(255,130,100))
    else:
        messages={'delete_confirm':f'슬롯 {slot}의 저장 내용을 삭제할까요?', 'confirm':f'슬롯 {slot}에 저장'+('하고 종료할까요?' if closing else '할까요?'),
                  'saving':'저장 중입니다...', 'success':'저장이 완료되었습니다.',
                  'error':'저장 실패: 다시 시도하거나 다른 슬롯을 선택하세요.'}
        font.draw(w*.12,h*.43,messages[phase],(255,215,110))
        if phase=='confirm':font.draw(w*.12,h*.36,'기존 슬롯 내용이 있으면 덮어씁니다.',(220,220,220))
        if phase=='delete_confirm':font.draw(w*.12,h*.36,'삭제한 저장 내용은 되돌릴 수 없습니다.',(220,220,220))
        labels=['다시 시도' if phase=='error' else '저장 후 종료' if closing else '저장','뒤로']
        if phase=='delete_confirm':labels=['삭제','취소']
        elif closing and phase in ('confirm','error'):labels += ['저장 안 함']
    for i,(l,t,r,b) in enumerate(buttons()):
        draw_rectangle(l*w,(1-b)*h,r*w,(1-t)*h,*( (255,190,35) if selected==i else (30,40,55)),filled=True)
        font.draw((l+.02)*w,(1-(t+b)/2)*h,labels[i],(20,23,28) if selected==i else (245,245,245))
    update_canvas()
