# Course-style drawing layers: background, objects, interface.
world = [[], [], []]


def add_object(obj, depth=1):
    world[depth].append(obj)


def add_objects(objects, depth=1):
    world[depth].extend(objects)


def render():
    for layer in world:
        for obj in layer:
            obj.draw()


def clear():
    for layer in world:
        layer.clear()


def collide(a, b):
    # LEC17 p.19: AABB 충돌 검사.
    left_a, bottom_a, right_a, top_a = a.get_bb()
    left_b, bottom_b, right_b, top_b = b.get_bb()
    if left_a > right_b: return False
    if right_a < left_b: return False
    if top_a < bottom_b: return False
    if bottom_a > top_b: return False
    return True
