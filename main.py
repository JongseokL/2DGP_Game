from pico2d import *
from map import Map
from car import Car
from civilian import CivilianTraffic
from crossing import CrossingTraffic
from junction import JunctionControl
from oil import OilWeapon
from mine import MineWeapon
from bullet import BulletWeapon
from timer import CountdownTimer


from title_menu import TitleMenu


def run_game(engine_level):
    road_map = Map()
    player_car = Car(engine_level=engine_level)
    traffic = CivilianTraffic()
    crossing_traffic = CrossingTraffic(traffic.assets)
    junction = JunctionControl()
    oil_weapon = OilWeapon()
    mine_weapon = MineWeapon()
    bullet_weapon = BulletWeapon()
    countdown_timer = CountdownTimer()
    running = True
    previous_time = get_time()

    while running:
        current_time = get_time()
        frame_time = min(current_time - previous_time, 0.05)
        previous_time = current_time

        for event in get_events():
            if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE):
                running = False
            else:
                player_car.handle_event(event)
                oil_weapon.handle_event(event, player_car)
                mine_weapon.handle_event(event, player_car)
                bullet_weapon.handle_event(event, player_car)

        if not running:
            break
        countdown_timer.update()
        player_car.update(frame_time)
        road_map.update(player_car.travel_distance)
        oil_weapon.update(frame_time, player_car.travel_distance)
        mine_weapon.update(frame_time, player_car.travel_distance)
        bullet_weapon.update(frame_time)
        intersections = road_map.visible_intersections()
        junction.begin_frame(frame_time, player_car.travel_distance, intersections,
                             traffic.cars, crossing_traffic.cars)
        traffic.update(frame_time, player_car.travel_distance, player_car, junction)
        crossing_traffic.update(frame_time, player_car.travel_distance, intersections, player_car, junction)
        clear_canvas()
        road_map.draw()
        oil_weapon.draw()
        mine_weapon.draw()
        traffic.draw()
        crossing_traffic.draw()
        bullet_weapon.draw()
        player_car.draw()
        countdown_timer.draw()
        engine_text = f'ENGINE Lv. {player_car.engine_level}/10'
        countdown_timer.font.draw(22, 33, engine_text, (0, 0, 0))
        countdown_timer.font.draw(20, 35, engine_text, (255, 255, 255))
        update_canvas()
        delay(0.01)

def main():
    open_canvas(1100, 880)
    try:
        menu = TitleMenu()
        action = None
        while action is None:
            for event in get_events():
                action = 'quit' if event.type == SDL_QUIT else menu.handle_event(event)
                if action is not None:
                    break
            if action is not None:
                break
            clear_canvas()
            menu.draw()
            update_canvas()
            delay(0.01)
        if action == 'start':
            run_game(menu.engine_level)
    finally:
        close_canvas()


if __name__ == '__main__':
    main()
