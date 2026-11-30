import os
import session_state
import audio_settings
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
                    'load': (0.035, 0.550, 0.40, 0.635),
                    'settings': (0.035, 0.655, 0.40, 0.740),
                    'quit': (0.035, 0.760, 0.40, 0.845)}
        return {'quieter': (.48, .29, .57, .39),
                'louder': (.77, .29, .86, .39),
                'arrows': (.48, .48, .65, .58),
                'wasd': (.68, .48, .86, .58),
                'save': (.25, .76, .48, .86),
                'back': (.52, .76, .78, .86)}

    def hit_test(self, x, y):
        x, y = x / get_canvas_width(), y / get_canvas_height()
        return next((name for name, (left, top, right, bottom) in self.buttons().items()
                     if left <= x <= right and top <= y <= bottom), None)

    def activate(self, action):
        if self.page == 'title':
            if action == 'settings':
                self.page, self.hover = 'settings', 'quieter'
            elif action == 'load':
                import save_overlay
                save_overlay.request(load=True)
            elif action in ('start', 'quit'):
                return action
        elif action == 'save':
            import save_overlay
            save_overlay.request()
        elif action == 'back':
            self.page, self.hover = 'title', 'settings'
        elif action == 'quieter':
            audio_settings.set_volume(session_state.sound_volume - 10)
        elif action == 'louder':
            audio_settings.set_volume(session_state.sound_volume + 10)
        elif action in ('arrows', 'wasd'):
            session_state.control_scheme = action
        return None

    def handle_event(self, event):
        if event.type == SDL_KEYDOWN:
            if event.key == SDLK_ESCAPE:
                if self.page == 'settings':
                    self.page, self.hover = 'title', 'settings'
                else:
                    return 'quit'
            else:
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
            for name, label in (('start', '게임 시작'), ('load', '불러오기'), ('settings', '설정'), ('quit', '종료')):
                left, top, right, bottom = self.buttons()[name]
                active = self.hover == name
                background = (255, 190, 35) if active else (18, 24, 33)
                foreground = (20, 23, 28) if active else (245, 245, 245)
                draw_rectangle(left * width, (1-bottom) * height,
                               right * width, (1-top) * height, *background, filled=True)
                self.heading_font.draw((left + .04) * width,
                                       (1-(top+bottom)/2) * height, label, foreground)
        else:
            draw_rectangle(0, 0, width, height, 15, 20, 28, filled=True)
            import save_game
            if save_game.load_message:
                self.font.draw(width*.06,height*.07,save_game.load_message,(190,195,205))
            self.heading_font.draw(width * .44, height * .86, '설정', (245, 245, 245))
            self.font.draw(width * .16, height * .66, '게임 소리', (245, 245, 245))
            self.font.draw(width * .60, height * .66,
                           f'{session_state.sound_volume}%', (255, 190, 35))
            self.font.draw(width * .16, height * .47, '차량 조작', (245, 245, 245))
            self.font.draw(width * .16, height * .32,
                           '위 / W: 가속    아래 / S: 브레이크', (190, 195, 205))
            for name, label in [('quieter', '−'), ('louder', '+'),
                                ('arrows', '방향키'), ('wasd', 'WASD'), ('save', '게임 저장'), ('back', '돌아가기')]:
                left, top, right, bottom = self.buttons()[name]
                active = name == session_state.control_scheme
                color = (255, 190, 35) if active else (45, 53, 65)
                draw_rectangle(left*width, (1-bottom)*height, right*width, (1-top)*height,
                               *color, filled=True)
                self.font.draw((left+.018)*width, (1-(top+bottom)/2)*height,
                               label, (20, 23, 28) if active else (245, 245, 245))
            if self.hover in self.buttons():
                left, top, right, bottom = self.buttons()[self.hover]
                draw_rectangle(left*width, (1-bottom)*height, right*width, (1-top)*height,
                               255, 190, 35)
