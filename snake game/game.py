import tkinter as tk
import random
import time
import os
import math

import constants as c
from sound import SoundManager


class SnakeGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Neon Cyber-Snake")
        self.root.resizable(True, True)
        self.root.minsize(c.WINDOW_WIDTH, c.WINDOW_HEIGHT)

        # Center window on screen
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x_c = (screen_width // 2) - (c.WINDOW_WIDTH // 2)
        y_c = (screen_height // 2) - (c.WINDOW_HEIGHT // 2)
        self.root.geometry(f"{c.WINDOW_WIDTH}x{c.WINDOW_HEIGHT}+{x_c}+{y_c}")

        self.canvas = tk.Canvas(self.root, width=c.WINDOW_WIDTH, height=c.WINDOW_HEIGHT,
                    bg=c.COLOR_BG, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        self.view_scale = 1.0
        self.view_offset_x = 0
        self.view_offset_y = 0
        self._last_canvas_size = (c.WINDOW_WIDTH, c.WINDOW_HEIGHT)

        # Audio instance
        self.sound_manager = SoundManager()
        self.sound_manager.start_bgm()

        # State Variables
        self.state = "MENU"  # MENU, COUNTDOWN, PLAYING, PAUSED, GAME_OVER, WIN
        self.difficulty = "MEDIUM"  # EASY, MEDIUM, HARD
        self.score = 0
        self.highscore = self.load_highscore()
        
        # Grid Coordinates
        self.snake = []
        self.direction = "Right"
        self.next_direction = "Right"
        
        self.food = None
        self.bonus_food = None
        self.bonus_food_expiry = 0
        self.last_bonus_spawn_time = 0
        
        self.powerup = None  # (col, row, type, expiry_time)
        self.active_powerup = None  # type
        self.powerup_timer = 0  # milliseconds remaining
        self.last_powerup_spawn_time = 0

        self.obstacles = set()  # set of (col, row) tuples

        # Hover states & Custom Menu Button Definitions (x1, y1, x2, y2)
        self.hovered_button = None
        self.buttons = {
            "start": (200, 270, 400, 310),
            "exit": (200, 325, 400, 365),
            "easy": (130, 205, 230, 235),
            "medium": (250, 205, 350, 235),
            "hard": (370, 205, 470, 235),
            "sound": (480, 8, 580, 32)
        }

        # Countdown tracker
        self.countdown_val = 3

        # Visual ticks for pulsing animations
        self.anim_tick = 0

        # Bind inputs
        self.root.bind("<KeyPress>", self.handle_keypress)
        self.canvas.bind("<Motion>", self.on_mouse_motion)
        self.canvas.bind("<Button-1>", self.on_mouse_click)

        # Initial Draw of Start Menu
        self.draw()
        self.root.mainloop()

    # ==========================================
    # INPUT & CONTROL METHODS
    # ==========================================
    def handle_keypress(self, event):
        """Processes keystroke inputs depending on the game state."""
        key = event.keysym

        if self.state == "PLAYING":
            if key in ["Up", "w", "W"] and self.direction != "Down":
                self.next_direction = "Up"
            elif key in ["Down", "s", "S"] and self.direction != "Up":
                self.next_direction = "Down"
            elif key in ["Left", "a", "A"] and self.direction != "Right":
                self.next_direction = "Left"
            elif key in ["Right", "d", "D"] and self.direction != "Left":
                self.next_direction = "Right"
            elif key in ["p", "P"]:
                self.toggle_pause()
            elif key in ["m", "M"]:
                self.toggle_mute()

        elif self.state == "PAUSED":
            if key in ["p", "P"]:
                self.toggle_pause()
            elif key in ["m", "M"]:
                self.toggle_mute()

        elif self.state in ["GAME_OVER", "WIN"]:
            if key in ["r", "R"]:
                self.handle_restart()

    def on_canvas_resize(self, event):
        """Redraws the logical game surface to fit the current window."""
        size = (event.width, event.height)
        if size == self._last_canvas_size or event.width < 2 or event.height < 2:
            return
        self._last_canvas_size = size
        self.draw()

    def update_view_transform(self):
        """Scales and centers the fixed-size game surface in the canvas."""
        canvas_width = max(self.canvas.winfo_width(), c.WINDOW_WIDTH)
        canvas_height = max(self.canvas.winfo_height(), c.WINDOW_HEIGHT)
        self.view_scale = min(canvas_width / c.WINDOW_WIDTH, canvas_height / c.WINDOW_HEIGHT)
        scaled_width = c.WINDOW_WIDTH * self.view_scale
        scaled_height = c.WINDOW_HEIGHT * self.view_scale
        self.view_offset_x = (canvas_width - scaled_width) / 2
        self.view_offset_y = (canvas_height - scaled_height) / 2

        self.canvas.scale("all", 0, 0, self.view_scale, self.view_scale)
        self.canvas.move("all", self.view_offset_x, self.view_offset_y)

    def to_logical_coordinates(self, x, y):
        """Converts canvas coordinates back to the original game surface."""
        return (
            (x - self.view_offset_x) / self.view_scale,
            (y - self.view_offset_y) / self.view_scale,
        )

    def on_mouse_motion(self, event):
        """Triggers button hover styling when hovering on Start Screen."""
        if self.state != "MENU":
            return
        x, y = self.to_logical_coordinates(event.x, event.y)
        old_hover = self.hovered_button
        self.hovered_button = None
        for btn_name, bbox in self.buttons.items():
            x1, y1, x2, y2 = bbox
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.hovered_button = btn_name
                break
        
        if self.hovered_button != old_hover:
            self.draw()

    def on_mouse_click(self, event):
        """Processes HUD & menu button clicks."""
        x, y = self.to_logical_coordinates(event.x, event.y)

        # Sound toggle is always clickable in HUD or Menu
        x1, y1, x2, y2 = self.buttons["sound"]
        if x1 <= x <= x2 and y1 <= y <= y2:
            self.toggle_mute()
            return

        if self.state == "MENU":
            for btn_name, bbox in self.buttons.items():
                if btn_name == "sound":
                    continue
                x1, y1, x2, y2 = bbox
                if x1 <= x <= x2 and y1 <= y <= y2:
                    self.handle_button_click(btn_name)
                    break

    def handle_button_click(self, btn_name):
        """Triggers actions corresponding to menu buttons."""
        if btn_name == "easy":
            self.difficulty = "EASY"
            self.draw()
        elif btn_name == "medium":
            self.difficulty = "MEDIUM"
            self.draw()
        elif btn_name == "hard":
            self.difficulty = "HARD"
            self.draw()
        elif btn_name == "start":
            self.start_countdown()
        elif btn_name == "exit":
            self.root.destroy()

    def toggle_pause(self):
        """Pauses/resumes the game execution loop."""
        if self.state == "PLAYING":
            self.state = "PAUSED"
            self.draw()
        elif self.state == "PAUSED":
            self.state = "PLAYING"
            self.last_bonus_spawn_time = time.time()
            self.last_powerup_spawn_time = time.time()
            self.update()

    def toggle_mute(self):
        """Toggles sound/BGM mute state."""
        muted = self.sound_manager.toggle_mute()
        self.draw()

    # ==========================================
    # GAME STATE MANAGEMENT
    # ==========================================
    def start_countdown(self):
        """Starts 3...2...1...Go! sequence before game loop begins."""
        self.state = "COUNTDOWN"
        self.countdown_val = 3
        self.countdown_step()

    def countdown_step(self):
        if self.state != "COUNTDOWN":
            return
        
        if isinstance(self.countdown_val, int) and self.countdown_val > 0:
            self.sound_manager.play_sound("countdown")
            self.draw()
            self.countdown_val -= 1
            self.root.after(1000, self.countdown_step)
        elif self.countdown_val == 0:
            self.sound_manager.play_sound("countdown_go")
            self.countdown_val = "GO!"
            self.draw()
            self.root.after(800, self.countdown_step)
        else:
            # Init game settings and play
            self.state = "PLAYING"
            self.score = 0
            self.obstacles.clear()
            self.snake = [(15, 9), (14, 9), (13, 9)]  # Mid-grid cell positions
            self.direction = "Right"
            self.next_direction = "Right"
            
            # Setup initial spawns
            self.spawn_food()
            self.bonus_food = None
            self.powerup = None
            self.active_powerup = None
            self.powerup_timer = 0
            
            self.last_bonus_spawn_time = time.time()
            self.last_powerup_spawn_time = time.time()
            self.update()

    def handle_restart(self):
        """Triggers countdown for restarting from Game Over or Win screen."""
        self.start_countdown()

    def game_over(self):
        """Ends game due to crash."""
        self.state = "GAME_OVER"
        self.sound_manager.play_sound("game_over")
        self.draw()

    def win_game(self):
        """Ends game due to winning limit reached."""
        self.state = "WIN"
        self.sound_manager.play_sound("win")
        self.draw()

    # ==========================================
    # SPEED COMPUTATION
    # ==========================================
    def get_current_delay(self):
        """Computes the frame tick delay dynamically based on difficulty and score."""
        if self.difficulty == "EASY":
            base = c.SPEED_EASY
        elif self.difficulty == "HARD":
            base = c.SPEED_HARD
        else:
            base = c.SPEED_MEDIUM

        # Decrease delay by 10ms for every 5 points scored
        reduction = (self.score // 5) * 10
        delay = max(c.MIN_DELAY, base - reduction)

        # Slow Mo powerup slows speed (increases delay)
        if self.active_powerup == "SLOW_MO":
            delay = int(delay * 1.6)

        return delay

    # ==========================================
    # PERSISTENT SCORE METHODS
    # ==========================================
    def load_highscore(self):
        """Loads score from highscore.txt safely."""
        if os.path.exists(c.HIGHSCORE_FILE):
            try:
                with open(c.HIGHSCORE_FILE, "r") as f:
                    return int(f.read().strip())
            except (ValueError, IOError):
                return 0
        return 0

    def save_highscore(self):
        """Saves score to highscore.txt safely."""
        try:
            with open(c.HIGHSCORE_FILE, "w") as f:
                f.write(str(self.highscore))
        except IOError:
            pass

    def handle_eat(self, points):
        """Increments score, updates highscore, and handles special triggers."""
        self.score += points
        self.sound_manager.play_sound("eat")

        if self.score > self.highscore:
            self.highscore = self.score
            self.save_highscore()

        if self.score >= c.WINNING_SCORE:
            self.win_game()
            return

        # Spawns obstacles immediately if we hit score 15 and they aren't generated
        if self.score >= 15 and len(self.obstacles) == 0:
            self.sound_manager.play_sound("alert")
            self.spawn_obstacles()

    # ==========================================
    # SPAWNING METHODS (SAFETY FIRST)
    # ==========================================
    def get_empty_cells(self):
        """Returns list of cells unoccupied by snake, items, or obstacles."""
        occupied = set(self.snake)
        if self.food:
            occupied.add(self.food)
        if self.bonus_food:
            occupied.add(self.bonus_food)
        if self.powerup:
            occupied.add((self.powerup[0], self.powerup[1]))
        if self.obstacles:
            occupied.update(self.obstacles)

        empty = []
        for col in range(c.GRID_WIDTH):
            for row in range(c.GRID_HEIGHT):
                if (col, row) not in occupied:
                    empty.append((col, row))
        return empty

    def spawn_food(self):
        """Spawns normal food in a safe cell."""
        empty = self.get_empty_cells()
        if empty:
            self.food = random.choice(empty)
        else:
            self.food = None

    def spawn_bonus_food(self):
        """Spawns bonus food in a safe cell."""
        empty = self.get_empty_cells()
        if empty:
            self.bonus_food = random.choice(empty)
            self.bonus_food_expiry = time.time() + 5.0
        self.last_bonus_spawn_time = time.time()

    def spawn_powerup(self):
        """Spawns a random power-up in a safe cell."""
        empty = self.get_empty_cells()
        if empty:
            p_type = random.choice(list(c.POWER_UP_DEFS.keys()))
            col, row = random.choice(empty)
            # Expires after 8 seconds if not collected
            self.powerup = (col, row, p_type, time.time() + 8.0)
        self.last_powerup_spawn_time = time.time()

    def spawn_obstacles(self):
        """Generates static layout obstacles safely (away from head)."""
        head_col, head_row = self.snake[0]
        empty = self.get_empty_cells()
        
        # Must be Manhattan distance of at least 4 cells away from snake head to avoid cheap deaths
        safe_cells = []
        for col, row in empty:
            dist = abs(col - head_col) + abs(row - head_row)
            if dist >= 4:
                safe_cells.append((col, row))

        # Spawn between 4 and 6 obstacles
        count = min(len(safe_cells), random.randint(4, 6))
        if count > 0:
            self.obstacles = set(random.sample(safe_cells, count))

    # ==========================================
    # CORE UPDATE LOOP
    # ==========================================
    def update(self):
        """Tick executor for movement, timers, and animations."""
        if self.state != "PLAYING":
            return

        # Frame delta timing
        delay = self.get_current_delay()
        
        # Decrement active powerup timer
        if self.active_powerup:
            self.powerup_timer -= delay
            if self.powerup_timer <= 0:
                self.active_powerup = None
                self.powerup_timer = 0

        # Increment animation frame tick
        self.anim_tick = (self.anim_tick + 1) % 360

        # Check bonus food expiration
        if self.bonus_food and time.time() >= self.bonus_food_expiry:
            self.bonus_food = None

        # Check floating power-up expiration
        if self.powerup and time.time() >= self.powerup[3]:
            self.powerup = None

        # Handle periodic spawning
        now = time.time()
        # Bonus food spawns every 15s if none active
        if self.bonus_food is None and now - self.last_bonus_spawn_time >= 15.0:
            self.spawn_bonus_food()
        # Power-up spawns every 20s if none active
        if self.powerup is None and now - self.last_powerup_spawn_time >= 20.0:
            self.spawn_powerup()

        # Update position
        self.move_snake()

        # Draw frame
        if self.state == "PLAYING":
            self.draw()
            self.root.after(delay, self.update)

    def move_snake(self):
        """Executes one step of movement, checks collisions and eating."""
        self.direction = self.next_direction
        head_col, head_row = self.snake[0]

        # Shift coordinate based on heading
        if self.direction == "Up":
            head_row -= 1
        elif self.direction == "Down":
            head_row += 1
        elif self.direction == "Left":
            head_col -= 1
        elif self.direction == "Right":
            head_col += 1

        new_head = (head_col, head_row)
        is_invincible = (self.active_powerup == "INVINCIBILITY")

        # Handles collision checks
        if is_invincible:
            # Invincible snakes wrap around canvas borders
            head_col = head_col % c.GRID_WIDTH
            head_row = head_row % c.GRID_HEIGHT
            new_head = (head_col, head_row)
        else:
            # Regular snake dies on border crash
            if head_col < 0 or head_col >= c.GRID_WIDTH or head_row < 0 or head_row >= c.GRID_HEIGHT:
                self.game_over()
                return

            # Body self-collision
            if new_head in self.snake:
                self.game_over()
                return

            # Obstacle collision
            if new_head in self.obstacles:
                self.game_over()
                return

        # Insert new head segment
        self.snake.insert(0, new_head)

        # Check eating items
        if self.food and new_head == self.food:
            pts = 1
            if self.active_powerup == "DOUBLE_SCORE":
                pts = 2
            self.handle_eat(pts)
            self.spawn_food()

        elif self.bonus_food and new_head == self.bonus_food:
            pts = 5
            if self.active_powerup == "DOUBLE_SCORE":
                pts = 10
            self.handle_eat(pts)
            self.bonus_food = None

        elif self.powerup and new_head == (self.powerup[0], self.powerup[1]):
            self.active_powerup = self.powerup[2]
            self.powerup_timer = 5000  # 5 seconds duration
            self.sound_manager.play_sound("powerup")
            self.powerup = None

        else:
            # Keep tail moving by popping last segment
            self.snake.pop()

    # ==========================================
    # CANVAS DRAWING CONTROLLERS
    # ==========================================
    def draw(self):
        """Redraws the entire frame based on active game state."""
        self.canvas.delete("all")

        if self.state == "MENU":
            self.draw_menu()
            self.update_view_transform()
            return

        # Core Game Scene Components
        self.draw_hud()
        self.draw_grid()
        self.draw_border()
        self.draw_game_objects()

        # Render Game State Overlays
        if self.state == "COUNTDOWN":
            self.draw_countdown()
        elif self.state == "PAUSED":
            self.draw_paused()
        elif self.state == "GAME_OVER":
            self.draw_game_over()
        elif self.state == "WIN":
            self.draw_win()

        self.update_view_transform()

    def draw_menu(self):
        """Draws the Cyberpunk-Neon start menu directly on canvas."""
        # Clean background grid
        self.draw_grid()
        self.draw_border()

        # Neon Glow Title Effect (layered shadows)
        title = "NEON SNAKE"
        self.canvas.create_text(302, 102, text=title, fill=c.COLOR_BORDER, font=("Impact", 42), tags="menu")
        self.canvas.create_text(300, 100, text=title, fill=c.COLOR_SNAKE_HEAD, font=("Impact", 42), tags="menu")

        # Instruction Subtext
        self.canvas.create_text(300, 155, text="ARROWS = MOVE | P = PAUSE | R = RESTART", 
                                fill="#8f9db5", font=("Arial", 10, "bold"), tags="menu")

        # Difficulty Selectors title
        self.canvas.create_text(300, 190, text="SELECT DIFFICULTY", 
                                fill="#ffffff", font=("Arial", 11, "bold"), tags="menu")

        # Sound Button in Top Right of Menu
        self.draw_sound_button()

        # Draw Difficulty Selectors (Easy, Medium, Hard)
        for diff in ["easy", "medium", "hard"]:
            x1, y1, x2, y2 = self.buttons[diff]
            is_active = (self.difficulty == diff.upper())
            is_hover = (self.hovered_button == diff)
            
            # Select proper borders
            if is_active:
                outline_c = c.COLOR_SNAKE_BODY
                fill_c = "#112e16"
            elif is_hover:
                outline_c = "#ffd700"
                fill_c = "#1a1f33"
            else:
                outline_c = "#2e3b5e"
                fill_c = "#0f1322"

            self.canvas.create_rectangle(x1, y1, x2, y2, outline=outline_c, fill=fill_c, width=2, tags="menu")
            self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text=diff.upper(), 
                                    fill="#ffffff" if is_active or is_hover else "#8f9db5",
                                    font=("Arial", 9, "bold"), tags="menu")

        # Start Game & Exit Action Buttons
        for action in ["start", "exit"]:
            x1, y1, x2, y2 = self.buttons[action]
            is_hover = (self.hovered_button == action)

            # Interactive outline colors
            outline_c = c.COLOR_SNAKE_INVINCIBLE if is_hover else c.COLOR_SNAKE_HEAD
            fill_c = "#1e0b25" if is_hover else "#081b26"

            self.canvas.create_rectangle(x1, y1, x2, y2, outline=outline_c, fill=fill_c, width=2, tags="menu")
            label_text = "START GAME" if action == "start" else "EXIT"
            self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text=label_text, 
                                    fill="#ffffff", font=("Impact", 13), tags="menu")

    def draw_hud(self):
        """Draws top HUD layout panel."""
        self.canvas.create_rectangle(0, 0, c.WINDOW_WIDTH, c.HUD_HEIGHT, fill=c.COLOR_HUD_BG, outline="")
        
        # Separator line
        self.canvas.create_line(0, c.HUD_HEIGHT, c.WINDOW_WIDTH, c.HUD_HEIGHT, fill=c.COLOR_BORDER, width=2)

        # Stats labels
        self.canvas.create_text(20, c.HUD_HEIGHT//2, text=f"SCORE: {self.score}", 
                                fill=c.COLOR_HUD_TEXT, font=("Impact", 12), anchor="w")
        self.canvas.create_text(130, c.HUD_HEIGHT//2, text=f"HI-SCORE: {self.highscore}", 
                                fill="#ffd700", font=("Impact", 12), anchor="w")

        # Dynamic Speed multiplier output
        current_delay = self.get_current_delay()
        base_delay = c.SPEED_MEDIUM if self.difficulty == "MEDIUM" else (c.SPEED_EASY if self.difficulty == "EASY" else c.SPEED_HARD)
        speed_percent = int((base_delay / current_delay) * 100)
        self.canvas.create_text(260, c.HUD_HEIGHT//2, text=f"SPEED: {speed_percent}%", 
                                fill=c.COLOR_SNAKE_HEAD, font=("Impact", 12), anchor="w")

        # Sound Mute button inside HUD
        self.draw_sound_button()

        # Render Active Power-up Progress Bar on HUD
        if self.active_powerup:
            p_def = c.POWER_UP_DEFS[self.active_powerup]
            label = p_def["fullname"].upper()
            color = p_def["color"]
            
            # Progress bar coordinates: (360, 12) -> (450, 28)
            bx1, by1, bx2, by2 = 360, 12, 450, 28
            pct = self.powerup_timer / 5000.0  # Power-up lasts 5s max
            
            # Draw frame
            self.canvas.create_rectangle(bx1, by1, bx2, by2, outline="#333d52", fill="#0d111a")
            # Draw inner bar fill
            self.canvas.create_rectangle(bx1+1, by1+1, bx1+1 + int((bx2-bx1-2)*pct), by2-1, fill=color, outline="")
            # Text overlay
            self.canvas.create_text((bx1+bx2)//2, (by1+by2)//2, text=f"{p_def['label']} {self.powerup_timer/1000:.1f}s",
                                    fill="#ffffff", font=("Arial", 8, "bold"))

    def draw_sound_button(self):
        """Draws the HUD sound toggle button."""
        x1, y1, x2, y2 = self.buttons["sound"]
        muted = self.sound_manager.muted
        
        # Dynamic color highlights
        border_c = c.COLOR_FOOD if muted else c.COLOR_SNAKE_BODY
        text_c = c.COLOR_FOOD if muted else c.COLOR_SNAKE_BODY
        label = "🔇 MUTED" if muted else "🔊 SOUND"

        self.canvas.create_rectangle(x1, y1, x2, y2, outline=border_c, fill="#0d111a", width=1)
        self.canvas.create_text((x1+x2)//2, (y1+y2)//2, text=label, fill=text_c, font=("Arial", 8, "bold"))

    def draw_grid(self):
        """Draws background wireframe grid lines."""
        # Vertical grid lines
        for col in range(1, c.GRID_WIDTH):
            x = col * c.CELL_SIZE
            self.canvas.create_line(x, c.HUD_HEIGHT, x, c.WINDOW_HEIGHT, fill=c.COLOR_GRID)
        # Horizontal grid lines
        for row in range(1, c.GRID_HEIGHT):
            y = c.HUD_HEIGHT + row * c.CELL_SIZE
            self.canvas.create_line(0, y, c.WINDOW_WIDTH, y, fill=c.COLOR_GRID)

    def draw_border(self):
        """Draws the double border enclosing the playable canvas."""
        # Outer boundary highlight
        self.canvas.create_rectangle(1, c.HUD_HEIGHT+1, c.WINDOW_WIDTH-1, c.WINDOW_HEIGHT-1, outline=c.COLOR_BORDER, width=2)

    def draw_game_objects(self):
        """Renders snake, food, bonuses, obstacles, power-ups in order."""
        # 1. Obstacles (Warning diagonal stripes)
        for col, row in self.obstacles:
            x = col * c.CELL_SIZE
            y = c.HUD_HEIGHT + row * c.CELL_SIZE
            # Warning orange block base
            self.canvas.create_rectangle(x+1, y+1, x+c.CELL_SIZE-1, y+c.CELL_SIZE-1, fill=c.COLOR_OBSTACLE, outline="")
            # Black hazard lines inside
            self.canvas.create_line(x+1, y+8, x+8, y+1, fill="#000000", width=2)
            self.canvas.create_line(x+1, y+18, x+18, y+1, fill="#000000", width=2)
            self.canvas.create_line(x+8, y+18, x+18, y+8, fill="#000000", width=2)

        # 2. Power-up Token (pulsing colored circle with single character label)
        if self.powerup:
            col, row, p_type, _ = self.powerup
            color = c.POWER_UP_DEFS[p_type]["color"]
            label = c.POWER_UP_DEFS[p_type]["label"]
            cx = col * c.CELL_SIZE + c.CELL_SIZE // 2
            cy = c.HUD_HEIGHT + row * c.CELL_SIZE + c.CELL_SIZE // 2
            
            # Pulse size calculation
            r = 7 + math.sin(self.anim_tick * 0.25) * 2.5
            self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill=color, outline="#ffffff", width=1)
            self.canvas.create_text(cx, cy, text=label, fill="#000000", font=("Arial", 8, "bold"))

        # 3. Regular Food (pulsing red circle)
        if self.food:
            col, row = self.food
            cx = col * c.CELL_SIZE + c.CELL_SIZE // 2
            cy = c.HUD_HEIGHT + row * c.CELL_SIZE + c.CELL_SIZE // 2
            r = 7 + math.sin(self.anim_tick * 0.18) * 2.0
            
            # Pulsing pink/red circle
            self.canvas.create_oval(cx-r, cy-r, cx+r, cy+r, fill=c.COLOR_FOOD, outline="#ffffff", width=1)
            # Glowing dot center
            self.canvas.create_oval(cx-2, cy-2, cx+2, cy+2, fill="#ffffff", outline="")

        # 4. Bonus Food (pulsing diamond shape flashing gold & orange)
        if self.bonus_food:
            col, row = self.bonus_food
            cx = col * c.CELL_SIZE + c.CELL_SIZE // 2
            cy = c.HUD_HEIGHT + row * c.CELL_SIZE + c.CELL_SIZE // 2
            r = 8 + math.sin(self.anim_tick * 0.3) * 2.0
            
            # Alternate gold and orange colors
            color = c.COLOR_BONUS_FOOD_A if (self.anim_tick // 4) % 2 == 0 else c.COLOR_BONUS_FOOD_B
            # Draw diamond shape
            coords = [cx, cy-r, cx+r, cy, cx, cy+r, cx-r, cy]
            self.canvas.create_polygon(coords, fill=color, outline="#ffffff", width=1)

        # 5. Snake (Tail to Head)
        is_invincible = (self.active_powerup == "INVINCIBILITY")
        
        for idx, segment in enumerate(self.snake):
            col, row = segment
            x1 = col * c.CELL_SIZE + 2
            y1 = c.HUD_HEIGHT + row * c.CELL_SIZE + 2
            x2 = col * c.CELL_SIZE + c.CELL_SIZE - 2
            y2 = c.HUD_HEIGHT + row * c.CELL_SIZE + c.CELL_SIZE - 2

            # Head segment
            if idx == 0:
                head_color = c.COLOR_SNAKE_INVINCIBLE if is_invincible else c.COLOR_SNAKE_HEAD
                # Draw head circle
                self.canvas.create_oval(x1-1, y1-1, x2+1, y2+1, fill=head_color, outline="#ffffff", width=1)
                
                # Directional Eyes
                # Eye positioning variables
                ex_l, ey_l = 0, 0
                ex_r, ey_r = 0, 0
                cx, cy = (x1+x2)/2, (y1+y2)/2
                
                if self.direction == "Up":
                    ex_l, ey_l = cx - 5, cy - 4
                    ex_r, ey_r = cx + 5, cy - 4
                elif self.direction == "Down":
                    ex_l, ey_l = cx - 5, cy + 4
                    ex_r, ey_r = cx + 5, cy + 4
                elif self.direction == "Left":
                    ex_l, ey_l = cx - 4, cy - 5
                    ex_r, ey_r = cx - 4, cy + 5
                elif self.direction == "Right":
                    ex_l, ey_l = cx + 4, cy - 5
                    ex_r, ey_r = cx + 4, cy + 5

                # Draw outer eyes (white)
                self.canvas.create_oval(ex_l-3, ey_l-3, ex_l+3, ey_l+3, fill="#ffffff", outline="")
                self.canvas.create_oval(ex_r-3, ey_r-3, ex_r+3, ey_r+3, fill="#ffffff", outline="")
                # Draw pupils (black)
                self.canvas.create_oval(ex_l-1, ey_l-1, ex_l+1, ey_l+1, fill="#000000", outline="")
                self.canvas.create_oval(ex_r-1, ey_r-1, ex_r+1, ey_r+1, fill="#000000", outline="")

            # Body segment
            else:
                # Rainbow color sequence under invincibility
                if is_invincible:
                    rainbow = ["#ff007f", "#bd00ff", "#00f0ff", "#39ff14", "#ffd700"]
                    body_color = rainbow[(self.anim_tick // 3 + idx) % len(rainbow)]
                else:
                    body_color = c.COLOR_SNAKE_BODY

                # Apply progressive tail tapering for graphical smoothness
                taper = min(6, idx * 0.4)
                self.canvas.create_oval(x1+taper, y1+taper, x2-taper, y2-taper, fill=body_color, outline="")

    # ==========================================
    # VISUAL OVERLAY DRAWERS
    # ==========================================
    def draw_countdown(self):
        """Draws the start countdown screen overlay."""
        # Semi-transparent dark overlay mesh
        self.canvas.create_rectangle(0, c.HUD_HEIGHT, c.WINDOW_WIDTH, c.WINDOW_HEIGHT, fill="#05070d", stipple="gray50")

        # Large center popup
        cx, cy = c.WINDOW_WIDTH // 2, (c.WINDOW_HEIGHT + c.HUD_HEIGHT) // 2
        self.canvas.create_rectangle(cx-120, cy-70, cx+120, cy+70, fill=c.COLOR_HUD_BG, outline=c.COLOR_BORDER, width=2)

        # Output countdown text
        disp = str(self.countdown_val)
        color = c.COLOR_SNAKE_HEAD if disp == "GO!" else c.COLOR_SNAKE_BODY
        self.canvas.create_text(cx, cy, text=disp, fill=color, font=("Impact", 46, "italic"))

    def draw_paused(self):
        """Draws the pause menu popup overlay."""
        self.canvas.create_rectangle(0, c.HUD_HEIGHT, c.WINDOW_WIDTH, c.WINDOW_HEIGHT, fill="#05070d", stipple="gray50")

        cx, cy = c.WINDOW_WIDTH // 2, (c.WINDOW_HEIGHT + c.HUD_HEIGHT) // 2
        self.canvas.create_rectangle(cx-150, cy-60, cx+150, cy+60, fill=c.COLOR_HUD_BG, outline=c.COLOR_SNAKE_HEAD, width=2)
        
        self.canvas.create_text(cx, cy-15, text="PAUSED", fill=c.COLOR_SNAKE_HEAD, font=("Impact", 28))
        self.canvas.create_text(cx, cy+22, text="Press P to Resume Game", fill="#8f9db5", font=("Arial", 10, "bold"))

    def draw_game_over(self):
        """Draws the game over overlay with stats."""
        self.canvas.create_rectangle(0, c.HUD_HEIGHT, c.WINDOW_WIDTH, c.WINDOW_HEIGHT, fill="#090101", stipple="gray50")

        cx, cy = c.WINDOW_WIDTH // 2, (c.WINDOW_HEIGHT + c.HUD_HEIGHT) // 2
        self.canvas.create_rectangle(cx-170, cy-95, cx+170, cy+95, fill=c.COLOR_HUD_BG, outline=c.COLOR_FOOD, width=2)

        self.canvas.create_text(cx, cy-45, text="GAME OVER", fill=c.COLOR_FOOD, font=("Impact", 30))
        self.canvas.create_text(cx, cy-5, text=f"Final Score: {self.score}", fill="#ffffff", font=("Arial", 12, "bold"))

        # Highscore flash
        if self.score == self.highscore and self.score > 0:
            self.canvas.create_text(cx, cy+25, text="🔥 NEW HIGH SCORE! 🔥", fill="#ffd700", font=("Arial", 11, "bold"))
        
        self.canvas.create_text(cx, cy+60, text="Press R to Restart", fill="#8f9db5", font=("Arial", 10, "bold"))

    def draw_win(self):
        """Draws the win screen overlay."""
        self.canvas.create_rectangle(0, c.HUD_HEIGHT, c.WINDOW_WIDTH, c.WINDOW_HEIGHT, fill="#010902", stipple="gray50")

        cx, cy = c.WINDOW_WIDTH // 2, (c.WINDOW_HEIGHT + c.HUD_HEIGHT) // 2
        self.canvas.create_rectangle(cx-170, cy-95, cx+170, cy+95, fill=c.COLOR_HUD_BG, outline=c.COLOR_BONUS_FOOD_A, width=2)

        self.canvas.create_text(cx, cy-45, text="YOU WIN!", fill=c.COLOR_BONUS_FOOD_A, font=("Impact", 32))
        self.canvas.create_text(cx, cy-5, text=f"Final Score: {self.score}", fill="#ffffff", font=("Arial", 12, "bold"))
        self.canvas.create_text(cx, cy+25, text="🏆 EXCELLENT PLAY! 🏆", fill=c.COLOR_SNAKE_BODY, font=("Arial", 11, "bold"))
        self.canvas.create_text(cx, cy+60, text="Press R to Restart", fill="#8f9db5", font=("Arial", 10, "bold"))
