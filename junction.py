from pico2d import get_canvas_width, get_canvas_height


class JunctionControl:
    APPROACH_DISTANCE = 600.0
    STOP_MARGIN = 12.0

    def __init__(self):
        self.states = {}
        self.regions = {}
        self.road_distance = 0.0

    def begin_frame(self, dt, road_distance, intersections, vertical, horizontal):
        self.road_distance = road_distance
        width, height = get_canvas_width(), get_canvas_height()
        # Broad conflict area includes every vertical lane and horizontal lane.
        self.regions = {tile: (100 * width / 1100, 1000 * width / 1100,
                              bottom + (1086 - 700) * height / 1086,
                              bottom + (1086 - 390) * height / 1086)
                        for tile, bottom in intersections}
        # Cross traffic has permanent priority while this intersection is active.
        # Initially clear any vertical cars already inside before releasing it.
        self.states = {tile: self.states.get(tile, ['clear_vertical', 0.0])
                       for tile in self.regions}
        for tile, bounds in self.regions.items():
            if self.states[tile][0] == 'clear_vertical':
                if not any(self.overlaps(c, bounds, 'y', road_distance) for c in vertical):
                    self.states[tile] = ['horizontal', 0.0]

    @staticmethod
    def overlaps(car, bounds, axis, road_distance=0.0):
        left, right, bottom, top = bounds
        half_x = (car.width if axis == 'y' else car.height) / 2
        half_y = (car.height if axis == 'y' else car.width) / 2
        y = car.y - road_distance
        return (car.x + half_x > left and car.x - half_x < right
                and y + half_y > bottom and y - half_y < top)

    def limit_speeds(self, cars, dt, axis):
        for car in cars:
            approaching = False
            for tile, bounds in self.regions.items():
                if axis == 'x' and car.tile != tile:
                    continue
                allowed = 'vertical' if axis == 'y' else 'horizontal'
                if self.states[tile][0] == allowed:
                    continue
                left, right, bottom, top = bounds
                position = car.y - self.road_distance if axis == 'y' else car.x
                lower, upper = (bottom, top) if axis == 'y' else (left, right)
                front = position + car.direction * car.height / 2
                # Cars already in the junction must clear it before the next phase.
                if car.direction == 1 and front <= lower:
                    room = lower - self.STOP_MARGIN - front
                elif car.direction == -1 and front >= upper:
                    room = front - upper - self.STOP_MARGIN
                else:
                    continue
                room = max(0.0, room)
                if axis == 'y' and room <= self.APPROACH_DISTANCE:
                    approaching = True
                    # Decrease the approach cap continuously as the stop line gets closer.
                    cap = car.base_speed * 2.5 * room / self.APPROACH_DISTANCE
                    cap = min(cap, getattr(car, '_junction_speed_cap', cap))
                    if room <= 2.0:
                        cap = 0.0
                    car._junction_speed_cap = cap
                    car.speed = min(car.speed, cap)
                car.speed = min(car.speed, room / dt)
            if not approaching and hasattr(car, '_junction_speed_cap'):
                del car._junction_speed_cap
        self.keep_queue_spacing(cars, dt, axis)

    @staticmethod
    def keep_queue_spacing(cars, dt, axis):
        groups = {}
        for car in cars:
            approaching = False
            key = (car.direction, car.lane, car.tile if axis == 'x' else None)
            groups.setdefault(key, []).append(car)
        for group in groups.values():
            group.sort(key=lambda c: c.direction * getattr(c, axis), reverse=True)
            for leader, follower in zip(group, group[1:]):
                gap = (getattr(leader, axis) - getattr(follower, axis)) * follower.direction
                gap -= (leader.height + follower.height) / 2
                # Use the leader's already limited speed to propagate stops through queues.
                limit = leader.speed + max(0.0, gap - 16.0) / dt
                follower.speed = min(follower.speed, limit)

    def can_spawn(self, car, axis):
        # Do not materialize a new car inside an occupied crossing from a screen edge.
        return not any(self.overlaps(car, bounds, axis)
                       for bounds in self.regions.values())
