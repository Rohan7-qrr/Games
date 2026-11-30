import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Window
WIDTH, HEIGHT = 700, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Rock Paper Scissors")

# Colors
WHITE = (255, 255, 255)
BLACK = (30, 30, 30)
BLUE = (70, 130, 180)
GREEN = (50, 180, 100)
RED = (220, 70, 70)
GRAY = (220, 220, 220)

# Fonts
title_font = pygame.font.SysFont("Arial", 40, bold=True)
font = pygame.font.SysFont("Arial", 28)
small_font = pygame.font.SysFont("Arial", 22)

# Choices
choices = ["Rock", "Paper", "Scissors"]

player_score = 0
computer_score = 0
player_choice = "?"
computer_choice = "?"
result = "Choose your move!"

# Button class
class Button:
    def __init__(self, x, y, w, h, text, color):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=10)
        pygame.draw.rect(screen, BLACK, self.rect, 2, border_radius=10)

        txt = small_font.render(self.text, True, WHITE)
        screen.blit(
            txt,
            (
                self.rect.centerx - txt.get_width() // 2,
                self.rect.centery - txt.get_height() // 2,
            ),
        )

    def clicked(self, pos):
        return self.rect.collidepoint(pos)


# Buttons
rock_btn = Button(80, 380, 150, 60, "Rock", BLUE)
paper_btn = Button(275, 380, 150, 60, "Paper", GREEN)
scissors_btn = Button(470, 380, 150, 60, "Scissors", RED)


def play(choice):
    global player_score, computer_score
    global player_choice, computer_choice, result

    player_choice = choice
    computer_choice = random.choice(choices)

    if player_choice == computer_choice:
        result = "Draw!"
    elif (
        (player_choice == "Rock" and computer_choice == "Scissors")
        or (player_choice == "Paper" and computer_choice == "Rock")
        or (player_choice == "Scissors" and computer_choice == "Paper")
    ):
        result = "You Win!"
        player_score += 1
    else:
        result = "Computer Wins!"
        computer_score += 1


clock = pygame.time.Clock()

running = True
while running:
    screen.fill(WHITE)

    # Title
    title = title_font.render("Rock Paper Scissors", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))

    # Score
    score = font.render(
        f"Score   You: {player_score}   Computer: {computer_score}",
        True,
        BLACK,
    )
    screen.blit(score, (170, 90))

    # Choices
    player_txt = font.render(f"You: {player_choice}", True, BLUE)
    computer_txt = font.render(f"Computer: {computer_choice}", True, RED)

    screen.blit(player_txt, (80, 170))
    screen.blit(computer_txt, (80, 220))

    # Result
    result_txt = font.render(result, True, GREEN)
    screen.blit(result_txt, (WIDTH // 2 - result_txt.get_width() // 2, 300))

    # Draw buttons
    rock_btn.draw()
    paper_btn.draw()
    scissors_btn.draw()

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()

            if rock_btn.clicked(pos):
                play("Rock")
            elif paper_btn.clicked(pos):
                play("Paper")
            elif scissors_btn.clicked(pos):
                play("Scissors")

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()