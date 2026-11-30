"""소형 경찰차의 후방 추격. 충돌 및 무기 피격 판정은 별도 구현한다."""
from pathlib import Path
from collections import deque
from engine import Engine
from stage_config import POLICE_ENGINE_LEVEL, POLICE_SPEED_MULTIPLIER, POLICE_REACTION_DELAY
from pico2d import load_image, get_canvas_width, get_canvas_height


class PoliceCar:
    def __init__(self, index, player):
        self.index = index
        self.width, self.height = 57.0, 116.0
        self.x = player.x
        self.engine = Engine(POLICE_ENGINE_LEVEL)
        self.max_speed = self.engine.max_speed * POLICE_SPEED_MULTIPLIER
        self.tracking_time = 0.0
        self.position_history = deque([(0.0, player.x)])
        self.steer_speed = 380.0
        self.steer_direction = 0
        self.y = -self.height - index * 145
        self.speed = 0.0

    def get_bb(self):
        # LEC17: 차량을 감싸는 사각형 경계 상자.
        return (self.x-self.width/2, self.y-self.height/2,
                self.x+self.width/2, self.y+self.height/2)

    def update(self, dt, player):
        if dt <= 0:
            return
        # 짧게 지연된 실제 위치를 추적해 방향 변경에 반응 시간을 둔다.
        self.tracking_time += dt
        self.position_history.append((self.tracking_time, player.x))
        target_time = self.tracking_time - POLICE_REACTION_DELAY
        while len(self.position_history) > 1 and self.position_history[1][0] <= target_time:
            self.position_history.popleft()
        target_x = self.position_history[0][1]
        if len(self.position_history) > 1 and target_time > self.position_history[0][0]:
            t0, x0 = self.position_history[0]
            t1, x1 = self.position_history[1]
            target_x = x0 + (x1-x0) * (target_time-t0) / (t1-t0)
        target_y = player.y - 150 - self.index * 135
        difference = target_x-self.x
        step = self.steer_speed * dt
        if abs(difference) <= step:
            self.x = target_x
            self.steer_direction = 0
        else:
            self.steer_direction = -1 if difference < 0 else 1
            self.x += self.steer_direction * step
        target_speed = max(0.0, min(self.max_speed,
                                   player.speed + (target_y-self.y)*1.5))
        change = self.engine.acceleration*dt
        self.speed += max(-change, min(change, target_speed-self.speed))
        self.y += self.speed*dt - player.travel_distance
        self.y = min(self.y, player.y - (player.height+self.height)/2 - 25)
        self.x = max(self.width/2, min(get_canvas_width()-self.width/2, self.x))


class PolicePursuit:
    def __init__(self, player, count):
        self.image = load_image(str(Path(__file__).resolve().parent /
                                   'assets/images/vehicles/police_compact_sheet_v1.png'))
        self.cars = [PoliceCar(i, player) for i in range(max(1,min(2,count)))]
        self.elapsed = 0.0

    def update(self, dt, player):
        self.elapsed += dt
        for car in self.cars:
            car.update(dt, player)

    def draw(self):
        for car in self.cars:
            if car.steer_direction:
                # 아래 조향 프레임도 차체 중심을 기준으로 동일한 크기로 자른다.
                left = 65 if car.steer_direction < 0 else 856
                self.image.clip_draw(left, 34, 332, 552,
                                     car.x, car.y, car.width*332/270, car.height)
            else:
                frame = 0 if int(self.elapsed*5+car.index)%2 == 0 else 2
                left = 99 if frame == 0 else 884
                self.image.clip_draw(left, 660, 270, 552,
                                     car.x, car.y, car.width, car.height)
