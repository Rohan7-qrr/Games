# 🎯 Archery Game

A beautiful, feature-rich 2D arcade-style Archery Game built using **Python** and **Pygame**. Take control of the archer, aim precisely at the moving target, release your arrows, adjust your settings, and try to score as high as possible while managing lives and escalating difficulty!

---

## 🎮 Game Preview & Flow

The game starts with an interactive **Main Menu** panel where players can configure settings, read instructions, or jump straight into action.

1. **State Management:** Seamless transitions between the Menu, How to Play guide, Settings panel, and active Gameplay.
2. **Resolution Scaling:** Renders onto a virtual high-definition screen (`800x600`) and scales dynamically to any resized window or fullscreen display without losing pixel ratio or layout integrity.
3. **Glassmorphic UI:** A custom semi-transparent GUI styling framework with animated buttons, hover/click feedback, and drop shadows.

---

## ✨ Features

- **Dynamic State System:** Includes states for `Menu`, `How to Play`, `Settings`, and `Playing`.
- **Advanced Screen Scaling:** Aspect-ratio locked letterbox rendering supporting resizable window and true fullscreen mode.
- **Difficulty Configuration:**
  - **Easy:** Base target speed of 2, speed increases slowly (every 30 points).
  - **Normal:** Base target speed of 3, speed increases moderately (every 20 points).
  - **Hard:** Base target speed of 5, speed increases rapidly (every 10 points).
- **Interactive Custom GUI Buttons:** Feature hover highlights, 3D click offset feedback, shadow backings, and mouse navigation.
- **Real-Time HUD:** Displaying current score, lives remaining, and active difficulty during gameplay.
- **Display and Audio Customization:** Toggle sound effects and window/fullscreen mode from the settings menu.

---

## 📂 Project Structure

Here are the key files comprising the project:

