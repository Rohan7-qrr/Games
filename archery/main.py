import pygame
import random
import os

print(os.getcwd())

pygame.init()
pygame.mixer.init()

# ================= SCREEN =================
WIDTH, HEIGHT = 800, 600
virtual_screen = pygame.Surface((WIDTH, HEIGHT))

current_width, current_height = WIDTH, HEIGHT
fullscreen = False
screen = pygame.display.set_mode((current_width, current_height), pygame.RESIZABLE)
pygame.display.set_caption("Archery Game")

def get_virtual_mouse_pos():
    real_pos = pygame.mouse.get_pos()
    window_width, window_height = screen.get_size()
    ratio = min(window_width / WIDTH, window_height / HEIGHT)
    
    x_offset = (window_width - int(WIDTH * ratio)) // 2
    y_offset = (window_height - int(HEIGHT * ratio)) // 2
    
    rel_x = real_pos[0] - x_offset
    rel_y = real_pos[1] - y_offset
    
    if ratio > 0:
        virtual_x = int(rel_x / ratio)
        virtual_y = int(rel_y / ratio)
    else:
        virtual_x, virtual_y = 0, 0
        
    return virtual_x, virtual_y

def toggle_fullscreen():
    global screen, fullscreen, current_width, current_height
    fullscreen = not fullscreen
    if fullscreen:
        current_width, current_height = screen.get_size()
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((current_width, current_height), pygame.RESIZABLE)

clock = pygame.time.Clock()

# ================= LOAD IMAGES =================
background = pygame.image.load("background.png") 
background = pygame.transform.scale(background, (WIDTH, HEIGHT))

background_night = pygame.image.load("background_night.png") 
background_night = pygame.transform.scale(background_night, (WIDTH, HEIGHT))

arrow_img = pygame.image.load("arrow.png")
arrow_img = pygame.transform.scale(arrow_img, (50, 15))

target_img = pygame.image.load("target.png")
target_img = pygame.transform.scale(target_img, (60, 60))

player_img = pygame.image.load("player.png")
player_img = pygame.transform.scale(player_img, (100, 100))

# Try loading menu background, fallback to normal background
try:
    menu_background = pygame.image.load("menu_background.png")
    menu_background = pygame.transform.scale(menu_background, (WIDTH, HEIGHT))
except Exception as e:
    print("Could not load menu_background.png, using standard background.")
    menu_background = background

# ================= COLORS =================
BLACK = (0, 0, 0)
RED = (200, 0, 0)
BLUE = (0, 120, 255)
GOLD = (255, 215, 0)
WHITE = (255, 255, 255)
DARK_GREEN = (27, 94, 32)
LIGHT_GREEN = (46, 125, 50)
HOVER_GREEN = (67, 160, 71)
CHARCOAL = (33, 33, 33)
HOVER_GRAY = (66, 66, 66)
CRIMSON = (183, 28, 28)
HOVER_RED = (211, 47, 47)

# ================= FONTS =================
def get_font(name, size):
    try:
        return pygame.font.SysFont(name, size)
    except:
        return pygame.font.SysFont(None, size)

font = get_font("Segoe UI", 28)
medium_font = get_font("Segoe UI", 36)
big_font = get_font("Segoe UI", 64)
title_font = get_font("Segoe UI", 60)
small_font = get_font("Segoe UI", 22)

# ================= GAME STATES =================
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_HOW_TO_PLAY = "how_to_play"
STATE_SETTINGS = "settings"

current_state = STATE_MENU

# ================= SETTINGS CONFIG =================
difficulty = "Normal"
sound_enabled = True
sound_volume = 0.5

# ================= LOAD SOUNDS =================
sounds = {}
try:
    sounds["shoot"] = pygame.mixer.Sound("shoot.wav")
    sounds["hit"] = pygame.mixer.Sound("hit.wav")
    sounds["miss"] = pygame.mixer.Sound("miss.wav")
    sounds["game_over"] = pygame.mixer.Sound("game_over.wav")
    sounds["click"] = pygame.mixer.Sound("click.wav")
