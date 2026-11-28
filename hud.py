class EngineDisplay:
    def __init__(self, car, font):
        self.car, self.font = car, font
        self.last_level = None
        self.text = ''

    def draw(self):
        if self.last_level != self.car.engine_level:
            self.last_level = self.car.engine_level
            self.text = f'ENGINE Lv. {self.last_level}/10'
        self.font.draw(22, 33, self.text, (0, 0, 0))
        self.font.draw(20, 35, self.text, (255, 255, 255))
