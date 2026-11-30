# ==========================================
# CONSTANTS & CONFIGURATION
# ==========================================
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 400
HUD_HEIGHT = 40
CELL_SIZE = 20

# Playable grid dimensions
GRID_WIDTH = WINDOW_WIDTH // CELL_SIZE     # 30 cells
GRID_HEIGHT = (WINDOW_HEIGHT - HUD_HEIGHT) // CELL_SIZE  # 18 cells

# Colors (Cyberpunk / Retro-Neon Theme)
COLOR_BG = "#0b0f19"              # Dark tech navy/black
COLOR_GRID = "#151b2d"            # Thin grid lines
COLOR_BORDER = "#bd00ff"          # Neon purple border
COLOR_HUD_BG = "#070a10"          # Dark HUD bar
COLOR_SNAKE_HEAD = "#ffb703"      # Bright amber head
COLOR_SNAKE_BODY = "#ff8c42"      # Sunset orange body
COLOR_SNAKE_INVINCIBLE = "#ff3d81" # Neon pink highlight during invincibility
COLOR_FOOD = "#ff2a5f"            # Neon red pulsing regular food
COLOR_BONUS_FOOD_A = "#ffd700"    # Pulsing Gold (Bonus food)
COLOR_BONUS_FOOD_B = "#ff8c00"    # Pulsing Dark Orange (Bonus food alternate)
COLOR_OBSTACLE = "#ff6600"        # Warning orange for obstacles
COLOR_HUD_TEXT = "#ffffff"

# Power-up Definitions
POWER_UP_DEFS = {
    "SLOW_MO": {"color": "#00bfff", "label": "S", "fullname": "Slow Motion"},
    "DOUBLE_SCORE": {"color": "#ffd700", "label": "D", "fullname": "Double Score"},
    "INVINCIBILITY": {"color": "#ff00aa", "label": "I", "fullname": "Invincibility"}
}

HIGHSCORE_FILE = "highscore.txt"
WINNING_SCORE = 50

# Speeds (milliseconds per frame tick)
SPEED_EASY = 150
SPEED_MEDIUM = 100
SPEED_HARD = 65
MIN_DELAY = 40  # Minimum frame delay to keep game playable
