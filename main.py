from pico2d import open_canvas, close_canvas
import game_framework
import title_mode


def main():
    open_canvas(1100, 880)
    try:
        game_framework.run(title_mode)
    finally:
        close_canvas()


if __name__ == '__main__':
    main()
