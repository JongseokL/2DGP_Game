from pico2d import get_events, SDL_QUIT, clear_canvas, update_canvas
import game_framework
import session_state
from title_menu import TitleMenu

menu = None


def init():
    global menu
    menu = TitleMenu()
    menu.engine_level = session_state.engine_level


def handle_events():
    for event in get_events():
        action = 'quit' if event.type == SDL_QUIT else menu.handle_event(event)
        import save_overlay
        if save_overlay.active:
            return
        if action == 'quit':
            game_framework.quit()
            return
        if action == 'start':
            import hub_mode
            session_state.engine_level = menu.engine_level
            game_framework.change_mode(hub_mode)
            return


def update():
    pass


def render():
    clear_canvas()
    menu.draw()
    update_canvas()


def finish():
    global menu
    menu = None
