import math

LOOK_AHEAD = 600.0
FOLLOW_DISTANCE = 180.0
CLEAR_ROAD_MULTIPLIER = 2.5
ACCELERATION = 160.0
DECELERATION = 500.0


def update_traffic_speeds(cars, dt, axis, player=None):
    if dt <= 0:
        return
    groups = {}
    for car in cars:
        key = (car.direction, car.lane, car.tile if axis == 'x' else None)
        groups.setdefault(key, []).append(car)
    decisions = []
    for car in cars:
        if getattr(car,'destroyed',False) or getattr(car,'disabled',False):
            car.speed=0.0
            decisions.append((0.0,0.0))
            continue
        leaders = []
        position = getattr(car, axis)
        key = (car.direction, car.lane, car.tile if axis == 'x' else None)
        for other in groups[key]:
            if other is car:
                continue
            ahead = (getattr(other, axis) - position) * car.direction
            gap = ahead - (car.height + other.height) / 2
            if ahead > 0 and gap < LOOK_AHEAD:
                leaders.append((gap, other.speed))
        if player is not None:
            if axis == 'y':
                overlap = abs(car.x - player.x) < (car.width + player.width) / 2
                ahead = (player.y - car.y) * car.direction
                gap = ahead - (car.height + player.height) / 2
                leader_speed = max(0.0, player.speed * car.direction)
            else:
                overlap = abs(car.y - player.y) < (car.width + player.height) / 2
                ahead = (player.x - car.x) * car.direction
                gap = ahead - (car.height + player.width) / 2
                # The player does not travel along the horizontal road.
                leader_speed = 0.0
            if overlap and ahead > 0 and gap < LOOK_AHEAD:
                leaders.append((gap, leader_speed))

        cruise = car.base_speed * CLEAR_ROAD_MULTIPLIER
        target = cruise
        close_limit = None
        if leaders:
            gap, leader_speed = min(leaders, key=lambda leader: leader[0])
            if gap <= FOLLOW_DISTANCE:
                target = min(cruise, leader_speed)
                close_limit = target
            else:
                # Gradually reduce closing speed as the available gap shrinks.
                room = gap - FOLLOW_DISTANCE
                blend = min(1.0, room / (LOOK_AHEAD - FOLLOW_DISTANCE))
                target = min(cruise, leader_speed + max(0.0, cruise - leader_speed) * blend)
                target = min(target, math.sqrt(leader_speed ** 2 + 2 * DECELERATION * room))
        decisions.append((target, close_limit))

    # All decisions use the same frame's positions and speeds.
    for car, (target, close_limit) in zip(cars, decisions):
        if car.speed < target:
            car.speed = min(target, car.speed + ACCELERATION * dt)
        else:
            car.speed = max(target, car.speed - DECELERATION * dt)
        if close_limit is not None:
            car.speed = min(car.speed, close_limit)
        car.speed = max(0.0, car.speed)
