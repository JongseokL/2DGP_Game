import os
from pathlib import Path
from pico2d import (load_image, load_font, get_canvas_width, get_canvas_height,
                    get_events, clear_canvas, update_canvas, draw_rectangle,
                    SDL_QUIT, SDL_KEYDOWN, SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN,
                    SDLK_ESCAPE, SDLK_LEFT, SDLK_RIGHT, SDLK_UP, SDLK_DOWN, SDLK_RETURN)
import game_framework
import session_state
from engine import Engine
from workshop_ui import WorkshopUI, PAGES

image = font = heading = small = workshop = None
result_message = ''
page = 'home'
selected = 'client'
COLORS = {'black': '검정', 'red': '빨강', 'pink': '핑크', 'white': '흰색',
          'gold': '금색', 'silver': '실버', 'blue': '파랑'}
ROLES = (('client', '의뢰인', '게임 시작'),
         ('agent', '에이전트', '명성'),
         ('engineer', '엔지니어', '차량 정비'))


def init():
    global image, font, heading, small, workshop, page, selected
    root = Path(__file__).resolve().parent
    image = load_image(str(root / 'assets/images/ui/people_hub_v1.png'))
    path = str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts/malgunbd.ttf')
    font, heading = load_font(path, 26), load_font(path, 34)
    small = load_font(path, 18)
    workshop = None
    page, selected = 'home', 'client'


def get_workshop():
    global workshop
    if workshop is None:
        workshop = WorkshopUI()
    return workshop


def buttons():
    if page in PAGES:
        return get_workshop().buttons(page)
    if page == 'home':
        return {'client': (.04, .20, .31, .91),
                'agent': (.36, .20, .64, .91),
                'engineer': (.69, .20, .96, .91),
                'title': (.04, .93, .26, .99)}
    if page == 'maintenance':
        return {'colors': (.25, .25, .75, .35),
                'engine': (.25, .38, .75, .48),
                'vehicle': (.25, .51, .75, .61),
                'weapons': (.25, .64, .75, .74),
                'back': (.38, .82, .62, .92)}
    if page == 'colors':
        result = {}
        for index, name in enumerate(COLORS):
            column, row = index % 3, index // 3
            left, top = .16 + column * .24, .29 + row * .15
            result['color_' + name] = (left, top, left + .20, top + .10)
        result['back'] = (.38, .82, .62, .92)
        return result
    result = {'back': (.38, .82, .62, .92)}
    if page == 'engine':
        result.update({'decrease': (.20, .45, .32, .57),
                       'increase': (.68, .45, .80, .57)})
    return result


def hit_test(x, y):
    x, y = x / get_canvas_width(), y / get_canvas_height()
    return next((name for name, (l, t, r, b) in buttons().items()
                 if l <= x <= r and t <= y <= b), None)


