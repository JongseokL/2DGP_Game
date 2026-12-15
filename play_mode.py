from pico2d import (get_events, SDL_QUIT, SDL_KEYDOWN, SDLK_ESCAPE, SDLK_EQUALS,
                    clear_canvas, update_canvas)
from map import Map
from car import Car
from police_pursuit import PolicePursuit
from police_roadblock import PoliceRoadblocks
from civilian import CivilianTraffic
from crossing import CrossingTraffic
from junction import JunctionControl
from weapon_system import StageWeapon, update_disabled
from timer import CountdownTimer
import game_framework
import game_world
import vehicle_collision
import impact_motion
import vehicle_damage
from hud import RaceHUD, TARGET_DISTANCE
from stage_reputation import StageReputation
import stage_config
from stage_income import StageIncome

engine_level = 1
police_count = 2
police_pursuit = roadblocks = None
road_map = player_car = traffic = crossing_traffic = junction = None
oil_weapon = mine_weapon = bullet_weapon = countdown_timer = None
weapons = ()
stage_income = None
stage_reputation = None


highway_sound = None

def start_highway():
    global highway_sound
    from pathlib import Path
    from pico2d import load_music
    try:
        highway_sound = load_music(str(Path(__file__).resolve().parent / 'assets/audio/highway_loop.wav'))
    except OSError:
        highway_sound = None
        return
    highway_sound.set_volume(0)
    highway_sound.repeat_play()


def update_highway(distance, dt):
    if highway_sound is None:
        return
    import session_state
    speed = distance / dt if dt > 0 else 0
    level = min(1.0, max(0.0, speed / 800)) ** .65
    highway_sound.set_volume(round(session_state.sound_volume * level))


def init():
    global road_map, player_car, traffic, crossing_traffic, junction, police_pursuit, roadblocks
    global oil_weapon, mine_weapon, bullet_weapon, countdown_timer, weapons, stage_income, stage_reputation
    game_world.clear()
    road_map = Map()
    start_highway()
    player_car = Car(engine_level=engine_level)
    police_pursuit = PolicePursuit(player_car, stage_config.POLICE_MAX)
    roadblocks = PoliceRoadblocks(police_pursuit.bus_image,
        enabled=stage_config.STAGE_SETTINGS[stage_config.STAGE_NUMBER].get('roadblocks', False))
    oncoming_only = stage_config.STAGE_SETTINGS[stage_config.STAGE_NUMBER].get('oncoming_only', False)
    traffic = CivilianTraffic(oncoming_only=oncoming_only)
    crossing_traffic = CrossingTraffic(traffic.assets, enabled=not oncoming_only)
    junction = JunctionControl()
    oil_weapon = StageWeapon()
    mine_weapon = bullet_weapon = None
    countdown_timer = CountdownTimer()
    stage_income = StageIncome(stage_config.START_REWARD)
    stage_reputation = StageReputation(stage_config.STAGE_NUMBER)
    weapons = (oil_weapon,)
    game_world.add_object(road_map, 0)
    game_world.add_objects((traffic, crossing_traffic, police_pursuit, roadblocks, oil_weapon, player_car), 1)
    game_world.add_object(RaceHUD(road_map, countdown_timer, income=stage_income), 2)


def handle_events():
    for event in get_events():
        if event.type == SDL_QUIT:
            game_framework.quit()
            return
        if event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
            return_to_hub()
            return
        if event.type == SDL_KEYDOWN and event.key == SDLK_EQUALS:
            import session_state
            session_state.currency = 100_000_000
            # 베타 테스트: 최고 고용 조건을 충족하고 전체 진행을 해금한다.
            from progression import AGENTS
            from stage_reputation import REPUTATION_REWARDS
            session_state.reputation = max(session_state.reputation, sum(REPUTATION_REWARDS.values()))
            session_state.hired_agents = tuple(agent[0] for agent in AGENTS)
            session_state.cleared_stages = tuple(sorted(REPUTATION_REWARDS))
            continue
        player_car.handle_event(event)
        for weapon in weapons:
            weapon.handle_event(event, player_car)


