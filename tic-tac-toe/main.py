import random
import sys

import pygame


WINDOW_WIDTH = 700
WINDOW_HEIGHT = 800
MIN_WIDTH = 500
MIN_HEIGHT = 600

BACKGROUND = (12, 20, 35)
PANEL = (18, 24, 38)
CELL = (30, 30, 30)
CELL_HOVER = (42, 42, 54)
GRID = (51, 66, 99)
WHITE = (245, 245, 245)
CYAN = (0, 229, 255)
PINK = (255, 64, 129)
GREEN = (0, 200, 83)
BLUE = (41, 98, 255)
RED = (255, 23, 68)

WINNING_COMBINATIONS = (
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6),
)


class TicTacToe:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Responsive Tic Tac Toe")
        self.screen = pygame.display.set_mode(
            (WINDOW_WIDTH, WINDOW_HEIGHT),
            pygame.RESIZABLE,
        )
        self.clock = pygame.time.Clock()

        self.board = [""] * 9
        self.current_player = random.choice(("X", "O"))
        self.player_x_score = 0
        self.player_o_score = 0
        self.draw_score = 0
        self.winning_cells = []
        self.round_over = False
        self.status = f"{self.current_player}'s Turn"

    def reset_board(self) -> None:
        self.board = [""] * 9
        self.current_player = random.choice(("X", "O"))
        self.winning_cells = []
        self.round_over = False
        self.status = f"{self.current_player}'s Turn"

    def new_game(self) -> None:
        self.player_x_score = 0
        self.player_o_score = 0
        self.draw_score = 0
        self.reset_board()

    def get_winner(self):
        for combo in WINNING_COMBINATIONS:
            a, b, c = combo
            if self.board[a] and self.board[a] == self.board[b] == self.board[c]:
                return self.board[a], combo
        if "" not in self.board:
            return "Draw", ()
        return None, ()

    def make_move(self, index: int) -> None:
        if self.round_over or self.board[index]:
            return

        self.board[index] = self.current_player
        winner, winning_cells = self.get_winner()

        if winner is not None:
            self.round_over = True
            if winner == "Draw":
                self.draw_score += 1
                self.status = "It's a Draw!"
            else:
                self.winning_cells = list(winning_cells)
                if winner == "X":
                    self.player_x_score += 1
                else:
                    self.player_o_score += 1
                self.status = f"{winner} Wins!"
            return

        self.current_player = "O" if self.current_player == "X" else "X"
        self.status = f"{self.current_player}'s Turn"

    def board_rect(self):
        width, height = self.screen.get_size()
        board_size = min(int(width * 0.70), int(height * 0.58), 460)
        board_size = max(board_size, 330)
        top = int(height * 0.25)
        left = (width - board_size) // 2
        return pygame.Rect(left, top, board_size, board_size)

    def control_rects(self):
        width, height = self.screen.get_size()
        button_width = min(180, max(140, int(width * 0.24)))
        button_height = 48
        gap = 12
        total_width = button_width * 2 + gap
        left = (width - total_width) // 2
        top = height - 70
        return (
            pygame.Rect(left, top, button_width, button_height),
            pygame.Rect(left + button_width + gap, top, button_width, button_height),
        )

    def draw_background(self) -> None:
        width, height = self.screen.get_size()
        self.screen.fill(BACKGROUND)

        for y in range(height):
            blend = y / max(height - 1, 1)
            red = int(9 + (18 - 9) * blend)
            green = int(17 + (18 - 17) * blend)
            blue = int(35 + (18 - 35) * blend)
            pygame.draw.line(self.screen, (red, green, blue), (0, y), (width, y))

        for x in range(0, width, 44):
            pygame.draw.line(self.screen, (24, 36, 64), (x, 0), (x, height))
        for y in range(0, height, 44):
            pygame.draw.line(self.screen, (24, 36, 64), (0, y), (width, y))

    def font(self, size: int, bold: bool = False):
        return pygame.font.SysFont("arial", size, bold=bold)

    def draw_centered_text(self, text, y, size, color, bold=True) -> pygame.Rect:
        surface = self.font(size, bold).render(text, True, color)
        rect = surface.get_rect(center=(self.screen.get_width() // 2, y))
        self.screen.blit(surface, rect)
        return rect

    def draw_board(self, mouse_pos) -> list[pygame.Rect]:
        board_rect = self.board_rect()
        cell_size = board_rect.width // 3
        gap = max(6, int(cell_size * 0.055))
        cell_rects = []

        for index in range(9):
            row, column = divmod(index, 3)
            rect = pygame.Rect(
                board_rect.left + column * cell_size + gap // 2,
                board_rect.top + row * cell_size + gap // 2,
                cell_size - gap,
                cell_size - gap,
            )
            cell_rects.append(rect)

            color = CELL
            if index in self.winning_cells:
                color = GREEN
            elif rect.collidepoint(mouse_pos) and not self.board[index] and not self.round_over:
                color = CELL_HOVER

            pygame.draw.rect(self.screen, color, rect, border_radius=12)

            mark = self.board[index]
            if mark:
                mark_color = CYAN if mark == "X" else PINK
                text = self.font(max(32, int(cell_size * 0.58)), True).render(mark, True, mark_color)
                text_rect = text.get_rect(center=rect.center)
                self.screen.blit(text, text_rect)

        return cell_rects

    def draw_button(self, rect: pygame.Rect, text: str, color: tuple, mouse_pos) -> None:
        hover = rect.collidepoint(mouse_pos)
        button_color = tuple(min(255, value + 18) for value in color) if hover else color
        pygame.draw.rect(self.screen, button_color, rect, border_radius=10)
        label = self.font(16, True).render(text, True, WHITE)
        label_rect = label.get_rect(center=rect.center)
        self.screen.blit(label, label_rect)

    def draw(self) -> None:
        mouse_pos = pygame.mouse.get_pos()
        width = self.screen.get_width()

        self.draw_background()
        title_size = min(42, max(28, int(width * 0.055)))
        self.draw_centered_text("TIC TAC TOE", int(self.screen.get_height() * 0.07), title_size, WHITE)

        score_text = (
            f"X : {self.player_x_score}     "
            f"O : {self.player_o_score}     "
            f"Draws : {self.draw_score}"
        )
        self.draw_centered_text(score_text, int(self.screen.get_height() * 0.145), 18, CYAN)

        status_color = GREEN if self.round_over else WHITE
        self.draw_centered_text(self.status, int(self.screen.get_height() * 0.195), 20, status_color)

        self.draw_board(mouse_pos)
        reset_rect, new_game_rect = self.control_rects()
        self.draw_button(reset_rect, "Reset Board", BLUE, mouse_pos)
        self.draw_button(new_game_rect, "New Game", RED, mouse_pos)
        pygame.display.flip()

    def run(self) -> None:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return

                if event.type == pygame.VIDEORESIZE:
                    width = max(MIN_WIDTH, event.w)
                    height = max(MIN_HEIGHT, event.h)
                    self.screen = pygame.display.set_mode(
                        (width, height),
                        pygame.RESIZABLE,
                    )

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = event.pos
                    reset_rect, new_game_rect = self.control_rects()

                    if reset_rect.collidepoint(mouse_pos):
                        self.reset_board()
                    elif new_game_rect.collidepoint(mouse_pos):
                        self.new_game()
                    else:
                        board_rect = self.board_rect()
                        if board_rect.collidepoint(mouse_pos):
                            cell_size = board_rect.width // 3
                            column = (mouse_pos[0] - board_rect.left) // cell_size
                            row = (mouse_pos[1] - board_rect.top) // cell_size
                            if 0 <= row < 3 and 0 <= column < 3:
                                self.make_move(row * 3 + column)

            self.draw()
            self.clock.tick(60)


if __name__ == "__main__":
    try:
        TicTacToe().run()
    except pygame.error as error:
        print(f"Pygame error: {error}", file=sys.stderr)
        raise