def activate(action):
    global page, selected
    if action == 'agent':
        import agent_mode
        game_framework.change_mode(agent_mode)
        return True
    if action and action.startswith('weapon_'):
        from weapon_system import purchase_or_equip
        purchase_or_equip(action[7:])
        selected=action
        return False
    if action == 'client':
        import stage_select
        game_framework.change_mode(stage_select)
        return True
    if action == 'title':
        import title_mode
        game_framework.change_mode(title_mode)
        return True
    if action in ('agent', 'engineer'):
        page = 'reputation' if action == 'agent' else 'maintenance'
        selected = 'back' if page == 'reputation' else 'colors'
    elif action in ('colors', 'engine', 'vehicle', 'weapons'):
        page = action
        # Enter the page's controls instead of returning focus to the sidebar.
        if page == 'colors':
            selected = 'color_' + session_state.vehicle_color
        elif page == 'engine':
            selected = 'increase'
        elif page == 'vehicle':
            selected = 'model_' + session_state.vehicle_model
        else:
            # These information pages do not have upgrade/equipment controls yet.
            selected = 'weapon_' + (session_state.equipped_weapon or 'oil')
    elif action in ('model_van', 'model_luxury_sedan', 'model_sports_car_01', 'model_sports_car_02'):
        session_state.purchase_vehicle(action[6:])
        selected = action
    elif action and action.startswith('color_') and action[6:] in COLORS:
        selected = action
        session_state.vehicle_color = action[6:]
    elif action == 'back':
        if page in ('colors', 'engine', 'vehicle', 'weapons'):
            selected, page = page, 'maintenance'
        else:
            selected = 'agent' if page == 'reputation' else 'engineer'
            page = 'home'
    elif action == 'increase':
        selected = action
        session_state.upgrade_engine()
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
    if page in PAGES:
        get_workshop().draw(page, selected, image)
        update_canvas()
        return
    if page == 'home':
        image.draw(w / 2, h / 2, w, h)
        heading.draw(w*.05,h*.92,'PURSUIT',(245,245,245))
        small.draw(w*.05,h*.88,'출발 준비',(165,175,190))
        small.draw(w*.67,h*.93,f'보유  ${session_state.currency:,}',(235,235,235))
        small.draw(w*.67,h*.89,f'명성  {session_state.reputation:,}',(225,185,95))
        if result_message:
            small.draw(w*.05,h*.83,result_message,(235,205,140))
        for name, role, label in ROLES:
            left, _, right, _ = buttons()[name]
            active = selected == name
            draw_rectangle(w*left,h*.09,w*right,h*.17,*( (35,39,46) if active else (18,22,29)),filled=True)
            if active:
                draw_rectangle(w*left,h*.09,w*right,h*.094,235,185,65,filled=True)
            # 역할 명칭을 제거하고 기능만 중앙 정렬한다.
            units=sum(1 if ord(c)>127 else .55 for c in label)
            font.draw(w*(left+right)/2-units*26/2,h*.126,label,
                      (255,210,100) if active else (235,238,242))
        active = selected == 'title'
        small.draw(w*.05,h*.035,'타이틀로 돌아가기', (255,210,100) if active else (160,170,185))
        small.draw(w*.62,h*.035,'방향키 선택  ·  Enter 확인',(160,170,185))
    else:
        draw_rectangle(0, 0, w, h, 15, 20, 28, filled=True)
        color = (245, 245, 245)
        titles = {'reputation': '명성', 'maintenance': '차량 정비', 'colors': '차량 색상',
                  'engine': '엔진 업그레이드', 'vehicle': '차량 업그레이드', 'weapons': '무기'}
        heading.draw(w * .30, h * .86, titles[page], color)
        labels = {'back': '돌아가기', 'colors': '차량 색상', 'engine': '엔진 업그레이드',
                  'vehicle': '차량 업그레이드', 'weapons': '무기', 'decrease': '−', 'increase': '+'}
        if page == 'reputation':
            font.draw(w * .24, h * .62, f'현재 명성: {session_state.reputation}', color)
            font.draw(w * .16, h * .52, '완주 보상: 1단계 10 → 10단계 100', color)
            font.draw(w * .16, h * .43, '단계마다 +10 · 완주할 때마다 누적됩니다.', color)
            font.draw(w * .16, h * .34, '명성은 에이전트 고용 시에도 줄어들지 않습니다.', color)
            font.draw(w * .16, h * .25, '에이전트 고용 / 다음 스테이지 해금: 준비 중', (170,180,195))
        elif page == 'colors':
            font.draw(w * .16, h * .78, '선택한 색상은 다음 주행에 적용됩니다.', color)
            labels.update({'color_' + key: value for key, value in COLORS.items()})
        elif page == 'engine':
            engine = Engine(session_state.engine_level)
            font.draw(w * .35, h * .65, '밴 · 엔진', color)
            font.draw(w * .40, h * .49, f'Lv. {engine.level} / 10', color)
            font.draw(w * .30, h * .36, f'최고 속도: {engine.max_speed:.0f}', color)
        elif page == 'vehicle':
            font.draw(w * .22, h * .62, '현재 차량: 기본 밴', color)
            font.draw(w * .22, h * .50, '차량 업그레이드 항목은 준비 중입니다.', color)
        elif page == 'weapons':
            for row, text in enumerate(('오일  ·  O 키', '지뢰  ·  I 키', '총알  ·  P 키')):
                font.draw(w * .30, h * (.65 - row * .13), text, color)
        for name, (l, t, r, b) in buttons().items():
            active = selected == name
            equipped = name == 'color_' + session_state.vehicle_color
            background = (255, 190, 35) if active else (45, 53, 65)
            draw_rectangle(l*w, (1-b)*h, r*w, (1-t)*h, *background, filled=True)
            label = labels[name] + (' ✓' if equipped else '')
            font.draw((l+.02)*w, (1-(t+b)/2)*h, label,
                      (20, 23, 28) if active else color)
    update_canvas()


def finish():
    global image, font, heading, small, workshop
    image = font = heading = small = workshop = None