except Exception as e:
    print("Could not load sound files:", e)

try:
    pygame.mixer.music.load("music.wav")
    pygame.mixer.music.set_volume(sound_volume)
    if sound_enabled:
        pygame.mixer.music.play(-1)
except Exception as e:
    print("Could not load music file:", e)

def play_sound(name):
    if sound_enabled and name in sounds:
        sounds[name].set_volume(sound_volume)
        sounds[name].play()

# ================= PLAYER (BOW) =================
bow = pygame.Rect(40, HEIGHT//2 - 50, 100, 100)
bow_speed = 6

# ================= ARROWS =================
arrows = []
arrow_speed = 10

# ================= TARGET =================
target = pygame.Rect(700, random.randint(100, 500), 60, 60)
target_speed = 3

# ================= GAME VARIABLES =================
score = 0
lives = 5
game_over = False

# ================= BUTTON CLASS =================
class Button:
    def __init__(self, x, y, width, height, text, font_obj, base_color, hover_color, text_color, action_value=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = font_obj
        self.base_color = base_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.action_value = action_value
        self.is_hovered = False
        self.is_pressed = False

    def update_hover(self):
        mouse_pos = get_virtual_mouse_pos()
        self.is_hovered = bool(self.rect.collidepoint(mouse_pos))
        if not self.is_hovered:
            self.is_pressed = False

    def draw(self, surface):
        self.update_hover()
        
        # Color based on hover state
        color = self.hover_color if self.is_hovered else self.base_color
        
        # Slide button down 3px when clicked for feedback
        offset = 3 if self.is_pressed else 0
        draw_rect = self.rect.copy()
        draw_rect.y += offset
        
        # Shadow rect
        shadow_rect = self.rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(surface, (15, 20, 15), shadow_rect, border_radius=12)
        
        # Main rect
        pygame.draw.rect(surface, color, draw_rect, border_radius=12)
        
        # Highlight border
        border_color = GOLD if self.is_hovered else (150, 150, 150)
        pygame.draw.rect(surface, border_color, draw_rect, width=2, border_radius=12)
        
        # Button text
        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=draw_rect.center)
        surface.blit(text_surf, text_rect)

    def handle_event(self, event):
        self.update_hover()
        if self.is_hovered:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.is_pressed = True
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.is_pressed:
                self.is_pressed = False
                play_sound("click")
                return self.action_value
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_pressed = False
        return None

# ================= HELPER FUNCTIONS =================
def draw_transparent_panel(surface, rect, color, alpha, border_radius=15):
    temp_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(temp_surf, (*color, alpha), (0, 0, rect.width, rect.height), border_radius=border_radius)
    surface.blit(temp_surf, rect.topleft)

def draw_text_with_shadow(surface, text, font_obj, color, shadow_color, pos, offset=(2, 2)):
    # Shadow text
    shadow_surf = font_obj.render(text, True, shadow_color)
    shadow_rect = shadow_surf.get_rect(center=(pos[0] + offset[0], pos[1] + offset[1]))
    surface.blit(shadow_surf, shadow_rect)
    
    # Main text
    text_surf = font_obj.render(text, True, color)
    text_rect = text_surf.get_rect(center=pos)
    surface.blit(text_surf, text_rect)

def shoot_arrow():
    arrows.append([bow.right, bow.centery])
    play_sound("shoot")

def move_target():
    global target_speed
    target.y += target_speed
    if target.top <= 0 or target.bottom >= HEIGHT:
        target_speed *= -1

def reset_game():
    global score, lives, arrows, game_over, target_speed
    score = 0
    lives = 5
    arrows = []
    target.y = random.randint(100, 500)
    
    # Setup speed based on difficulty
    if difficulty == "Easy":
        target_speed = 2
    elif difficulty == "Hard":
        target_speed = 5
    else: # Normal
        target_speed = 3
        
    game_over = False
    if sound_enabled:
        try:
            pygame.mixer.music.play(-1)
        except:
            pass

# ================= BUTTON INSTANCES =================
# Menu Buttons
start_btn = Button(250, 240, 300, 60, "START GAME", medium_font, LIGHT_GREEN, HOVER_GREEN, WHITE, "start")
how_to_btn = Button(300, 330, 200, 45, "How to Play", font, CHARCOAL, HOVER_GRAY, WHITE, "how_to")
settings_btn = Button(300, 390, 200, 45, "Settings", font, CHARCOAL, HOVER_GRAY, WHITE, "settings")
quit_btn = Button(300, 450, 200, 45, "Quit", font, CRIMSON, HOVER_RED, WHITE, "quit")

# Back Buttons
how_to_back_btn = Button(325, 490, 150, 45, "Back", font, CHARCOAL, HOVER_GRAY, WHITE, "back")
settings_back_btn = Button(325, 490, 150, 45, "Back", font, CHARCOAL, HOVER_GRAY, WHITE, "back")

# Settings Configuration Buttons
difficulty_btn = Button(250, 200, 300, 50, f"Difficulty: {difficulty}", font, CHARCOAL, HOVER_GRAY, WHITE, "difficulty")
sound_btn = Button(250, 270, 300, 50, f"Sound FX: {'ON' if sound_enabled else 'OFF'}", font, CHARCOAL, HOVER_GRAY, WHITE, "sound")
volume_btn = Button(250, 340, 300, 50, f"Volume: {int(sound_volume * 100)}%", font, CHARCOAL, HOVER_GRAY, WHITE, "volume")
screen_mode_btn = Button(250, 410, 300, 50, f"Display: {'Fullscreen' if fullscreen else 'Windowed'}", font, CHARCOAL, HOVER_GRAY, WHITE, "display")

# Game Over Buttons
restart_btn = Button(220, 380, 160, 45, "Restart", font, LIGHT_GREEN, HOVER_GREEN, WHITE, "restart")
menu_btn = Button(420, 380, 160, 45, "Main Menu", font, CHARCOAL, HOVER_GRAY, WHITE, "menu")

# ================= GAME LOOP =================
running = True

while running:
    clock.tick(60)
    
    # ------------------ EVENT PROCESSING ------------------
    events = pygame.event.get()
    for event in events:
        if event.type == pygame.QUIT:
            running = False
            
        elif event.type == pygame.VIDEORESIZE:
            if not fullscreen:
                current_width, current_height = event.size
                screen = pygame.display.set_mode((current_width, current_height), pygame.RESIZABLE)
                
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_F11 or event.key == pygame.K_f:
                toggle_fullscreen()
                screen_mode_btn.text = f"Display: {'Fullscreen' if fullscreen else 'Windowed'}"
            
        if current_state == STATE_MENU:
            a1 = start_btn.handle_event(event)
            a2 = how_to_btn.handle_event(event)
            a3 = settings_btn.handle_event(event)
            a4 = quit_btn.handle_event(event)
            action = a1 or a2 or a3 or a4
            
            if action == "start":
                reset_game()
                current_state = STATE_PLAYING
            elif action == "how_to":
                current_state = STATE_HOW_TO_PLAY
            elif action == "settings":
                current_state = STATE_SETTINGS
            elif action == "quit":
                running = False
                
        elif current_state == STATE_HOW_TO_PLAY:
            action = how_to_back_btn.handle_event(event)
            if action == "back":
                current_state = STATE_MENU
                
        elif current_state == STATE_SETTINGS:
            a1 = difficulty_btn.handle_event(event)
            a2 = sound_btn.handle_event(event)
            a3 = volume_btn.handle_event(event)
            a4 = screen_mode_btn.handle_event(event)
            a5 = settings_back_btn.handle_event(event)
            action = a1 or a2 or a3 or a4 or a5
            
            if action == "difficulty":
                if difficulty == "Easy":
                    difficulty = "Normal"
                elif difficulty == "Normal":
                    difficulty = "Hard"
                else:
                    difficulty = "Easy"
                difficulty_btn.text = f"Difficulty: {difficulty}"
            elif action == "sound":
                sound_enabled = not sound_enabled
                sound_btn.text = f"Sound FX: {'ON' if sound_enabled else 'OFF'}"
                if sound_enabled:
                    try:
                        pygame.mixer.music.set_volume(sound_volume)
                        pygame.mixer.music.unpause()
                        if not pygame.mixer.music.get_busy():
                            pygame.mixer.music.play(-1)
                    except:
                        pass
                else:
                    try:
                        pygame.mixer.music.pause()
                    except:
                        pass
            elif action == "volume":
                sound_volume += 0.1
                if sound_volume > 1.01:
                    sound_volume = 0.0
                sound_volume = round(sound_volume, 1)
                volume_btn.text = f"Volume: {int(sound_volume * 100)}%"
                try:
                    pygame.mixer.music.set_volume(sound_volume)
                except:
                    pass
            elif action == "display":
                toggle_fullscreen()
                screen_mode_btn.text = f"Display: {'Fullscreen' if fullscreen else 'Windowed'}"
            elif action == "back":
                current_state = STATE_MENU
                
        elif current_state == STATE_PLAYING:
            if not game_over:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        shoot_arrow()
            else:
                # Key press shortcuts
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        reset_game()
                    elif event.key == pygame.K_ESCAPE:
                        current_state = STATE_MENU
                # Mouse buttons
                a1 = restart_btn.handle_event(event)
                a2 = menu_btn.handle_event(event)
                action = a1 or a2
                
                if action == "restart":
                    reset_game()
                elif action == "menu":
                    current_state = STATE_MENU

    # ------------------ PHYSICS & UPDATE ------------------
    if current_state == STATE_PLAYING and not game_over:
        # Bow movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] and bow.top > 0:
            bow.y -= bow_speed
        if keys[pygame.K_DOWN] and bow.bottom < HEIGHT:
            bow.y += bow_speed

        # Move arrows
        for arrow in arrows[:]:
            arrow[0] += arrow_speed
            arrow_rect = pygame.Rect(arrow[0], arrow[1], 50, 15)

            if arrow[0] > WIDTH:
                arrows.remove(arrow)
                lives -= 1
                play_sound("miss")
            elif arrow_rect.colliderect(target):
                arrows.remove(arrow)
                score += 5
                target.y = random.randint(100, 500)
                play_sound("hit")

        # Move target
        move_target()

        # Increase difficulty
        if score % 20 == 0 and score != 0:
            sign = 1 if target_speed >= 0 else -1
            if difficulty == "Easy":
                target_speed = sign * (2 + score // 30)
            elif difficulty == "Hard":
                target_speed = sign * (5 + score // 10)
            else: # Normal
                target_speed = sign * (3 + score // 20)

        # Game over condition
        if lives <= 0:
            if not game_over:
                play_sound("game_over")
                try:
                    pygame.mixer.music.fadeout(1000)
                except:
                    pass
            game_over = True

    # ------------------ RENDERING ------------------
    if current_state == STATE_MENU:
        virtual_screen.blit(menu_background, (0, 0))
        # Draw a beautiful glassy content box
        draw_transparent_panel(virtual_screen, pygame.Rect(180, 50, 440, 500), (10, 25, 10), 190, border_radius=20)
        
        # Title
        draw_text_with_shadow(virtual_screen, "ARCHERY GAME", title_font, GOLD, BLACK, (WIDTH // 2, 130), offset=(3, 3))
        
        # Buttons
        start_btn.draw(virtual_screen)
        how_to_btn.draw(virtual_screen)
        settings_btn.draw(virtual_screen)
        quit_btn.draw(virtual_screen)
        
    elif current_state == STATE_HOW_TO_PLAY:
        virtual_screen.blit(menu_background, (0, 0))
        
        # Panel
        draw_transparent_panel(virtual_screen, pygame.Rect(80, 50, 640, 500), (10, 25, 10), 210, border_radius=20)
        draw_text_with_shadow(virtual_screen, "HOW TO PLAY", big_font, GOLD, BLACK, (WIDTH // 2, 110))
        
        # Instructions text
        instructions = [
            "• Use UP and DOWN arrow keys to move the bow.",
            "• Press SPACEBAR to shoot arrows at the target.",
            "• Hit the target to score +5 points.",
            "• Letting an arrow go off-screen costs 1 life.",
            "• Score 20+ points to speed up the target!",
            "• The game ends when your lives reach 0."
        ]
        
        y_offset = 180
        for line in instructions:
            text_surf = font.render(line, True, WHITE)
            text_rect = text_surf.get_rect(topleft=(120, y_offset))
            virtual_screen.blit(text_surf, text_rect)
            y_offset += 45
            
        how_to_back_btn.draw(virtual_screen)
        
    elif current_state == STATE_SETTINGS:
        virtual_screen.blit(menu_background, (0, 0))
        
        # Panel
        draw_transparent_panel(virtual_screen, pygame.Rect(180, 50, 440, 500), (10, 25, 10), 210, border_radius=20)
        draw_text_with_shadow(virtual_screen, "SETTINGS", big_font, GOLD, BLACK, (WIDTH // 2, 120))
        
        # Draw buttons
        difficulty_btn.draw(virtual_screen)
        sound_btn.draw(virtual_screen)
        volume_btn.draw(virtual_screen)
        screen_mode_btn.draw(virtual_screen)
        settings_back_btn.draw(virtual_screen)
        
    elif current_state == STATE_PLAYING:
        # Draw game background
        virtual_screen.blit(background_night, (0, 0))
        
        # Draw Bow
        virtual_screen.blit(player_img, (bow.x, bow.y))

        # Draw Arrows
        for arrow in arrows:
            virtual_screen.blit(arrow_img, (arrow[0], arrow[1]))

        # Draw Target
        virtual_screen.blit(target_img, (target.x, target.y))

        # HUD
        virtual_screen.blit(font.render(f"Score: {score}", True, GOLD), (10, 10))
        virtual_screen.blit(font.render(f"Lives: {lives}", True, WHITE), (10, 45))
        virtual_screen.blit(small_font.render(f"Diff: {difficulty}", True, WHITE), (10, 80))

        # Game Over Overlay
        if game_over:
            # Semi-transparent backing panel
            draw_transparent_panel(virtual_screen, pygame.Rect(150, 120, 500, 360), (30, 10, 10), 220, border_radius=20)
            
            draw_text_with_shadow(virtual_screen, "GAME OVER", big_font, RED, BLACK, (WIDTH // 2, 210))
            
            final_score_surf = font.render(f"Final Score: {score}", True, WHITE)
            final_score_rect = final_score_surf.get_rect(center=(WIDTH // 2, 290))
            virtual_screen.blit(final_score_surf, final_score_rect)
            
            # Interactive Buttons
            restart_btn.draw(virtual_screen)
            menu_btn.draw(virtual_screen)

    # ------------------ SCALING & DRAWING TO REAL SCREEN ------------------
    window_width, window_height = screen.get_size()
    ratio = min(window_width / WIDTH, window_height / HEIGHT)
    new_width = int(WIDTH * ratio)
    new_height = int(HEIGHT * ratio)
    
    scaled_surf = pygame.transform.scale(virtual_screen, (new_width, new_height))
    
    x_offset = (window_width - new_width) // 2
    y_offset = (window_height - new_height) // 2
    
    screen.fill(BLACK)
    screen.blit(scaled_surf, (x_offset, y_offset))
    pygame.display.update()

pygame.quit()