- 🐍 [main.py](file:///c:/Users/user/Documents/archery/main.py) — The main game executable script containing state machines, rendering loop, scaling math, and collision logic.
- 🖼️ [menu_background.png](file:///c:/Users/user/Documents/archery/menu_background.png) — Rich background image for the main menu screen.
- 🌌 [background_night.png](file:///c:/Users/user/Documents/archery/background_night.png) — Night themed background for active gameplay.
- 🖼️ [background.png](file:///c:/Users/user/Documents/archery/background.png) — Standard background image (used as a menu fallback).
- 🏹 [player.png](file:///c:/Users/user/Documents/archery/player.png) — Archer sprite image.
- 📍 [arrow.png](file:///c:/Users/user/Documents/archery/arrow.png) — Arrow sprite image.
- 🎯 [target.png](file:///c:/Users/user/Documents/archery/target.png) — Target board sprite image.
- 📝 [README.md](file:///c:/Users/user/Documents/archery/README.md) — Documentation.

### Alternative / Unused Assets
- [player_sky_blue_global.png](file:///c:/Users/user/Documents/archery/player_sky_blue_global.png) — Sky blue variant sprite.
- [player_transparent_global.png](file:///c:/Users/user/Documents/archery/player_transparent_global.png) — Transparent variant sprite.

---

## 🚀 Getting Started

Follow these steps to run the game locally on your machine.

### 📋 Prerequisites

Ensure you have **Python 3.x** installed. You will also need **Pygame**.

### 🛠️ Installation & Execution

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Rohan7-qrr/archery.git
   cd archery
   ```

2. **Install the required packages:**
   ```bash
   pip install pygame
   ```

3. **Run the game:**
   ```bash
   python main.py
   ```

---

## 🎮 Game Controls

| Key / Control | Action | Scope / Context | Description |
| :--- | :--- | :--- | :--- |
| **`↑` (Up Arrow)** | Move Up | Gameplay | Moves the archer sprite upwards |
| **`↓` (Down Arrow)** | Move Down | Gameplay | Moves the archer sprite downwards |
| **`Spacebar`** | Shoot Arrow | Gameplay | Launches an arrow towards the target |
| **`F11` or `F`** | Fullscreen | Any Screen | Toggles fullscreen mode |
| **`Left Mouse Click`**| Click Button | Menus & Panels | Interacts with UI buttons |
| **`Enter / Return`** | Restart | Game Over Screen | Instantly restarts a new game |
| **`Escape`** | Exit to Menu | Game Over Screen | Returns back to the Main Menu |

---

## 📊 Gameplay Rules & Difficulty Levels

- **Arrow Shot:** Spawns a projectile traversing left-to-right at a speed of 10.
- **Direct Hit:** Colliding with the target adds **+5 points** to the score and resets the target to a random height.
- **Missed Shot:** Letting an arrow leave the right edge of the screen costs **1 life** (start with 5).
- **Game Over:** Happens when lives hit 0. Can restart immediately with mouse click or keys.

### Difficulty Settings Detail

The difficulty selection alters both the **initial speed** and the **escalating speed formula** for the target:

| Difficulty | Initial Target Speed | Target Speed Scaling Formula |
| :--- | :---: | :--- |
| **Easy** | `2` | `2 + (score // 30)` |
| **Normal**| `3` | `3 + (score // 20)` |
| **Hard**  | `5` | `5 + (score // 10)` |

---

## 🔍 Code Architecture Overview

The game logic is fully encapsulated within [main.py](file:///c:/Users/user/Documents/archery/main.py). Here is a guide to its primary structures:

### Core Global State Variables

- **[`current_state`](file:///c:/Users/user/Documents/archery/main.py#L105):** Manages the game flow state (`STATE_MENU`, `STATE_PLAYING`, `STATE_HOW_TO_PLAY`, `STATE_SETTINGS`).
- **[`difficulty`](file:///c:/Users/user/Documents/archery/main.py#L108):** Stores current difficulty mode string.
- **[`sound_enabled`](file:///c:/Users/user/Documents/archery/main.py#L109):** Sound FX activation state.
- **[`score`](file:///c:/Users/user/Documents/archery/main.py#L124):** Tracks current active score.
- **[`lives`](file:///c:/Users/user/Documents/archery/main.py#L125):** Tracks remaining lives (starts at 5).
- **[`target_speed`](file:///c:/Users/user/Documents/archery/main.py#L121):** Controls target velocity (pixels per frame).
- **[`arrows`](file:///c:/Users/user/Documents/archery/main.py#L116):** Stores coordinates of active arrows.
- **[`fullscreen`](file:///c:/Users/user/Documents/archery/main.py#L14):** Status of fullscreen toggle.

### UI & Class Definitions

- **[`Button`](file:///c:/Users/user/Documents/archery/main.py#L129):** Interactive GUI button element which updates hovering, mouse presses, draws shadow/borders/highlight, and handles clicks.

### Core Helper Functions

- **[`get_virtual_mouse_pos()`](file:///c:/Users/user/Documents/archery/main.py#L18):** Translates physical screen coordinate clicks to match the virtual `800x600` target area under letterboxing.
- **[`toggle_fullscreen()`](file:///c:/Users/user/Documents/archery/main.py#L37):** Configures display mode (resizable or fullscreen).
- **[`draw_transparent_panel()`](file:///c:/Users/user/Documents/archery/main.py#L188):** Utility function drawing alpha-blended glassy HUD boxes.
- **[`draw_text_with_shadow()`](file:///c:/Users/user/Documents/archery/main.py#L193):** Renders high contrast menu texts with shadow offset.
- **[`shoot_arrow()`](file:///c:/Users/user/Documents/archery/main.py#L204):** Appends a new projectile at player coordinates.
- **[`move_target()`](file:///c:/Users/user/Documents/archery/main.py#L207):** Bounces the target back and forth vertically.
- **[`reset_game()`](file:///c:/Users/user/Documents/archery/main.py#L213):** Resets variables based on selected difficulty settings.

---

## 💡 Future Roadmap

- 🎵 Add background music and sound effects (hit, miss, release).
- 🏆 Persistent local or online high-score leaderboard.
- 🌀 Power-ups (multi-shot, slowdown time, extra lives).
- 🎨 Improved sprite animations for the archer.

---

## 👨‍💻 Author

**Rohan Dhakal**

- GitHub: [@Rohan7-qrr](https://github.com/Rohan7-qrr)

---

## 📄 License

This project is open-source and intended for learning and educational purposes. Feel free to fork and customize it to learn game programming basics!
