from array import array
from io import BytesIO
import math
import random
import wave

import pygame


class DiceSound:
    def __init__(self, enabled=True, volume=0.35):
        self.sound = None
        self.enabled = enabled
        if not enabled:
            return
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except pygame.error:
                return

        try:
            self.sound = pygame.mixer.Sound(file=self._create_roll_audio())
            self.sound.set_volume(max(0.0, min(1.0, volume)))
        except pygame.error:
            self.sound = None

    def play(self):
        if self.enabled and self.sound is not None:
            self.sound.play()

    @staticmethod
    def _create_roll_audio():
        sample_rate = 22050
        duration = 0.72
        rng = random.Random(7)
        samples = array("h")

        for index in range(int(sample_rate * duration)):
            time = index / sample_rate
            pulse_time = time % 0.085
            rattle = math.exp(-pulse_time * 48)
            fade = min(1.0, time * 35, (duration - time) * 12)
            noise = rng.uniform(-1.0, 1.0)
            click = math.sin(2 * math.pi * 140 * time)
            sample = (
                noise * (0.12 + 0.5 * rattle)
                + click * 0.18 * rattle
            )
            samples.append(round(max(-1.0, min(1.0, sample * fade)) * 32767))

        audio_file = BytesIO()
        with wave.open(audio_file, "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(samples.tobytes())
        audio_file.seek(0)
        return audio_file
