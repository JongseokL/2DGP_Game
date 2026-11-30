"""소형 경찰차의 후방 추격. 충돌 및 무기 피격 판정은 별도 구현한다."""
from pathlib import Path
from pico2d import load_image, get_canvas_width, get_canvas_height


class PoliceCar:
    def __init__(self, index, player):
        self.index = index
        self.width, self.height = 57.0, 116.0
        self.x = player.x + (-65 if index == 0 else 65)
        self.y = -self.height - index * 145
        self.speed = 0.0

    def update(self, dt, player):
        # 두 대는 서로 다른 간격과 좌우 위치에서 플레이어 뒤를 따라간다.
        target_x = player.x + (-48 if self.index == 0 else 48)
        target_y = player.y - 150 - self.index * 135
        self.x += max(-190*dt, min(190*dt, (target_x-self.x)*2.3*dt))
        target_speed = max(0.0, min(player.max_speed*1.2,
                                   player.speed + (target_y-self.y)*1.5))
        change = 420*dt
        self.speed += max(-change, min(change, target_speed-self.speed))
        self.y += self.speed*dt - player.travel_distance
        self.y = min(self.y, player.y - (player.height+self.height)/2 - 25)
        self.y = max(-self.height*2, self.y)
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
            frame = 0 if int(self.elapsed*5+car.index)%2 == 0 else 2
            # 상단의 직진 프레임 두 장으로 적/청 경광등을 번갈아 표시한다.
            self.image.clip_draw(frame*418+95, 677, 270, 552,
                                 car.x, car.y, car.width, car.height)
