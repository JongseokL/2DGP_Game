import time
from pico2d import delay

running = False
stack = []
frame_time = 0.0


def change_mode(mode):
    global frame_time
    if stack:
        stack.pop().finish()
    stack.append(mode)
    mode.init()
    frame_time = 0.0


def quit():
    global running
    running = False


def run(start_mode):
    global running, stack, frame_time
    running, stack, frame_time = True, [start_mode], 0.0
    try:
        start_mode.init()
        previous = time.perf_counter()
        while running and stack:
            now = time.perf_counter()
            frame_time = min(max(0.0, now - previous), 0.05)
            previous = now
            mode = stack[-1]
            mode.handle_events()
            if not running:
                break
            if stack[-1] is not mode:
                # Exclude resource loading during a mode transition from simulation time.
                previous = time.perf_counter()
                continue
            mode.update()
            if not running:
                break
            if stack[-1] is not mode:
                previous = time.perf_counter()
                continue
            mode.render()
            delay(0.01)
    finally:
        while stack:
            stack.pop().finish()
        running = False
