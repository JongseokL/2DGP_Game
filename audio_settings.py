from pico2d import Mix_MasterVolume, Mix_VolumeMusic
import session_state


def set_volume(percent):
    session_state.sound_volume = max(0, min(100, int(percent)))
    volume = round(session_state.sound_volume * 128 / 100)
    Mix_MasterVolume(volume)
    Mix_VolumeMusic(volume)
