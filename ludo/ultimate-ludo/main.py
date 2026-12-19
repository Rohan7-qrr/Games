import pygame
from pathlib import Path

from game import Game


WINDOW_SIZE = (960, 700)
BACKGROUND = (24, 32, 48)
PANEL = (35, 46, 65)
TEXT = (245, 247, 250)
MUTED_TEXT = (177, 188, 204)
START_COLOR = (53, 176, 115)
START_HOVER_COLOR = (68, 199, 134)
HELP_COLOR = (66, 133, 244)
HELP_HOVER_COLOR = (92, 155, 248)


def show_start_screen():
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass
    master_volume = 0.35
    music_path = Path(__file__).resolve().parent / "assets" / "background_music.wav"
    if music_path.exists():
        try:
            pygame.mixer.music.load(str(music_path))
            pygame.mixer.music.set_volume(master_volume)
            pygame.mixer.music.play(loops=-1)
        except pygame.error:
            pass

    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Ultimate Ludo")
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("Arial", 64, bold=True)
    subtitle_font = pygame.font.SysFont("Arial", 22)
    button_font = pygame.font.SysFont("Arial", 26, bold=True)
    hint_font = pygame.font.SysFont("Arial", 16)

    start_button = pygame.Rect(0, 0, 240, 66)
    start_button.center = (WINDOW_SIZE[0] // 2, 500)
    help_button = pygame.Rect(0, 0, 180, 54)
    help_button.center = (WINDOW_SIZE[0] // 2, 575)
    help_panel = pygame.Rect(155, 125, 650, 470)
    help_close_button = pygame.Rect(0, 0, 170, 48)
    help_close_button.center = (480, 548)
    panel = pygame.Rect(110, 75, WINDOW_SIZE[0] - 220, 550)
    token_colors = [
        (239, 83, 80),
        (76, 175, 80),
        (255, 202, 40),
        (66, 133, 244),
    ]

    running = True
    start_game = False
    player_count = 4
    human_players = 4
    ai_difficulty = "medium"
    music_enabled = True
    sfx_enabled = True
    game_settings = None
    help_open = False
    player_count_button = pygame.Rect(0, 0, 320, 42)
    player_count_button.center = (480, 310)
    human_count_button = pygame.Rect(0, 0, 320, 42)
    human_count_button.center = (480, 360)
    difficulty_button = pygame.Rect(0, 0, 320, 42)
    difficulty_button.center = (480, 410)
    sound_button = pygame.Rect(0, 0, 320, 42)
    sound_button.center = (480, 465)
    volume_down_button = pygame.Rect(0, 0, 42, 42)
    volume_down_button.center = (625, 515)
    volume_up_button = pygame.Rect(0, 0, 42, 42)
    volume_up_button.center = (675, 515)
    while running:
        mouse_position = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if help_open:
                        help_open = False
                    else:
                        running = False
                elif event.key == pygame.K_h:
                    help_open = not help_open
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if not help_open:
                        start_game = True
                        running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if help_open:
                    if help_close_button.collidepoint(event.pos):
                        help_open = False
                elif help_button.collidepoint(event.pos):
                    help_open = True
                elif start_button.collidepoint(event.pos):
                    start_game = True
                    game_settings = {
                        "player_count": player_count,
                        "human_players": min(human_players, player_count),
                        "difficulty": ai_difficulty,
                        "music_enabled": music_enabled,
                        "sfx_enabled": sfx_enabled,
                        "master_volume": master_volume,
                    }
                    running = False
                elif player_count_button.collidepoint(event.pos):
                    player_count = 2 if player_count == 4 else player_count + 1
                    human_players = min(human_players, player_count)
                elif human_count_button.collidepoint(event.pos):
                    human_players = 1 if human_players == player_count else human_players + 1
                elif difficulty_button.collidepoint(event.pos):
                    ai_difficulty = {
                        "easy": "medium",
                        "medium": "hard",
                        "hard": "easy",
                    }[ai_difficulty]
                elif sound_button.collidepoint(event.pos):
                    music_enabled = not music_enabled
                    sfx_enabled = music_enabled
                    if music_enabled:
                        pygame.mixer.music.set_volume(master_volume)
                        if not pygame.mixer.music.get_busy():
                            if music_path.exists():
                                pygame.mixer.music.play(loops=-1)
                    else:
                        pygame.mixer.music.set_volume(0)
                elif volume_down_button.collidepoint(event.pos):
                    master_volume = max(0.0, master_volume - 0.10)
                    pygame.mixer.music.set_volume(
                        master_volume if music_enabled else 0
                    )
                elif volume_up_button.collidepoint(event.pos):
                    master_volume = min(1.0, master_volume + 0.10)
                    pygame.mixer.music.set_volume(
                        master_volume if music_enabled else 0
                    )

        screen.fill(BACKGROUND)
        pygame.draw.rect(screen, PANEL, panel, border_radius=28)

        title = title_font.render("ULTIMATE LUDO", True, TEXT)
        screen.blit(title, title.get_rect(center=(480, 205)))

        subtitle = subtitle_font.render(
            "Roll the dice. Race your tokens. Rule the board.",
            True,
            MUTED_TEXT,
        )
        screen.blit(subtitle, subtitle.get_rect(center=(480, 263)))

        for index, color in enumerate(token_colors):
            pygame.draw.circle(screen, color, (390 + index * 60, 285), 17)
            pygame.draw.circle(screen, TEXT, (390 + index * 60, 285), 17, 2)

        setting_font = pygame.font.SysFont("Arial", 18, bold=True)
        setting_buttons = (
            (
                player_count_button,
                f"PLAYERS: {player_count}",
            ),
            (
                human_count_button,
                f"HUMAN PLAYERS: {human_players}",
            ),
            (
                difficulty_button,
                f"AI DIFFICULTY: {ai_difficulty.upper()}",
            ),
            (
                sound_button,
                f"SOUND: {'ON' if (music_enabled or sfx_enabled) else 'OFF'}",
            ),
        )
        for button, label_text in setting_buttons:
            button_color = (
                HELP_HOVER_COLOR
                if button.collidepoint(mouse_position)
                else HELP_COLOR
            )
            pygame.draw.rect(screen, button_color, button, border_radius=12)
            setting_label = setting_font.render(label_text, True, TEXT)
            screen.blit(
                setting_label,
                setting_label.get_rect(center=button.center),
            )

        pygame.draw.rect(
            screen,
            HELP_HOVER_COLOR
            if volume_down_button.collidepoint(mouse_position)
            else HELP_COLOR,
            volume_down_button,
            border_radius=10,
        )
        pygame.draw.rect(
            screen,
            HELP_HOVER_COLOR
            if volume_up_button.collidepoint(mouse_position)
            else HELP_COLOR,
            volume_up_button,
            border_radius=10,
        )
        volume_font = pygame.font.SysFont("Arial", 22, bold=True)
        screen.blit(
            volume_font.render("-", True, TEXT),
            volume_font.render("-", True, TEXT).get_rect(
                center=volume_down_button.center
            ),
        )
        screen.blit(
            volume_font.render("+", True, TEXT),
            volume_font.render("+", True, TEXT).get_rect(
                center=volume_up_button.center
            ),
        )
        volume_label = setting_font.render(
            f"VOLUME: {int(master_volume * 100)}%",
            True,
            MUTED_TEXT,
        )
        screen.blit(
            volume_label,
            volume_label.get_rect(center=(480, 515)),
        )

        button_color = (
            START_HOVER_COLOR
            if start_button.collidepoint(mouse_position)
            else START_COLOR
        )
        pygame.draw.rect(screen, button_color, start_button, border_radius=16)
        label = button_font.render("START GAME", True, TEXT)
        screen.blit(label, label.get_rect(center=start_button.center))

        help_button_color = (
            HELP_HOVER_COLOR
            if help_button.collidepoint(mouse_position)
            else HELP_COLOR
        )
        pygame.draw.rect(screen, help_button_color, help_button, border_radius=16)
        help_label = button_font.render("HELP", True, TEXT)
        screen.blit(help_label, help_label.get_rect(center=help_button.center))

        hint = hint_font.render(
            "Press Enter to start  |  H for help  |  Esc to quit",
            True,
            MUTED_TEXT,
        )
        screen.blit(hint, hint.get_rect(center=(480, 600)))

        if help_open:
            pygame.draw.rect(screen, (18, 24, 36), help_panel, border_radius=20)
            pygame.draw.rect(screen, HELP_COLOR, help_panel, width=3, border_radius=20)

            help_title = title_font.render("HOW TO PLAY", True, TEXT)
            screen.blit(
                help_title,
                help_title.get_rect(center=(480, 185)),
            )

            help_lines = [
                "Roll the dice and select a highlighted token to move.",
                "A 6 brings out a token or gives another roll.",
                "Three consecutive 6s end the turn immediately.",
                "Capture, finish a token, or roll 6 for another turn.",
                "Safe squares and stacks of 2+ block captures.",
                "Move all four tokens to the finish to win the game.",
            ]
            for index, line in enumerate(help_lines):
                help_text = subtitle_font.render(line, True, MUTED_TEXT)
                screen.blit(help_text, help_text.get_rect(center=(480, 250 + index * 48)))

            close_color = (
                HELP_HOVER_COLOR
                if help_close_button.collidepoint(mouse_position)
                else HELP_COLOR
            )
            pygame.draw.rect(
                screen,
                close_color,
                help_close_button,
                border_radius=12,
            )
            close_label = button_font.render("CLOSE", True, TEXT)
            screen.blit(
                close_label,
                close_label.get_rect(center=help_close_button.center),
            )

        pygame.display.flip()
        clock.tick(60)

    pygame.mixer.music.stop()
    pygame.quit()
    return game_settings if start_game else None


if __name__ == "__main__":
    while True:
        settings = show_start_screen()
        if settings is None:
            break
        game = Game(**settings)
        result = game.run()
        if result != "menu":
            break
