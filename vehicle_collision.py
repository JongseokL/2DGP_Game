"""LEC17 p.15~19: get_bb / AABB. 상대 이동량 검사로 고속 관통도 방지한다."""
import math
import impact_motion
import vehicle_damage
from game_world import collide

EPSILON = 1e-7


def snapshot(vehicles):
    return {car: (car.x, car.y) for car in vehicles}


def contact_time(a, b, va, vb, remaining):
    """두 경계 상자가 처음 닿는 시점과 접촉 축. 프레임 사이 통과 방지."""
    aa, bb = a.get_bb(), b.get_bb()
    entry, leave, axis = -math.inf, math.inf, 0
    for k in (0, 1):
        relative = va[k] - vb[k]
        if abs(relative) < EPSILON:
            if aa[k+2] <= bb[k]+EPSILON or bb[k+2] <= aa[k]+EPSILON:
                return None
            continue
        if relative > 0:
            near = (bb[k] - aa[k+2]) / relative
            far = (bb[k+2] - aa[k]) / relative
        else:
            near = (bb[k+2] - aa[k]) / relative
            far = (bb[k] - aa[k+2]) / relative
        if near > entry:
            entry, axis = near, k
        leave = min(leave, far)
    if entry < -EPSILON or entry > leave+EPSILON or entry > remaining+EPSILON or leave < 0:
        return None
    return max(0.0, entry), axis


def stop_closing(a, b, velocities, axis, camera_speed, horizontal):
    # 월드 속도로 비교해야 화면 스크롤이 반대편 차량의 진행 방향을 바꾸지 않는다.
    camera = camera_speed if axis == 1 else 0.0
    va, vb = velocities[a][axis]+camera, velocities[b][axis]+camera
    if getattr(a,'is_wall',False) or getattr(b,'is_wall',False):
        common = 0.0
    elif va*vb > 0:
        common = math.copysign(min(abs(va), abs(vb)), va)
    else:
        common = 0.0
    for car in (a, b):
        velocities[car][axis] = common-camera
        driving_axis = 0 if car in horizontal else 1
        if driving_axis == axis:
            car.speed = min(car.speed, abs(common))
        elif axis == 0 and hasattr(car, 'steer_direction'):
            car.steer_direction = 0


def resolve(vehicles, before, dt, road_distance, player, horizontal=(), on_collision=None, walls=()):
    """이동 예정 위치를 받아 접촉 위치까지만 이동. 반환값은 실제 카메라 이동 거리."""
    if dt <= 0:
        return 0.0
    vehicles = list(vehicles)+list(walls)
    horizontal = set(horizontal)
    camera_speed = road_distance/dt
    velocities = {}
    for car in vehicles:
        old = before.get(car, (car.x, car.y))
        velocities[car] = [(car.x-old[0])/dt, (car.y-old[1])/dt]
        if getattr(car,'is_wall',False):velocities[car]=[0.0,-camera_speed]
        car.x, car.y = old
    for car in vehicles:
        if getattr(car,'is_wall',False):continue
        aa=car.get_bb()
        near=False
        for wall in walls:
            bb=wall.get_bb()
            if aa[2]+6>=bb[0] and bb[2]+6>=aa[0] and aa[3]+6>=bb[1] and bb[3]+6>=aa[1]:near=True;break
        if not near:car.stone_contact=False
    player_y = player.y
    pairs = [(a,b) for i,a in enumerate(vehicles) for b in vehicles[i+1:]
             if not (getattr(a,'is_wall',False) and getattr(b,'is_wall',False))]

    # 새로 생성된 차가 겹치는 예외만 최소 거리로 분리한다. 튕김 속도는 부여하지 않는다.
    for _ in range(max(4, len(vehicles)*2)):
        changed = False
        for a,b in pairs:
            if not collide(a,b):
                continue
            aa,bb = a.get_bb(),b.get_bb()
            overlaps = [min(aa[k+2]-bb[k], bb[k+2]-aa[k]) for k in (0,1)]
            if min(overlaps) <= EPSILON:
                continue
            axis = 0 if overlaps[0] < overlaps[1] else 1
            attr = 'x' if axis == 0 else 'y'
            sign = -1 if getattr(a,attr) <= getattr(b,attr) else 1
            correction = overlaps[axis]+EPSILON
            # 플레이어의 화면 고정 위치는 유지하고 NPC의 겹침을 먼저 해소한다.
            if getattr(a,'is_wall',False):
                setattr(b,attr,getattr(b,attr)-sign*correction)
            elif getattr(b,'is_wall',False):
                setattr(a,attr,getattr(a,attr)+sign*correction)
            elif a is player:
                setattr(b,attr,getattr(b,attr)-sign*correction)
            elif b is player:
                setattr(a,attr,getattr(a,attr)+sign*correction)
            else:
                setattr(a,attr,getattr(a,attr)+sign*correction/2)
                setattr(b,attr,getattr(b,attr)-sign*correction/2)
            stop_closing(a,b,velocities,axis,camera_speed,horizontal)
            changed = True
        if not changed:
            break

    remaining = dt
    for _ in range(max(16,len(pairs)*4)):
        earliest = None
        for a,b in pairs:
            hit = contact_time(a,b,velocities[a],velocities[b],remaining)
            if hit is not None and (earliest is None or hit[0] < earliest[0]):
                earliest = (hit[0],hit[1],a,b)
        step = remaining if earliest is None else earliest[0]
        for car in vehicles:
            car.x += velocities[car][0]*step
            car.y += velocities[car][1]*step
        remaining -= step
        if earliest is None:
            break
        _,axis,a,b = earliest
        player_impact_speed = player.speed
        relative_speed = abs(velocities[a][axis]-velocities[b][axis])
        wall_hit = getattr(a,'is_wall',False) or getattr(b,'is_wall',False)
        if wall_hit:
            other=b if getattr(a,'is_wall',False) else a
            if other is not player and not getattr(other,'stone_contact',False):
                vehicle_damage.damage(other,relative_speed)
            other.stone_contact=True
        else:
            vehicle_damage.contact(a,b,relative_speed,player)
        if not wall_hit and on_collision is not None and (a is player or b is player):
            on_collision(b if a is player else a, relative_speed)
        stop_closing(a,b,velocities,axis,camera_speed,horizontal)
        # 접촉 축의 기존 밀림은 차단하고, 새 충돌일 때만 NPC 반동을 준다.
        for car in (a,b):
            if car is not player:
                setattr(car, 'impact_vx' if axis==0 else 'impact_vy', 0.0)
        if not wall_hit:
            impact_motion.hit(a,b,velocities,axis,relative_speed,player,player_impact_speed)
        if remaining <= EPSILON:
            break
    # 잔여 시간이 남아도 반복 한도를 넘긴 밀집 접촉은 이동을 중단해 관통을 막는다.
    correction = player.y-player_y
    for car in vehicles:
        car.y -= correction
    return max(0.0, road_distance+correction)
