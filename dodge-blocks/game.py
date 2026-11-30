import json
import random
import warnings

import pygame

from falling_block import FallingBlock
from music import create_background_music, create_menu_music
from player import Player
from renderer import GameRenderer
from settings import (
    BLOCK_SPAWN_INTERVAL,
    BLOCK_WIDTH,
    HEIGHT,
    HIGH_SCORE_FILE,
    SPAWN_BLOCK,
    WIDTH,
)


class DodgeBlocksGame:
    def __init__(self):
        pygame.mixer.pre_init(frequency=22050, size=-16, channels=1, buffer=512)
        pygame.init()
        self.windowed_size = (WIDTH, HEIGHT)
        self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        pygame.display.set_caption("Dodge the Blocks")
        self.clock = pygame.time.Clock()
        self.player = Player()
        self.blocks = []
        self.score = 0
        self.high_score = self._load_high_score()
        self.game_over = False
        self.started = False
        self.settings_open = False
        self.help_open = False
        self.sound_enabled = True
        self.music_volume = 0.7
        self.dragging_volume = False
        self.fullscreen = False
        self.game_speed = 1.0
        self.spawn_delay = BLOCK_SPAWN_INTERVAL
        self.renderer = GameRenderer(self.canvas)
        self.renderer.set_display_surface(self.screen)

        self.background_music = None
        self.menu_music = None
        if pygame.mixer.get_init() is None:
            warnings.warn(
                "Audio is unavailable; background music is disabled.",
                RuntimeWarning,
                stacklevel=2,
            )
            self.sound_enabled = False
        else:
            self.background_music = create_background_music()
            self.menu_music = create_menu_music()
            self._apply_audio_state()

    def _load_high_score(self):
        try:
            with open(HIGH_SCORE_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
                if isinstance(data, dict) and "high_score" in data:
                    return int(data["high_score"])
        except (FileNotFoundError, json.JSONDecodeError, TypeError, ValueError):
            return 0
        return 0

    def _save_high_score(self):
        with open(HIGH_SCORE_FILE, "w", encoding="utf-8") as file:
            json.dump({"high_score": self.high_score}, file)

    def _sync_music_volume(self):
        volume = self.music_volume if self.sound_enabled else 0.0
        if self.menu_music is not None:
            self.menu_music.set_volume(volume)
        if self.background_music is not None:
            self.background_music.set_volume(volume)

    def _apply_audio_state(self):
        if not self.sound_enabled:
            if self.menu_music is not None:
                self.menu_music.stop()
            if self.background_music is not None:
                self.background_music.stop()
            return

        if self.started:
            if self.menu_music is not None:
                self.menu_music.stop()
            if self.background_music is not None:
                self.background_music.play(loops=-1)
        else:
            if self.background_music is not None:
                self.background_music.stop()
            if self.menu_music is not None:
                self.menu_music.play(loops=-1)

        self._sync_music_volume()

    def _set_volume_from_pos(self, pos):
        slider = self.renderer.sound_volume_rect
        if slider is None:
            return

        percentage = (pos[0] - slider.left) / slider.width
        percentage = max(0.0, min(1.0, percentage))
        self.music_volume = percentage
        self.sound_enabled = self.music_volume > 0.0
        self._apply_audio_state()

    def _start_game(self):
        self.started = True
        self.game_over = False
        self.settings_open = False
        self.help_open = False
        self.blocks = []
        self.score = 0
        self.game_speed = 1.0
        self.spawn_delay = BLOCK_SPAWN_INTERVAL
        self.player.reset()
        pygame.time.set_timer(SPAWN_BLOCK, self.spawn_delay)
        self._apply_audio_state()

    def _restart_game(self):
        self._start_game()

    def _toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.screen = pygame.display.set_mode(
                self.windowed_size, pygame.RESIZABLE
            )
        self.renderer.set_display_surface(self.screen)

    def _spawn_block(self):
        x = random.randint(0, WIDTH - BLOCK_WIDTH)
        variant_roll = random.random()
        variant = "standard"
        if variant_roll > 0.88:
            variant = "wide"
        elif variant_roll > 0.72:
            variant = "narrow"
        elif variant_roll > 0.55:
            variant = "fast"

        self.blocks.append(FallingBlock(x, variant=variant, speed_multiplier=1.0 + self.score * 0.03))

    def run(self):
        running = True
        try:
            while running:
                self.clock.tick(60)
                running = self._handle_events()
                self._update()
                self._draw()
        finally:
            pygame.quit()

    def _handle_events(self):
        running = True
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE and not self.fullscreen:
                self.windowed_size = event.size
                self.screen = pygame.display.set_mode(
                    self.windowed_size, pygame.RESIZABLE
                )
                self.renderer.set_display_surface(self.screen)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self._toggle_fullscreen()
            elif (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_ESCAPE
                and self.fullscreen
            ):
                self._toggle_fullscreen()
            elif (
                event.type == pygame.KEYDOWN
                and not self.started
                and event.key in (pygame.K_RETURN, pygame.K_SPACE)
            ):
                self._start_game()
            elif (
                event.type == pygame.KEYDOWN
                and self.game_over
                and event.key in (pygame.K_RETURN, pygame.K_SPACE)
            ):
                self._restart_game()
            elif (
                event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and not self.started
            ):
                mouse_pos = self.renderer.to_game_coordinates(event.pos)
                if mouse_pos is None:
                    continue
                if self.renderer.settings_button_rect.collidepoint(mouse_pos):
                    self.settings_open = not self.settings_open
                    if not self.settings_open:
                        self.help_open = False
                elif self.settings_open and self.renderer.sound_toggle_rect.collidepoint(
                    mouse_pos
                ):
                    self.sound_enabled = not self.sound_enabled
                    if not self.sound_enabled:
                        self.music_volume = 0.0
                    elif self.music_volume <= 0.0:
                        self.music_volume = 0.5
                    self._apply_audio_state()
                elif self.settings_open and self.renderer.sound_volume_rect.collidepoint(
                    mouse_pos
                ):
                    self.dragging_volume = True
                    self._set_volume_from_pos(mouse_pos)
                elif self.settings_open and self.renderer.help_button_rect.collidepoint(
                    mouse_pos
                ):
                    self.help_open = not self.help_open
                elif self.renderer.start_button_rect.collidepoint(mouse_pos):
                    self._start_game()
                elif self.settings_open:
                    self.settings_open = False
                    self.help_open = False
            elif (
                self.settings_open
                and self.dragging_volume
                and event.type == pygame.MOUSEMOTION
            ):
                mouse_pos = self.renderer.to_game_coordinates(event.pos)
                if mouse_pos is not None:
                    self._set_volume_from_pos(mouse_pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_volume = False
            elif event.type == SPAWN_BLOCK and self.started and not self.game_over:
                self._spawn_block()
                self.spawn_delay = max(280, BLOCK_SPAWN_INTERVAL - self.score * 18)
                pygame.time.set_timer(SPAWN_BLOCK, self.spawn_delay)
        return running

    def _update(self):
        keys = pygame.key.get_pressed()
        if not self.started or self.game_over:
            return

        self.player.update(keys)
        self.game_speed = 1.0 + self.score * 0.04
        for block in self.blocks[:]:
            block.update()

            if self.player.rect.colliderect(block.rect):
                self.game_over = True
                self.high_score = max(self.high_score, self.score)
                self._save_high_score()
                break

            if block.rect.top > HEIGHT:
                self.blocks.remove(block)
                self.score += 1
                self.high_score = max(self.high_score, self.score)
                self._save_high_score()

    def _draw(self):
        mouse_pos = self.renderer.to_game_coordinates(pygame.mouse.get_pos())
        if mouse_pos is None:
            mouse_pos = (-1, -1)
        if self.started:
            self.renderer.draw(
                self.player,
                self.blocks,
                self.score,
                self.game_over,
                self.high_score,
                self.game_speed,
            )
        else:
            self.renderer.draw_menu(
                mouse_pos,
                self.sound_enabled,
                self.music_volume,
                self.settings_open,
                self.help_open,
                self.high_score,
            )
