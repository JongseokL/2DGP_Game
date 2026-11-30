"""NPC 전용 충돌 밀림과 차체 회전. 플레이어에는 적용하지 않는다."""
import math
import wreck_images


def prepare(vehicles, dt, player):
    for car in vehicles:
        if car is player:
            continue
        car.impact_cooldown = max(0.0, getattr(car,'impact_cooldown',0.0)-dt)
        car.impact_time = max(0.0, getattr(car,'impact_time',0.0)-dt)
        decay = math.exp(-getattr(car,'impact_drag',5.5)*dt)
        car.impact_vx = getattr(car,'impact_vx',0.0)*decay
        car.impact_vy = getattr(car,'impact_vy',0.0)*decay


def move(vehicles, dt, player):
    # 이 이동도 기존 연속 충돌 검사에 포함되어 다른 차량을 통과하지 않는다.
    for car in vehicles:
        if car is not player:
            car.x += getattr(car,'impact_vx',0.0)*dt
            car.y += getattr(car,'impact_vy',0.0)*dt


def hit(a, b, velocities, axis, relative_speed, player, player_speed=None):
    player_contact = a is player or b is player
    speed = max(0.0, player.speed if player_speed is None else player_speed)
    # 가속 직후의 작은 속도에서도 밀 수 있어 정지 차량 사이에 영구히 갇히지 않는다.
    pushing = player_contact and (speed > 0 or abs(getattr(player, 'steer_direction', 0)) > 0)
    if relative_speed < 35 and not pushing:
        return
    sign = -1 if (a.x if axis==0 else a.y) <= (b.x if axis==0 else b.y) else 1
    for car, direction in ((a,sign),(b,-sign)):
        if car is player or getattr(car,'impact_cooldown',0.0)>0:
            continue
        # 같은 상대 속도라도 경찰차는 일반 차량보다 조금 덜 밀린다.
        resistance = 1.25 if hasattr(car,'engine') else 1.0
        power = min(340.0, relative_speed*.48)/resistance
        car.impact_drag = 5.5
        if a is player or b is player:
            # 충돌 감속 전 속도를 사용해 빠르게 들이받을수록 크게 밀리게 한다.
            speed = max(0.0, player.speed if player_speed is None else player_speed)
            # 고속에서도 밀림이 급증하지 않도록 증가폭을 완만하게 제한한다.
            power = max(360.0, 780.0*math.tanh((speed*.95+relative_speed*.22)/650.0))
            car.impact_drag = 3.2
            if hasattr(car, 'engine'):
                car.lateral_speed = 0.0
        push_axis, push_direction = axis, direction
        if getattr(car, 'is_roadblock', False) and (a is player or b is player):
            # 차단 버스는 접촉 방향에 관계없이 전방으로 크게 밀어 길을 연다.
            push_axis, push_direction = 1, 1
            power = min(900.0, power*1.65)
            car.impact_drag = 2.8
        # 접촉 면의 바깥쪽으로 밀린다: 뒤에서 추돌하면 전방, 옆면이면 옆쪽.
        # 반대편 차량을 정면에서 치면 그 차량의 후방(화면 위)으로 밀린다.
        velocities[car][push_axis] += push_direction*power
        car.impact_vx = push_direction*power if push_axis==0 else 0.0
        car.impact_vy = push_direction*power if push_axis==1 else 0.0
        car.impact_peak = direction*min(.24, .045+relative_speed*.00025)
        car.impact_time = .55
        car.impact_cooldown = .12 if player_contact else .35


def draw(image, clip, car, angle=0.0, width=None, height=None):
    if wreck_images.draw_if_destroyed(car, angle):return
    if getattr(car,'disabled',False):
        angle += 3*math.pi*min(1.0,getattr(car,'oil_spin_elapsed',0)/1.5)
    remaining = getattr(car,'impact_time',0.0)
    progress = 1.0-remaining/.55
    tilt = getattr(car,'impact_peak',0.0)*math.sin(math.pi*progress)*(remaining/.55) if remaining>0 else 0.0
    w = car.width if width is None else width
    h = car.height if height is None else height
    # 충돌 중에도 원래 이미지 크기를 유지한다.
    image.clip_composite_draw(*clip,angle+tilt,'',car.x,car.y,w,h)


def get_bb(car, horizontal=False):
    # 회전 연출용 여유분은 제외하고 차체 중심부만 판정한다.
    # 사이드미러와 투명 여백을 제외: 가로 88%, 세로 94%.
    w, h = car.width*.88, car.height*.94
    if horizontal:
        w, h = h, w
    return car.x-w/2, car.y-h/2, car.x+w/2, car.y+h/2
