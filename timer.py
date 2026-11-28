import math
import os
from pathlib import Path

from pico2d import load_font, get_time, get_canvas_width


TIME_LIMIT = 120


class CountdownTimer:
    def __init__(self, duration=TIME_LIMIT):
        font_path = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts' / 'malgunbd.ttf'
        self.font = load_font(str(font_path), 30)
        self.duration = max(0, duration)
        self.end_time = get_time() + self.duration
        self.remaining = self.duration

    def update(self):
        # Use elapsed real time, independent of the movement frame-time cap.
        self.remaining = max(0.0, self.end_time - get_time())

    def draw(self):
        seconds = math.ceil(self.remaining)
        minutes, seconds = divmod(seconds, 60)
        text = f'TIME {minutes:02d}:{seconds:02d}'
        x, y = get_canvas_width() - 220, 65
        color = (255, 90, 90) if self.remaining <= 10 else (255, 255, 255)
        self.font.draw(x + 2, y - 2, text, (0, 0, 0))
        self.font.draw(x, y, text, color)
