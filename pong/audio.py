import array
import math

import pygame


class AudioManager:
    def __init__(self):
        self.master_volume = 0.5
        self.enabled = pygame.mixer.get_init() is not None
        self.start_music = self._create_start_music() if self.enabled else None

        if self.start_music is not None:
            self.start_music.set_volume(self.master_volume)
            self.start_music.play(loops=-1)

    def set_volume(self, volume):
        self.master_volume = max(0.0, min(1.0, volume))
        if self.start_music is not None:
            self.start_music.set_volume(self.master_volume)

    def stop_start_music(self):
        if self.start_music is not None:
            self.start_music.fadeout(700)

    def play_sound(self, frequency, duration=0.08, volume=0.25):
        if not self.enabled:
            return

        try:
            sound = self._create_tone(frequency, duration, volume)
            if sound is not None:
                sound.set_volume(self.master_volume)
                sound.play()
        except (pygame.error, ValueError):
            pass

    def _create_tone(self, frequency=440, duration=0.08, volume=0.25, sample_rate=44100):
        sample_count = int(sample_rate * duration)
        amplitude = int(32767 * volume)
        wave = array.array("h")

        for index in range(sample_count):
            time = index / sample_rate
            value = math.sin(2 * math.pi * frequency * time)
            wave.append(int(value * amplitude))

        return pygame.mixer.Sound(buffer=wave.tobytes())

    def _create_start_music(self, duration=12, sample_rate=44100):
        notes = (
            (220.00, 0.0, 3.0),
            (261.63, 0.0, 3.0),
            (329.63, 0.0, 3.0),
            (196.00, 3.0, 3.0),
            (246.94, 3.0, 3.0),
            (293.66, 3.0, 3.0),
            (174.61, 6.0, 3.0),
            (220.00, 6.0, 3.0),
            (261.63, 6.0, 3.0),
            (196.00, 9.0, 3.0),
            (246.94, 9.0, 3.0),
            (329.63, 9.0, 3.0),
        )
        samples = array.array("h")
        sample_count = int(sample_rate * duration)

        for index in range(sample_count):
            time = index / sample_rate
            value = 0.0
            for frequency, start, note_duration in notes:
                if start <= time < start + note_duration:
                    local_time = time - start
                    fade_in = min(local_time / 0.45, 1.0)
                    fade_out = min((note_duration - local_time) / 0.8, 1.0)
                    envelope = fade_in * fade_out
                    value += math.sin(2 * math.pi * frequency * time) * envelope
            value *= 0.045
            sample = int(max(-1.0, min(1.0, value)) * 32767)
            samples.extend((sample, sample))

        try:
            return pygame.mixer.Sound(buffer=samples.tobytes())
        except (pygame.error, ValueError):
            return None