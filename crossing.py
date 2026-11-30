import math
import stage_config
import impact_motion
import random
from traffic_ai import update_traffic_speeds

from pico2d import get_canvas_width, get_canvas_height


class CrossingCar:
    def __init__(self, image, clip, tile, lane, direction, y):
        self.image, self.clip = image, clip
        self.tile, self.lane, self.direction = tile, lane, direction
        scale = min(48 / clip[2], 110 / clip[3])
        self.width, self.height = clip[2] * scale, clip[3] * scale
        self.x = -self.height / 2 if direction == 1 else get_canvas_width() + self.height / 2
        self.y = y
        self.base_speed = 300.0
        self.speed = self.base_speed

    def update(self, dt, road_distance):
        self.x += self.direction * self.speed * dt
        self.y -= road_distance

    def get_bb(self):
        return impact_motion.get_bb(self, horizontal=True)

    def draw(self):
        # Rotate the existing overhead forward pose; no new image files needed.
        angle = -math.pi / 2 if self.direction == 1 else math.pi / 2
        impact_motion.draw(self.image, self.clip, self, angle)


class CrossingTraffic:
    def __init__(self, assets, enabled=True):
        # Reuse only civilian textures already loaded by CivilianTraffic.
        self.enabled = enabled
        self.assets = assets
        self.cars = []
        self.timers = {}

    def update(self, dt, road_distance, intersections, player=None, junction=None):
        if not self.enabled or dt <= 0:
            return
        width, height = get_canvas_width(), get_canvas_height()
        update_traffic_speeds(self.cars, dt, 'x', player)
        if junction is not None:
            junction.limit_speeds(self.cars, dt, 'x')
        for car in self.cars:
            car.update(dt, road_distance)
        self.cars = [car for car in self.cars
                     if -car.height / 2 - 2 <= car.x <= width + car.height / 2 + 2
                     and -car.width / 2 <= car.y <= height + car.width / 2]
        active = set()
        # Image coordinates measured from the top of the final v2 intersection.
        lanes = ((433, -1), (503, -1), (578, 1), (650, 1))
        if stage_config.STAGE_SETTINGS[stage_config.STAGE_NUMBER].get('map') == 'rural':
            lanes = ((445, -1), (511, -1), (580, 1), (650, 1))
        for tile, bottom in intersections:
            for lane, (source_y, direction) in enumerate(lanes):
                key = (tile, lane)
                active.add(key)
                y = bottom + (1086 - source_y) * height / 1086
                if key not in self.timers:
                    self.timers[key] = random.uniform(0.1, 0.6)
                self.timers[key] -= dt
                if not 26 <= y <= height - 26 or self.timers[key] > 0:
                    continue
                same_lane = [c for c in self.cars if c.tile == tile and c.lane == lane]
                free = all(c.x - c.height / 2 > 70 for c in same_lane) if direction == 1 else all(c.x + c.height / 2 < width - 70 for c in same_lane)
                if free:
                    image, forward, _ = random.choice(self.assets)
                    self.cars.append(CrossingCar(image, forward, tile, lane, direction, y))
                    self.timers[key] = random.uniform(1.2, 2.2)
        self.timers = {key: value for key, value in self.timers.items() if key in active}

    def draw(self):
        for car in self.cars:
            car.draw()
