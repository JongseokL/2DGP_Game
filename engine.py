class Engine:
    MIN_LEVEL = 1
    MAX_LEVEL = 10
    BASE_MAX_SPEED = 384.0
    BASE_ACCELERATION = 240.0
    LEVEL_BONUS = 0.2

    def __init__(self, level=1):
        self.set_level(level)

    @property
    def level(self):
        return self._level

    def set_level(self, level):
        if isinstance(level, bool) or not isinstance(level, int):
            raise ValueError('Engine level must be an integer.')
        self._level = max(self.MIN_LEVEL, min(self.MAX_LEVEL, level))

    @property
    def max_speed(self):
        return self.BASE_MAX_SPEED * (1 + self.LEVEL_BONUS * (self.level - 1))

    @property
    def acceleration(self):
        return self.BASE_ACCELERATION * (1 + self.LEVEL_BONUS * (self.level - 1))


    @property
    def upgrade_cost(self):
        if self.level >= self.MAX_LEVEL:
            return None
        return 100000 if self.level == 9 else self.level * 10000
