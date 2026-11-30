from pathlib import Path
import stage_config

from pico2d import load_image, get_canvas_width, get_canvas_height


# One intersection every six screen-length road tiles.
INTERSECTION_INTERVAL = 6


class Map:
    def __init__(self):
        root = Path(__file__).resolve().parent / 'assets' / 'images' / 'maps'
        road, intersection = stage_config.map_assets()
        self.image = load_image(str(root / road))
        self.intersection_image = load_image(str(root / intersection))
        self.scroll = 0.0
        self.tile_index = 0
        self.total_distance = 0.0

    def update(self, distance):
        # Advance only by actual travel, so braking also pauses map progression.
        distance = max(0.0, distance)
        self.total_distance += distance
        self.scroll += distance
        height = get_canvas_height()
        while self.scroll >= height:
            self.scroll -= height
            self.tile_index += 1

    def image_for_tile(self, index):
        if index > 0 and index % INTERSECTION_INTERVAL == 0:
            return self.intersection_image
        return self.image

    def visible_intersections(self):
        height = get_canvas_height()
        return [(self.tile_index + offset, -self.scroll + height * offset)
                for offset in (0, 1)
                if self.image_for_tile(self.tile_index + offset) is self.intersection_image]

    def draw(self):
        width, height = get_canvas_width(), get_canvas_height()
        # A tile keeps its image while entering, crossing and leaving the screen.
        for offset in (0, 1):
            image = self.image_for_tile(self.tile_index + offset)
            y = -self.scroll + height * (offset + 0.5)
            image.draw(width / 2, y, width, height)
