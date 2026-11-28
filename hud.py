import os
from pathlib import Path
from pico2d import draw_rectangle, get_canvas_width, load_font
import session_state


TARGET_DISTANCE = 30000.0


class RaceHUD:
    def __init__(self, road_map, timer, target_distance=TARGET_DISTANCE):
        self.road_map, self.timer = road_map, timer
        self.target_distance = max(1.0, target_distance)
        path = str(Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts/malgunbd.ttf')
        self.font = load_font(path, 24)
        self.small_font = load_font(path, 16)

    @property
    def progress(self):
        return max(0.0, min(1.0, self.road_map.total_distance / self.target_distance))

    @property
    def time_text(self):
        centiseconds = max(0, int(self.timer.remaining * 100))
        minutes, remainder = divmod(centiseconds, 6000)
        seconds, fraction = divmod(remainder, 100)
        return f'{minutes:02d}:{seconds:02d}.{fraction:02d}'

    def draw(self):
        width = get_canvas_width()
        white = (245, 245, 245)
        # Currency, route and timer occupy separate horizontal regions.
        self.font.draw(14, 30, f'${session_state.currency:,}', white)
        left, right = width * .26, width * .75
        draw_rectangle(left, 13, right, 15, *white, filled=True)
        x = left + (right - left) * self.progress
        # A compact van marker travels along the route line.
        draw_rectangle(x - 17, 23, x + 7, 40, *white, filled=True)
        draw_rectangle(x + 7, 23, x + 17, 34, *white, filled=True)
        draw_rectangle(x + 9, 29, x + 14, 33, 25, 29, 34, filled=True)
        for wheel in (x - 10, x + 10):
            draw_rectangle(wheel - 3, 19, wheel + 3, 24, *white, filled=True)
        # Destination flag stays fixed at the end of the route.
        draw_rectangle(right, 18, right + 2, 45, *white, filled=True)
        draw_rectangle(right + 2, 35, right + 19, 45, *white, filled=True)
        self.small_font.draw((left + right) / 2 - 22, 39,
                             f'{int(self.progress * 100)}%', white)
        color = (255, 90, 90) if self.timer.remaining <= 10 else white
        self.font.draw(width * .80, 30, self.time_text, color)
