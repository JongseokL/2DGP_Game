"""소형 경찰차의 독립적인 후방 및 측면 추격."""
from pathlib import Path
import random
import math
import impact_motion
from collections import deque
from engine import Engine
from stage_config import POLICE_ENGINE_LEVEL, POLICE_SPEED_MULTIPLIER, POLICE_REACTION_DELAY
from pico2d import load_image, get_canvas_width, get_canvas_height


class PoliceCar:
    def __init__(self, index, player):
        self.rng = random.Random(random.getrandbits(64))
        self.index = index
        self.width, self.height = 57.0, 116.0
        self.x = max(45, min(get_canvas_width()-45, player.x+self.rng.uniform(-150,150)))
        self.engine = Engine(POLICE_ENGINE_LEVEL)
        self.max_speed = self.engine.max_speed * POLICE_SPEED_MULTIPLIER
        self.tracking_time = 0.0
        self.position_history = deque([(0.0, player.x)])
        # 생성 시 정한 성향은 해당 차량이 퇴장할 때까지 유지한다.
        self.reaction_delay = POLICE_REACTION_DELAY*self.rng.uniform(.8,1.4)
        self.steer_speed = self.rng.uniform(310,410)
        self.steer_acceleration = self.rng.uniform(1350,1900)
        self.steer_response = self.rng.uniform(5.5,8.0)
        self.lateral_speed = 0.0
        self.preferred_side = self.rng.choice((-1,1))
        self.follow_distance = self.rng.uniform(155,225)
        self.flank_threshold = self.rng.uniform(58,90)
        self.closing_response = self.rng.uniform(1.1,1.7)
        self.smoothed_offset_x = 0.0
        self.smoothed_offset_y = -self.follow_distance
        self.steer_direction = 0
        self.y = -self.height - self.rng.uniform(0,180)
        self.flanking = False
        self.approach_timer = self.rng.uniform(.1,.8)
        self.behavior = "follow"
        self.path_response = self.rng.uniform(2.4,4.8)
        self.offset_x = 0.0
        self.offset_y = -170.0
        self.speed = 0.0
        self.entered_screen = False

    def get_bb(self):
        return impact_motion.get_bb(self)

    def update(self, dt, player, others=()):
        if dt <= 0:
            return
        # 짧게 지연된 실제 위치를 추적해 방향 변경에 반응 시간을 둔다.
        self.tracking_time += dt
        self.position_history.append((self.tracking_time, player.x))
        target_time = self.tracking_time - self.reaction_delay
        while len(self.position_history) > 1 and self.position_history[1][0] <= target_time:
            self.position_history.popleft()
        target_x = self.position_history[0][1]
        if len(self.position_history) > 1 and target_time > self.position_history[0][0]:
            t0, x0 = self.position_history[0]
            t1, x1 = self.position_history[1]
            target_x = x0 + (x1-x0) * (target_time-t0) / (t1-t0)
        # 기본은 후방 추격. 실제로 빠르게 접근할 때만 측면 진입을 시작한다.
        was_flanking = self.flanking
        if self.flanking:
            # 옆에 붙으면 상대 속도가 0에 가까워지므로 속도 여력으로 유지 여부를 판단한다.
            if self.max_speed-player.speed < 40 or abs(player.y-self.y) > 450:
                self.flanking = False
        elif self.speed-player.speed >= self.flank_threshold and abs(player.y-self.y) < 320:
            self.flanking = True
        if was_flanking != self.flanking:
            self.approach_timer = 0.0
        # 각 차량은 독립적으로 목표를 고른다. 번호별 고정 대형은 없다.
        self.approach_timer -= dt
        if self.approach_timer <= 0:
            # 타 차량의 목표 좌표를 공유하거나 맞추지 않고 스스로 경로를 정한다.
            if self.flanking:
                self.behavior = 'flank'
                side = self.preferred_side if self.rng.random()<.7 else -self.preferred_side
                self.offset_x = side*self.rng.uniform(90,160)
                self.offset_y = self.rng.uniform(-65,25)
                self.approach_timer = self.rng.uniform(2.2,4.8)
            else:
                self.behavior = self.rng.choices(('close','follow','wide'),(3,4,3))[0]
                if self.behavior == 'close':
                    self.offset_x = self.rng.uniform(-28,28)
                    self.offset_y = -self.rng.uniform(140,175)
                elif self.behavior == 'wide':
                    self.offset_x = self.rng.choice((-1,1))*self.rng.uniform(65,120)
                    self.offset_y = -self.rng.uniform(170,240)
                else:
                    self.offset_x = self.rng.uniform(-65,65)
                    self.offset_y = -self.follow_distance+self.rng.uniform(-35,25)
                self.approach_timer = self.rng.uniform(1.8,5.5)
        # 목표가 바뀌어도 바로 꺾지 않고 약 0.3초에 걸쳐 경로를 연결한다.
        blend = 1-math.exp(-self.path_response*dt)
        self.smoothed_offset_x += (self.offset_x-self.smoothed_offset_x)*blend
        self.smoothed_offset_y += (self.offset_y-self.smoothed_offset_y)*blend
        target_x = max(45,min(get_canvas_width()-45,target_x+self.smoothed_offset_x))
        target_y = player.y+self.smoothed_offset_y
        # 실제로 가까이 붙었을 때만 짧은 회피를 한다. 고정 대형을 만들지 않는다.
        separation = 0.0
        for other in others:
            if other is self:
                continue
            dx,dy = self.x-other.x, abs(self.y-other.y)
            if abs(dx)<85 and dy<155:
                side = (1 if dx>0 else -1) if abs(dx)>1 else self.preferred_side
                separation += side*(85-abs(dx))*(1-dy/155)
        target_x = max(45,min(get_canvas_width()-45,target_x+max(-65,min(65,separation))))
        difference = target_x-self.x
        desired = max(-self.steer_speed,min(self.steer_speed,difference*self.steer_response))
        change_x = self.steer_acceleration*dt
        self.lateral_speed += max(-change_x,min(change_x,desired-self.lateral_speed))
        movement = self.lateral_speed*dt
        if abs(difference)<1.0 and abs(self.lateral_speed)<12:
            self.x=target_x;self.lateral_speed=0.0
        elif difference*movement>0 and abs(movement)>abs(difference):
            self.x=target_x;self.lateral_speed=0.0
        else:
            self.x += movement
        self.steer_direction = (-1 if self.lateral_speed<0 else 1) if abs(self.lateral_speed)>18 else 0
        target_speed = max(0.0, min(self.max_speed,
                                   player.speed + (target_y-self.y)*self.closing_response))
        change = self.engine.acceleration*dt
        self.speed += max(-change, min(change, target_speed-self.speed))
        self.y += self.speed*dt - player.travel_distance
        self.x = max(self.width/2, min(get_canvas_width()-self.width/2, self.x))


