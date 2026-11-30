import math
from array import array

import pygame


def create_menu_music():
    sample_rate = pygame.mixer.get_init()[0]
    tempo = 60
    samples_per_chord = round(sample_rate * 60 / tempo * 4)
    transition_samples = sample_rate
    chords = (
        (261.63, 329.63, 392.00, 493.88),
        (220.00, 261.63, 329.63, 392.00),
        (174.61, 220.00, 261.63, 329.63),
        (196.00, 246.94, 293.66, 392.00),
    )
    samples = array("h")
    total_samples = samples_per_chord * len(chords)

    for sample in range(total_samples):
        time = sample / sample_rate
        chord_index = sample // samples_per_chord
        chord_position = sample % samples_per_chord
        transition_start = samples_per_chord - transition_samples
        transition = max(
            0.0,
            (chord_position - transition_start) / transition_samples,
        )
        current_chord = chords[chord_index]
        next_chord = chords[(chord_index + 1) % len(chords)]
        value = 0.0

        for frequency in current_chord:
            value += (1.0 - transition) * math.sin(
                2 * math.pi * frequency * time
            )
        for frequency in next_chord:
            value += transition * math.sin(2 * math.pi * frequency * time)

        samples.append(round(value * 0.035 * 32767))

    return pygame.mixer.Sound(buffer=samples)


def create_background_music():
    sample_rate = pygame.mixer.get_init()[0]
    tempo = 112
    samples_per_step = round(sample_rate * 60 / tempo / 2)
    melody = (
        523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.00, 698.46,
        523.25, 659.25, 783.99, 1046.50, 880.00, 783.99, 659.25, 587.33,
    )
    bass = (
        130.81, 130.81, 196.00, 196.00, 110.00, 110.00, 164.81, 164.81,
        87.31, 87.31, 130.81, 130.81, 98.00, 98.00, 146.83, 146.83,
    )
    samples = array("h")

    for step, melody_frequency in enumerate(melody):
        for sample in range(samples_per_step):
            progress = sample / samples_per_step
            time = (step * samples_per_step + sample) / sample_rate
            melody_envelope = min(1.0, progress * 24, (1 - progress) * 10)
            bass_envelope = min(1.0, progress * 16, (1 - progress) * 8)
            melody_wave = (
                math.sin(2 * math.pi * melody_frequency * time)
                + 0.2 * math.sin(4 * math.pi * melody_frequency * time)
            )
            bass_wave = math.sin(2 * math.pi * bass[step] * time)
            value = (
                0.22 * melody_envelope * melody_wave
                + 0.16 * bass_envelope * bass_wave
            )
            samples.append(round(max(-1.0, min(1.0, value)) * 32767))

    return pygame.mixer.Sound(buffer=samples)
