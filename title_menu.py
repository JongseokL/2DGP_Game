import os
from pathlib import Path

from pico2d import (load_image, load_font, get_canvas_width, get_canvas_height,
                    SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN, SDL_KEYDOWN,
                    SDLK_ESCAPE, SDLK_UP, SDLK_DOWN, SDLK_RETURN, draw_rectangle)


class TitleMenu:
    def __init__(self):
        root = Path(__file__).resolve().parent
        self.image = load_image(str(root / 'assets/images/ui/title_background_v2.png'))
        font = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts/malgunbd.ttf'
        self.font = load_font(str(font), 30)
        self.heading_font = load_font(str(font), 44)
        self.page = 'title'
        self.engine_level = 1
        self.hover = 'start'

    def buttons(self):
        # Normalized coordinates measured from the top-left of the title image.
        if self.page == 'title':
            return {'start': (0.035, 0.445, 0.40, 0.535),
                    'settings': (0.035, 0.565, 0.40, 0.650),
                    'quit': (0.035, 0.680, 0.40, 0.765)}
        return {'decrease': (0.25, 0.40, 0.36, 0.50),
                'increase': (0.64, 0.40, 0.75, 0.50),
                'back': (0.36, 0.70, 0.64, 0.80)}

    def hit_test(self, x, y):
        x, y = x / get_canvas_width(), y / get_canvas_height()
        return next((name for name, (left, top, right, bottom) in self.buttons().items()
                     if left <= x <= right and top <= y <= bottom), None)

    def activate(self, action):
        if self.page == 'title':
            if action == 'settings':
                self.page, self.hover = 'settings', None
            elif action in ('start', 'quit'):
                return action
        elif action == 'back':
            self.page, self.hover = 'title', 'settings'
        elif action == 'decrease':
            self.engine_level = max(1, self.engine_level - 1)
        elif action == 'increase':
            self.engine_level = min(10, self.engine_level + 1)
        return None

    def handle_event(self, event):
        if event.type == SDL_KEYDOWN:
            if event.key == SDLK_ESCAPE:
                if self.page == 'settings':
                    self.page, self.hover = 'title', 'settings'
                else:
                    return 'quit'
            elif self.page == 'title':
                if event.key in (SDLK_UP, SDLK_DOWN):
                    names = tuple(self.buttons())
                    if self.hover not in names:
                        self.hover = names[0 if event.key == SDLK_DOWN else -1]
                    else:
                        step = 1 if event.key == SDLK_DOWN else -1
                        self.hover = names[(names.index(self.hover) + step) % len(names)]
                elif event.key == SDLK_RETURN:
                    return self.activate(self.hover)
        elif event.type == SDL_MOUSEMOTION:
            self.hover = self.hit_test(event.x, event.y) or self.hover
        elif event.type == SDL_MOUSEBUTTONDOWN and event.button == 1:
            return self.activate(self.hit_test(event.x, event.y))
        return None

    def draw(self):
        width, height = get_canvas_width(), get_canvas_height()
        if self.page == 'title':
            self.image.draw(width / 2, height / 2, width, height)
            for name, label in (('start', '게임 시작'), ('settings', '설정'), ('quit', '종료')):
                left, top, right, bottom = self.buttons()[name]
                active = self.hover == name
                background = (255, 190, 35) if active else (18, 24, 33)
                foreground = (20, 23, 28) if active else (245, 245, 245)
                draw_rectangle(left * width, (1-bottom) * height,
                               right * width, (1-top) * height, *background, filled=True)
                self.heading_font.draw((left + .04) * width,
                                       (1-(top+bottom)/2) * height, label, foreground)
        else:
            self.heading_font.draw(width * 0.44, height * 0.80, '설정', (25, 30, 40))
            self.font.draw(width * 0.36, height * 0.64, '시작 엔진 레벨', (25, 30, 40))
            self.font.draw(width * 0.44, height * 0.55,
                           f'{self.engine_level} / 10', (25, 30, 40))
            for name, label in [('decrease', '-'), ('increase', '+'), ('back', '돌아가기')]:
                left, top, right, bottom = self.buttons()[name]
                draw_rectangle(left * width, (1-bottom) * height,
                               right * width, (1-top) * height)
                self.font.draw((left + 0.03) * width, (1-(top+bottom)/2) * height,
                               label, (25, 30, 40))
        if self.page != 'title' and self.hover in self.buttons():
            left, top, right, bottom = self.buttons()[self.hover]
            draw_rectangle(left * width, (1-bottom) * height,
                           right * width, (1-top) * height)
