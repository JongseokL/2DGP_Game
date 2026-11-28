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
