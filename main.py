from pico2d import open_canvas, close_canvas
import game_framework
import title_mode


def main():
    import save_game
    import audio_settings
    import session_state
    save_game.load()
    open_canvas(1100, 880)
    audio_settings.set_volume(session_state.sound_volume)
    try:
        game_framework.run(title_mode)
    finally:
        close_canvas()


if __name__ == '__main__':
    main()