def update():
    frame_time = game_framework.frame_time
    # Keep dependent simulation steps in their original order.
    countdown_timer.update()
    if countdown_timer.remaining <= 0:
        return_to_hub()
        return
    roadblocks.spawn(road_map.visible_intersections())
    vehicles = [player_car] + traffic.cars + crossing_traffic.cars + police_pursuit.cars + police_pursuit.wrecks + roadblocks.cars
    stage_income.update(frame_time, player_car, vehicles)
    update_disabled(vehicles, frame_time)
    vehicle_damage.prepare(vehicles)
    impact_motion.prepare(vehicles, frame_time, player_car)
    before = vehicle_collision.snapshot(vehicles)
    player_car.update(frame_time)
    road_map.constrain_player(player_car, before[player_car][0])
    police_pursuit.update(frame_time, player_car)
    intersections = road_map.visible_intersections()
    junction.begin_frame(frame_time, player_car.travel_distance, intersections,
                         traffic.cars, crossing_traffic.cars)
    traffic.update(frame_time, player_car.travel_distance, player_car, junction)
    crossing_traffic.update(frame_time, player_car.travel_distance, intersections, player_car, junction)
    vehicles = [player_car] + traffic.cars + crossing_traffic.cars + police_pursuit.cars + police_pursuit.wrecks + roadblocks.cars
    roadblocks.update(frame_time, player_car.travel_distance)
    impact_motion.move(vehicles, frame_time, player_car)
    vehicle_damage.walls(vehicles, before, frame_time, player_car, crossing_traffic.cars+roadblocks.cars)
    player_car.travel_distance = vehicle_collision.resolve(
        vehicles, before, frame_time, player_car.travel_distance,
        player_car, crossing_traffic.cars + roadblocks.cars, on_collision=stage_income.collision, walls=road_map.collision_walls())
    oil_weapon.update(frame_time, player_car.travel_distance, player_car, vehicles, before)
    stage_income.reward_destroyed_police(vehicles)
    road_map.update(player_car.travel_distance)
    update_highway(player_car.travel_distance, frame_time)
    if road_map.total_distance >= TARGET_DISTANCE:
        return_to_hub(completed=True)
        return

def render():
    clear_canvas()
    game_world.render()
    update_canvas()


def finish():
    global highway_sound
    if highway_sound is not None:
        import session_state
        highway_sound.stop()
        highway_sound.set_volume(round(session_state.sound_volume * 128 / 100))
        highway_sound = None
    global road_map, player_car, traffic, crossing_traffic, junction, police_pursuit, roadblocks
    global oil_weapon, mine_weapon, bullet_weapon, countdown_timer, weapons, stage_income, stage_reputation
    game_world.clear()
    weapons = ()
    stage_income = None
    stage_reputation = None
    police_pursuit = roadblocks = None
    road_map = player_car = traffic = crossing_traffic = junction = None
    oil_weapon = mine_weapon = bullet_weapon = countdown_timer = None


def return_to_hub(completed=False):
    import session_state
    import hub_mode
    session_state.engine_level = player_car.engine_level
    if completed:
        reward = stage_reputation.complete()
        if stage_config.STAGE_NUMBER == 10:
            import final_result
            final_result.set_result(stage_income.amount, reward, countdown_timer.remaining)
            game_framework.change_mode(final_result)
            return
        hub_mode.result_message = f'스테이지 {stage_config.STAGE_NUMBER} 완주 · 명성 +{reward}  |  누적 {session_state.reputation}'
    else:
        hub_mode.result_message = '주행 종료 · 완주하지 않아 명성은 지급되지 않았습니다.'
    game_framework.change_mode(hub_mode)


def prepare_save():
    import session_state
    if player_car is not None:
        session_state.engine_level = player_car.engine_level


def pause_save(elapsed):
    update_highway(0, elapsed)
    if countdown_timer is not None:
        countdown_timer.end_time += elapsed
    if player_car is not None:
        player_car.pressed_keys.clear()
    for weapon in weapons:weapon.held=False
