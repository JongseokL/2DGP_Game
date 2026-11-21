LOOK_AHEAD = 220.0
CLEAR_ROAD_MULTIPLIER = 1.4
ACCELERATION = 70.0
DECELERATION = 180.0


def update_traffic_speeds(cars, dt, axis, player=None):
    # Evaluate every vehicle before changing positions, avoiding update-order bias.
    targets = []
    for car in cars:
        blocked = False
        position = getattr(car, axis)
        for other in cars:
            if other is car or other.direction != car.direction or other.lane != car.lane:
                continue
            if axis == 'x' and other.tile != car.tile:
                continue
            ahead = (getattr(other, axis) - position) * car.direction
            gap = ahead - (car.height + other.height) / 2
            if ahead > 0 and gap < LOOK_AHEAD:
                blocked = True
                break
        if player is not None:
            # Lane overlap is sensing only; no collision response is performed.
            if axis == 'y':
                overlap = abs(car.x - player.x) < (car.width + player.width) / 2
                ahead = (player.y - car.y) * car.direction
                gap = ahead - (car.height + player.height) / 2
            else:
                overlap = abs(car.y - player.y) < (car.width + player.height) / 2
                ahead = (player.x - car.x) * car.direction
                gap = ahead - (car.height + player.width) / 2
            blocked = blocked or (overlap and ahead > 0 and gap < LOOK_AHEAD)
        targets.append(car.base_speed if blocked else car.base_speed * CLEAR_ROAD_MULTIPLIER)
    for car, target in zip(cars, targets):
        if car.speed < target:
            car.speed = min(target, car.speed + ACCELERATION * dt)
        else:
            car.speed = max(target, car.speed - DECELERATION * dt)
