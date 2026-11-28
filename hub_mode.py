import os
from pathlib import Path
from pico2d import (load_image, load_font, get_canvas_width, get_canvas_height,
                    get_events, clear_canvas, update_canvas, draw_rectangle,
                    SDL_QUIT, SDL_KEYDOWN, SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN,
                    SDLK_ESCAPE, SDLK_LEFT, SDLK_RIGHT, SDLK_UP, SDLK_DOWN, SDLK_RETURN)
import game_framework
import session_state
from engine import Engine

image = font = heading = None
page = 'home'
selected = 'client'
ROLES = (('client', '의뢰인', '게임 시작'),
         ('agent', '에이전트', '명성'),
         ('engineer', '엔지니어', '차량 정비'))


def init():
    global image, font, heading, page, selected
    root = Path(__file__).resolve().parent
    image = load_image(str(root / 'assets/images/ui/people_hub_v1.png'))
    path = str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts/malgunbd.ttf')
    font, heading = load_font(path, 26), load_font(path, 42)
    page, selected = 'home', 'client'


def buttons():
    if page == 'home':
        return {'client': (.04, .20, .31, .91),
                'agent': (.36, .20, .64, .91),
                'engineer': (.69, .20, .96, .91),
                'title': (.04, .93, .26, .99)}
    result = {'back': (.38, .82, .62, .92)}
    if page == 'maintenance':
        result.update({'decrease': (.20, .45, .32, .57),
                       'increase': (.68, .45, .80, .57)})
    return result


def hit_test(x, y):
    x, y = x / get_canvas_width(), y / get_canvas_height()
    return next((name for name, (l, t, r, b) in buttons().items()
                 if l <= x <= r and t <= y <= b), None)


def activate(action):
    global page, selected
    if action == 'client':
        import play_mode
        play_mode.engine_level = session_state.engine_level
        game_framework.change_mode(play_mode)
        return True
    if action == 'title':
        import title_mode
        game_framework.change_mode(title_mode)
        return True
    if action in ('agent', 'engineer'):
        page = 'reputation' if action == 'agent' else 'maintenance'
        selected = 'back'
    elif action == 'back':
        selected = 'agent' if page == 'reputation' else 'engineer'
        page = 'home'
    elif action in ('decrease', 'increase'):
        step = 1 if action == 'increase' else -1
        session_state.engine_level = max(Engine.MIN_LEVEL, min(Engine.MAX_LEVEL,
                                                    session_state.engine_level + step))
    return False


def handle_events():
    global selected
    for event in get_events():
        action = None
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type == SDL_MOUSEMOTION:
            selected = hit_test(event.x, event.y) or selected
        elif event.type == SDL_MOUSEBUTTONDOWN and event.button == 1:
            action = hit_test(event.x, event.y)
        elif event.type == SDL_KEYDOWN:
            if event.key == SDLK_ESCAPE:
                action = 'title' if page == 'home' else 'back'
            elif event.key == SDLK_RETURN:
                action = selected
            elif event.key in (SDLK_LEFT, SDLK_RIGHT, SDLK_UP, SDLK_DOWN):
                names = tuple(buttons())
                step = 1 if event.key in (SDLK_RIGHT, SDLK_DOWN) else -1
                selected = names[(names.index(selected) + step) % len(names)] if selected in names else names[0]
        if action and activate(action):
            return


def update():
    pass


def render():
    clear_canvas()
    w, h = get_canvas_width(), get_canvas_height()
    if page == 'home':
        image.draw(w / 2, h / 2, w, h)
        heading.draw(w * .04, h * .92, 'PURSUIT  |  출발 준비', (245, 245, 245))
        for name, role, label in ROLES:
            left = buttons()[name][0]
            active = selected == name
            right = buttons()[name][2]
            background = (255, 190, 35) if active else (18, 24, 33)
            draw_rectangle(w * left, h * .09, w * right, h * .19,
                           *background, filled=True)
            color = (20, 23, 28) if active else (245, 245, 245)
            font.draw(w * (left + .04), h * .15, role, color)
            font.draw(w * (left + .04), h * .10, label, color)
        if selected == 'title':
            l, t, r, b = buttons()['title']
            draw_rectangle(l*w, (1-b)*h, r*w, (1-t)*h, 255, 190, 35, filled=True)
        font.draw(w * .05, h * .035, '타이틀로',
                  (20, 23, 28) if selected == 'title' else (230, 230, 230))
    else:
        color = (25, 30, 40)
        heading.draw(w * .35, h * .83, '명성' if page == 'reputation' else '차량 정비', color)
        if page == 'reputation':
            font.draw(w * .28, h * .62, f'현재 명성: {session_state.reputation}', color)
            font.draw(w * .28, h * .52, '명성 획득 규칙은 준비 중입니다.', color)
        else:
            engine = Engine(session_state.engine_level)
            font.draw(w * .35, h * .65, '검은색 밴 · 엔진', color)
            font.draw(w * .40, h * .49, f'Lv. {engine.level} / 10', color)
            font.draw(w * .22, h * .49, '−', color)
            font.draw(w * .72, h * .49, '+', color)
            font.draw(w * .30, h * .36, f'최고 속도: {engine.max_speed:.0f}', color)
        font.draw(w * .41, h * .13, '돌아가기', color)
        for l, t, r, b in buttons().values():
            draw_rectangle(l*w, (1-b)*h, r*w, (1-t)*h)
    if page != 'home' and selected in buttons():
        l, t, r, b = buttons()[selected]
        draw_rectangle(l*w, (1-b)*h, r*w, (1-t)*h)
    update_canvas()


def finish():
    global image, font, heading
    image = font = heading = None
