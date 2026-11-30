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
    import save_overlay
    if stack and hasattr(stack[-1], "prepare_save"):
        stack[-1].prepare_save()
    save_overlay.request(exit_after=True)


def run(start_mode):
    global running, stack, frame_time
    running, stack, frame_time = True, [start_mode], 0.0
    try:
        start_mode.init()
        previous = time.perf_counter()
        while running and stack:
            now = time.perf_counter()
            elapsed = max(0.0, now - previous)
            frame_time = min(elapsed, 0.05)
            previous = now
            mode = stack[-1]
            import save_overlay
            if save_overlay.active:
                if hasattr(mode, "pause_save"):
                    mode.pause_save(elapsed)
                save_overlay.tick()
                delay(0.01)
                continue
            mode.handle_events()
            if save_overlay.active:
                continue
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
