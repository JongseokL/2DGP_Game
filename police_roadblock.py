"""교차로 남쪽 진입로에 정차한 가로 방향 경찰 버스."""
import math
import impact_motion
from pico2d import get_canvas_width, get_canvas_height


class RoadblockBus:
    def __init__(self, image, x, y):
        self.image = image
        self.x, self.y = x, y
        self.width, self.height = 64.0, 196.0
        self.speed = 0.0
        self.is_roadblock = True

    def get_bb(self):
        return impact_motion.get_bb(self, horizontal=True)


class PoliceRoadblocks:
    def __init__(self, image, enabled=False):
        self.image, self.enabled = image, enabled
        self.cars = []
        self.spawned = set()
        self.elapsed = 0.0

    def spawn(self, intersections):
        if not self.enabled:
            return
        for tile, bottom in intersections:
            if tile in self.spawned:
                continue
            self.spawned.add(tile)
            # 횡단보도(원본 y=690~740)보다 아래에 배치한다.
            y = bottom+(1086-790)*get_canvas_height()/1086
            for source_x in (580, 868):
                self.cars.append(RoadblockBus(self.image, source_x*get_canvas_width()/1448, y))

    def update(self, dt, distance):
        self.elapsed += dt
        for car in self.cars:
            car.y -= distance
        self.cars = [car for car in self.cars if car.y+car.width/2 >= -2]

    def draw(self):
        for index, car in enumerate(self.cars):
            left = 140 if int(self.elapsed*5+index)%2==0 else 910
            impact_motion.draw(self.image, (left,635,200,610), car, -math.pi/2)