class PolicePursuit:
    def __init__(self, player, count):
        self.image = load_image(str(Path(__file__).resolve().parent /
                                   'assets/images/vehicles/police_compact_sheet_v1.png'))
        self.target_count = max(1,min(2,count))
        self.cars = [PoliceCar(i, player) for i in range(self.target_count)]
        self.elapsed = 0.0

    def update(self, dt, player):
        self.elapsed += dt
        for car in self.cars:
            car.update(dt, player, self.cars)
        # 화면을 완전히 벗어난 경찰은 퇴장시키고 새 경찰을 화면 아래에서 투입한다.
        survivors = []
        for car in self.cars:
            left,bottom,right,top = car.get_bb()
            visible = top >= 0 and bottom <= get_canvas_height() and right >= 0 and left <= get_canvas_width()
            if visible:
                car.entered_screen = True
            escaped = car.entered_screen and not visible
            too_far = top < -250 or bottom > get_canvas_height()+250
            if not escaped and not too_far:
                survivors.append(car)
        self.cars = survivors
        while len(self.cars) < self.target_count:
            car = PoliceCar(len(self.cars), player)
            car.y = -car.height*.62-8
            car.speed = car.max_speed
            # 진입 지점이 겹치지 않도록 가능한 후보 중 가장 여유 있는 곳을 고른다.
            candidates = [random.uniform(60,get_canvas_width()-60) for _ in range(12)]
            car.x = max(candidates, key=lambda x: min(
                (abs(x-other.x)+abs(car.y-other.y) for other in self.cars), default=1000))
            self.cars.append(car)

    def draw(self):
        for car in self.cars:
            if car.steer_direction:
                # 아래 조향 프레임도 차체 중심을 기준으로 동일한 크기로 자른다.
                left = 65 if car.steer_direction < 0 else 856
                impact_motion.draw(self.image, (left,34,332,552), car,
                                   width=car.width*332/270)
            else:
                frame = 0 if int(self.elapsed*5+car.index)%2 == 0 else 2
                left = 99 if frame == 0 else 884
                impact_motion.draw(self.image, (left,660,270,552), car)
