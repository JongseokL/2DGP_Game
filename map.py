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

    def constrain_player(self, player, previous_x):
        if stage_config.STAGE_SETTINGS[stage_config.STAGE_NUMBER].get('map') != 'rural':
            return
        width, height = get_canvas_width(), get_canvas_height()
        # 시골 원본의 돌담 안쪽. 흰 선 바깥 갓길도 주행할 수 있다.
        left, right = 322*width/1448, 1126*width/1448
        half_w, half_h = player.width/2, player.height/2
        in_main = left+half_w <= previous_x <= right-half_w
        distance = player.travel_distance
        crossing_open = False
        for _, bottom in self.visible_intersections():
            lower = bottom+(1086-675)*height/1086
            upper = bottom+(1086-415)*height/1086
            if lower <= player.y-half_h and player.y+half_h <= upper:
                # 옆 도로에 있을 때 북쪽 언덕으로 전진하지 못하게 한다.
                if not in_main:
                    distance = min(distance, max(0.0, upper-player.y-half_h))
                crossing_open = player.y+half_h+distance <= upper+1e-7
                break
        if distance < player.travel_distance:
            player.travel_distance = distance
            player.speed = 0.0
        if not crossing_open:
            player.x = max(left+half_w, min(right-half_w, player.x))

    def collision_walls(self):
        if stage_config.STAGE_SETTINGS[stage_config.STAGE_NUMBER].get('map') != 'rural':return []
        w,h=get_canvas_width(),get_canvas_height()
        walls=[]
        # 교차로의 좌우 통로만 열고 돌담 바깥 지형은 고정 충돌체로 취급한다.
        for offset in (-1,0,1,2):
            tile=self.tile_index+offset;bottom=-self.scroll+h*offset
            spans=[(bottom,bottom+h)]
            if self.image_for_tile(tile) is self.intersection_image:
                spans=[(bottom,bottom+(1086-675)*h/1086),
                       (bottom+(1086-415)*h/1086,bottom+h)]
            for low,high in spans:
                walls.extend((StoneWall(-w,low,322*w/1448,high),
                              StoneWall(1126*w/1448,low,2*w,high)))
        return walls

    def draw(self):
        width, height = get_canvas_width(), get_canvas_height()
        # A tile keeps its image while entering, crossing and leaving the screen.
        for offset in (0, 1):
            image = self.image_for_tile(self.tile_index + offset)
            y = -self.scroll + height * (offset + 0.5)
            image.draw(width / 2, y, width, height)


class StoneWall:
    is_wall = True
    speed = 0.0
    def __init__(self, left, bottom, right, top):
        self.x=(left+right)/2;self.y=(bottom+top)/2
        self.width=right-left;self.height=top-bottom
    def get_bb(self):
        return self.x-self.width/2,self.y-self.height/2,self.x+self.width/2,self.y+self.height/2
