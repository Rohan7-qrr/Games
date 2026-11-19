from array import array
import math
import random
import sys
import warnings

import pygame

from config import HEIGHT, WIDTH
from high_score import save_high_score
from renderer import (
    HELP_BACK_BUTTON,
    MENU_SETTINGS_BUTTON,
    MENU_START_BUTTON,
    SETTINGS_BACK_BUTTON,
    SETTINGS_HELP_BUTTON,
    VOLUME_SLIDER,
    draw_frame,
)
from state import GameState


SPAWN_GOLD = pygame.USEREVENT + 1
SPAWN_RED = pygame.USEREVENT + 2


def _create_background_music() -> pygame.mixer.Sound:
    mixer_settings = pygame.mixer.get_init()
    if mixer_settings is None:
        raise RuntimeError("Pygame's audio mixer is not initialized.")

    sample_rate, sample_format, channels = mixer_settings
    if sample_format != -16:
        raise RuntimeError("Background music requires a signed 16-bit audio mixer.")

    melody = (
        72,
        75,
        79,
        None,
        82,
        79,
        75,
        None,
        74,
        77,
        81,
        None,
        84,
        81,
        77,
        None,
    )
    bass = (48, 48, 53, 53, 55, 55, 50, 50)
    note_duration = 0.2
    frames_per_note = int(sample_rate * note_duration)
    fade_frames = int(sample_rate * 0.01)
    samples = array("h")

    for index, note in enumerate(melody):
        melody_frequency = 0 if note is None else 440 * 2 ** ((note - 69) / 12)
        bass_note = bass[index // 2]
        bass_frequency = 440 * 2 ** ((bass_note - 69) / 12)

        for frame in range(frames_per_note):
            fade = min(
                1,
                frame / fade_frames,
                (frames_per_note - frame - 1) / fade_frames,
            )
            time = frame / sample_rate
            value = 0.3 * (
                math.sin(2 * math.pi * melody_frequency * time)
                + 0.45 * math.sin(2 * math.pi * bass_frequency * time)
            )
            sample = max(-32767, min(32767, int(value * fade * 32767)))
            samples.extend([sample] * channels)

    return pygame.mixer.Sound(buffer=samples.tobytes())


class AsteroidMiner:
    def __init__(self) -> None:
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Asteroid Miner")
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.SysFont(None, 72)
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
        self.state = GameState()
        self.background_music: pygame.mixer.Sound | None = None
        if pygame.mixer.get_init() is None:
            warnings.warn(
                "Background music is disabled because Pygame audio is unavailable.",
                RuntimeWarning,
                stacklevel=2,
            )
        else:
            self.background_music = _create_background_music()
            self.background_music.set_volume(self.state.music_volume)
            self.background_music.play(loops=-1)
        self.reset_game()

    def _set_music_volume(self, x: int) -> None:
        slider = VOLUME_SLIDER
        self.state.music_volume = max(
            0.0, min(1.0, (x - slider.left) / slider.width)
        )
        if self.background_music is not None:
            self.background_music.set_volume(self.state.music_volume)

    def reset_game(self) -> None:
        state = self.state
        state.player.x = WIDTH // 2 - 25
        state.player.y = HEIGHT - 70
        state.score = 0
        state.lives = 3
        state.level = 1
        state.bullets = []
        state.gold_asteroids = []
        state.red_asteroids = []
        state.player_shot_cooldown = 0
        self._set_asteroid_spawn_timers()

    def _set_asteroid_spawn_timers(self) -> None:
        level = self.state.level
        pygame.time.set_timer(SPAWN_GOLD, max(300, 650 - level * 40))
        pygame.time.set_timer(SPAWN_RED, max(400, 950 - level * 50))

    def spawn_gold_asteroid(self) -> None:
        size = random.randint(22, 34)
        self.state.gold_asteroids.append(
            pygame.Rect(random.randint(0, WIDTH - size), -size, size, size)
        )

    def spawn_red_asteroid(self) -> None:
        size = random.randint(24, 42)
        self.state.red_asteroids.append(
            pygame.Rect(random.randint(0, WIDTH - size), -size, size, size)
        )

    def handle_events(self) -> None:
        state = self.state
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if state.mode == "menu" and event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if MENU_START_BUTTON.collidepoint(event.pos):
                        state.mode = "playing"
                        self.reset_game()
                    elif MENU_SETTINGS_BUTTON.collidepoint(event.pos):
                        state.mode = "settings"

            elif state.mode == "settings":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    state.mode = "menu"
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if SETTINGS_HELP_BUTTON.collidepoint(event.pos):
                        state.mode = "help"
                    elif SETTINGS_BACK_BUTTON.collidepoint(event.pos):
                        state.mode = "menu"
                    elif VOLUME_SLIDER.inflate(10, 24).collidepoint(event.pos):
                        self._set_music_volume(event.pos[0])
                elif event.type == pygame.MOUSEMOTION and event.buttons[0]:
                    self._set_music_volume(event.pos[0])

            elif state.mode == "help":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    state.mode = "settings"
                elif (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and HELP_BACK_BUTTON.collidepoint(event.pos)
                ):
                    state.mode = "settings"

            if state.mode == "gameover" and event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_r):
                    state.mode = "playing"
                    self.reset_game()

            if (
                state.mode == "playing"
                and event.type == pygame.KEYDOWN
                and event.key == pygame.K_SPACE
            ):
                if state.player_shot_cooldown <= 0:
                    state.bullets.append(
                        pygame.Rect(state.player.centerx - 2, state.player.y - 10, 4, 12)
                    )
                    state.player_shot_cooldown = 220

            if state.mode == "playing" and event.type == SPAWN_GOLD:
                self.spawn_gold_asteroid()

            if state.mode == "playing" and event.type == SPAWN_RED:
                self.spawn_red_asteroid()

    def update(self) -> None:
        state = self.state
        if state.mode != "playing":
            return

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            state.player.x -= state.player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            state.player.x += state.player_speed
        state.player.x = max(0, min(state.player.x, WIDTH - state.player.width))

        if state.player_shot_cooldown > 0:
            state.player_shot_cooldown -= self.clock.get_time()

        for bullet in state.bullets[:]:
            bullet.y -= 9
            if bullet.y < -10:
                state.bullets.remove(bullet)
                continue

            for asteroid in state.gold_asteroids[:]:
                if bullet.colliderect(asteroid):
                    state.bullets.remove(bullet)
                    state.gold_asteroids.remove(asteroid)
                    state.score += 20
                    break
            else:
                for asteroid in state.red_asteroids[:]:
                    if bullet.colliderect(asteroid):
                        state.bullets.remove(bullet)
                        state.red_asteroids.remove(asteroid)
                        state.score += 10
                        break

        for asteroid in state.gold_asteroids[:]:
            asteroid.y += 4 + state.level // 2
            if asteroid.colliderect(state.player):
                state.gold_asteroids.remove(asteroid)
                state.score += 15
            elif asteroid.y > HEIGHT:
                state.gold_asteroids.remove(asteroid)

        for asteroid in state.red_asteroids[:]:
            asteroid.y += 5 + state.level // 2
            if asteroid.colliderect(state.player):
                state.red_asteroids.remove(asteroid)
                state.lives -= 1
                if state.lives <= 0:
                    state.high_score = max(state.high_score, state.score)
                    save_high_score(state.high_score)
                    state.mode = "gameover"
            elif asteroid.y > HEIGHT:
                state.red_asteroids.remove(asteroid)

        level = 1 + state.score // 120
        if level != state.level:
            state.level = level
            self._set_asteroid_spawn_timers()

    def run(self) -> None:
        while True:
            self.handle_events()
            self.update()
            draw_frame(
                self.screen,
                self.state,
                self.title_font,
                self.font,
                self.small_font,
            )
            pygame.display.flip()
            self.clock.tick(60)


def run_game() -> None:
    AsteroidMiner().run()
