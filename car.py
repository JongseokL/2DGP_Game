from pathlib import Path
from engine import Engine
import session_state
import stage_config

from pico2d import (load_image, get_canvas_width, get_canvas_height,
                    SDL_KEYDOWN, SDL_KEYUP, SDLK_LEFT, SDLK_RIGHT,
                    SDLK_UP, SDLK_DOWN,
                    SDLK_w, SDLK_a, SDLK_s, SDLK_d)


class Car:
    STEERING_FRAMES = {-1: 85, 0: 492, 1: 899}

    def __init__(self, engine_level=1):
        filename = ('player_basic_car.png' if session_state.vehicle_color == 'black'
                    else f'player_van_{session_state.vehicle_color}_sheet_v1.png')
        self.vehicle_model = session_state.vehicle_model
        if self.vehicle_model == 'luxury_sedan':
            filename = f'player_luxury_sedan_{session_state.vehicle_color}_sheet_v1.png'
        elif self.vehicle_model == 'sports_car_01':
            filename = f'player_sports_car_01_{session_state.vehicle_color}_sheet_v1.png'
        elif self.vehicle_model == 'sports_car_02':
            filename = f'player_sports_car_02_{session_state.vehicle_color}_sheet_v1.png'
        image_path = (Path(__file__).resolve().parent / 'assets' / 'images'
                      / 'player' / filename)
        self.image = load_image(str(image_path))
        self.x = 1163 * 1100 / 1350
        if stage_config.STAGE_SETTINGS[stage_config.STAGE_NUMBER].get('map') == 'rural':
            self.x = stage_config.lane_centers(1)[-1] * get_canvas_width() / 1448
        self.y = get_canvas_height() / 2
        self.width = 80 * 1100 / 1350 * 270 / 253
        self.height = 180 * 880 / 1080
        self.pressed_keys = set()
        self.speed = 0.0
        self.travel_distance = 0.0
        self.engine = Engine(engine_level)
        self.braking = 640.0
        self.coasting = 100.0
        self.steer_speed = 312.0
        self.steer_direction = 0

    @property
    def engine_level(self):
        return self.engine.level

    @property
    def max_speed(self):
        return self.engine.max_speed

    @property
    def acceleration(self):
        return self.engine.acceleration

    def set_engine_level(self, level):
        self.engine.set_level(level)
        self.speed = min(self.speed, self.max_speed)

    def handle_event(self, event):
        if event.type == SDL_KEYDOWN:
            self.pressed_keys.add(event.key)
        elif event.type == SDL_KEYUP:
            self.pressed_keys.discard(event.key)

    def update(self, frame_time):
        if session_state.control_scheme == 'wasd':
            up, down, left, right = SDLK_w, SDLK_s, SDLK_a, SDLK_d
        else:
            up, down, left, right = SDLK_UP, SDLK_DOWN, SDLK_LEFT, SDLK_RIGHT
        # Speeds are pixels per second; braking has priority over acceleration.
        if down in self.pressed_keys:
            acceleration = -self.braking
        elif up in self.pressed_keys:
            acceleration = self.acceleration
        else:
            acceleration = -self.coasting
        previous_speed = self.speed
        self.speed = max(0.0, min(self.max_speed,
                                self.speed + acceleration * frame_time))
        self.travel_distance = (previous_speed + self.speed) * 0.5 * frame_time
        direction = (int(right in self.pressed_keys)
                     - int(left in self.pressed_keys))
        self.steer_direction = direction
        self.x += direction * self.steer_speed * frame_time

        # Keep the full sprite inside the canvas, including its transparent margin.
        half_width, half_height = self.width / 2, self.height / 2
        self.x = max(half_width, min(get_canvas_width() - half_width, self.x))
        self.y = max(half_height, min(get_canvas_height() - half_height, self.y))

    def get_bb(self):
        # LEC17 AABB: 투명 여백/사이드미러를 제외한 차체 중심부.
        half_width, half_height = self.width*.88/2, self.height*.94/2
        return (self.x-half_width, self.y-half_height,
                self.x+half_width, self.y+half_height)

    def draw(self):
        # Bottom row: left steering, straight, right steering.
        # Equal crop sizes preserve the sprite scale between poses.
        if self.vehicle_model in ('luxury_sedan', 'sports_car_01', 'sports_car_02'):
            column = self.steer_direction + 1
            self.image.clip_draw(column * 418, 0, 418, 627,
                                 self.x, self.y, self.width * 418 / (320 if self.vehicle_model in ('sports_car_01', 'sports_car_02') else 270),
                                 self.height * 627 / (600 if self.vehicle_model == 'sports_car_02' else 552))
            return
        frame_left = self.STEERING_FRAMES[self.steer_direction]
        self.image.clip_draw(frame_left, 35, 270, 552,
                             self.x, self.y, self.width, self.height)
