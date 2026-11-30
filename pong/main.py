import pygame

from audio import AudioManager
from config import FPS, HEIGHT, WIDTH
from game import GameState
from ui import GameUI


def main():
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()

    try:
        pygame.mixer.init()
    except pygame.error:
        pass

    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
    pygame.display.set_caption("Pong")
    fullscreen = False

    audio = AudioManager()
    game = GameState()
    ui = GameUI()
    clock = pygame.time.Clock()
    menu_state = "start"

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
                elif not game.started:
                    if menu_state == "start" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        menu_state = "mode_select"
                    elif menu_state == "settings" and event.key == pygame.K_ESCAPE:
                        menu_state = "start"
                    elif menu_state == "mode_select":
                        if event.key == pygame.K_ESCAPE:
                            menu_state = "start"
                        elif event.key == pygame.K_1:
                            game.start_game("computer")
                            audio.stop_start_music()
                        elif event.key == pygame.K_2:
                            game.start_game("multiplayer")
                            audio.stop_start_music()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not game.started:
                menu_position = ui.menu_position(event.pos, screen)
                if menu_position is not None:
                    selected_difficulty = next(
                        (
                            option
                            for option, rect in ui.difficulty_button_rects.items()
                            if rect.collidepoint(menu_position)
                        ),
                        None,
                    )
                    if menu_state == "settings" and selected_difficulty is not None:
                        game.difficulty = selected_difficulty
                    elif menu_state == "settings" and ui.volume_minus_rect.collidepoint(menu_position):
                        audio.set_volume(audio.master_volume - 0.1)
                    elif menu_state == "settings" and ui.volume_plus_rect.collidepoint(menu_position):
                        audio.set_volume(audio.master_volume + 0.1)
                    elif menu_state == "start" and ui.play_button_rect.collidepoint(menu_position):
                        menu_state = "mode_select"
                    elif menu_state == "start" and ui.settings_button_rect.collidepoint(menu_position):
                        menu_state = "settings"
                    elif menu_state == "settings" and ui.back_button_rect.collidepoint(menu_position):
                        menu_state = "start"
                    elif menu_state == "mode_select" and ui.computer_button_rect.collidepoint(menu_position):
                        game.start_game("computer")
                        audio.stop_start_music()
                    elif menu_state == "mode_select" and ui.multiplayer_button_rect.collidepoint(menu_position):
                        game.start_game("multiplayer")
                        audio.stop_start_music()
            elif event.type == pygame.VIDEORESIZE and not fullscreen:
                screen = pygame.display.set_mode(event.size, pygame.RESIZABLE)

        ui.game_surface.blit(ui.background, (0, 0))

        if not game.started:
            ui.draw_menu(menu_state, audio.master_volume, game.difficulty)
        elif not game.game_over:
            game.update(pygame.key.get_pressed(), audio.play_sound)
            ui.draw_game(game)
        else:
            ui.draw_winner(game)

        ui.present(screen)

    pygame.quit()


if __name__ == "__main__":
    main()