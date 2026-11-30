# Shared state; save_game persists progress and settings between sessions.
engine_level = 1
reputation = 0

# Game currency in dollars.
currency = 0

control_scheme = 'arrows'
sound_volume = 100

vehicle_color = 'black'

vehicle_model = 'van'


def upgrade_engine():
    global engine_level, currency
    from engine import Engine
    cost = Engine(engine_level).upgrade_cost
    if cost is None or currency < cost:
        return False
    currency -= cost
    engine_level += 1
    return True


VEHICLE_PRICES = {'van': 0, 'luxury_sedan': 100_000,
                  'sports_car_01': 500_000, 'sports_car_02': 1_000_000}
owned_vehicles = ('van',)

def purchase_vehicle(model):
    global currency, vehicle_model, owned_vehicles
    if model not in VEHICLE_PRICES:
        return False
    if model not in owned_vehicles:
        cost = VEHICLE_PRICES[model]
        if currency < cost:
            return False
        currency -= cost
        owned_vehicles += (model,)
    vehicle_model = model
    return True

cleared_stages = ()
hired_agents = ()

owned_weapons = ()
equipped_weapon = None
