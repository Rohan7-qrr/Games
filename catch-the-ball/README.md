# 🎮 Catch The Ball – Realistic Physics Edition

A high-performance, visual-heavy **Catch The Ball** game built with **Python** and **Pygame**. The game features a custom 2D rigid-body physics simulator, realistic ball deformations (squash & stretch), procedural audio synthesis, dynamic wind patterns, and a custom particle engine.

---

## ✨ Features

- **Realistic 2D Physics Simulator**: Full rigid-body circle-to-segment collision solver handling bounds, ceiling bouncing, and slanted catcher paddle contacts.
- **Dynamic Wind Simulation**: A shifting global wind vector that applies continuous drag-based forces to falling balls, affecting lighter objects dramatically.
- **Procedural Sound Synthesis**: Real-time wave generation (sine, triangle, sawtooth, square waves) utilizing `pygame.mixer` to sound-synthesize bounce, catch, damage, and game over sounds dynamically. A soft ambient chord plays on the main menu and fades out when a game starts. No external audio files are needed!
- **Squash & Stretch (Deformations)**: Balls dynamically warp and stretch along their velocity vectors, with elastic squash deformations matching kinetic impact forces on hit.
- **Inertial Catcher Paddle**: The player's paddle reacts with physical momentum and visually tilts as a response to sudden changes in velocity.
- **Advanced Particle Engine**: Integrates five unique particle types:
  - 🎉 *Catch Confetti*: Explodes outwards upon successfully catching scoring balls.
  - 💥 *Impact Sparks*: Radiates outward from wall, ceiling, or paddle contact points.
  - 💨 *Wind Trails*: Horizontal lines flowing across the background to indicate wind direction/speed.
  - 🌫️ *Smoke Trails*: Emitted continuously behind the heavy Bowling Ball.
  - 🫧 *Bubble Streams*: Drifts upward behind the floating Beach Ball.
- **Tactile Screen Shake**: Scales in intensity and duration according to collision forces or penalty hits.
- **Persistent High Scores**: Local saving and loading of high scores using JSON.
- **Upcoming Ball Indicator**: View the queued ball type and its physical scale ahead of time.

---

## 🏀 Ball Physics Profiles

Each ball is characterized by unique weight, bounciness, and aerodynamic properties:

| Ball Type | Visual Representation | Radius | Mass | Elasticity (Bounciness) | Friction | Wind Sensitivity | Special Properties |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Rubber** | 🔴 Red | `17` | `1.0` | `0.76` | `0.45` | `0.42` | Standard balanced material profiles. |
| **Tennis** | 🟡 Yellow | `16` | `0.65` | `0.86` | `0.35` | `0.95` | Lightweight and very bouncy. |
| **Beach** | 🔵 Cyan | `31` | `0.18` | `0.62` | `0.25` | `2.30` | High surface area, drifts heavily with wind; emits bubble trails. |
| **Bowling** | ⚪ Grey | `23` | `5.2` | `0.12` | `0.80` | `0.06` | **Optional to catch!** Heavy, falls quickly, low bounce; safe to let fall. Emits smoke and triggers strong screen shake. |
| **Danger** | ⚫ Black | `17` | `1.0` | `0.76` | `0.45` | `0.42` | **Avoid catching!** Reduces life if caught; safe to let fall. |

---

## 🕹️ Controls

- **`Left Arrow` / `Right Arrow`**: Move and tilt the catcher paddle.
- **`Spacebar`**:
  - Starts the game from the main menu.
  - Returns to the main menu from the Game Over screen.
- **`Escape (ESC)`**: Pauses and resumes the game.

---

## 📂 Project Structure

- [main.py](file:///c:/Users/user/Documents/catch-the-ball/main.py): Coordinates the game loop, states (`MENU`, `PLAYING`, `PAUSED`, `GAME_OVER`), UI/HUD render pipelines, and camera screen shakes.
- [physics.py](file:///c:/Users/user/Documents/catch-the-ball/physics.py): Implements line-circle collision solvers, vector reflection math, ball movement/spinning logic, and catcher paddle inertia.
- [particles.py](file:///c:/Users/user/Documents/catch-the-ball/particles.py): Manages particles (sparks, smoke, bubbles, confetti, wind lines) and alpha blending calculations against the dark background.
- [audio.py](file:///c:/Users/user/Documents/catch-the-ball/audio.py): Custom real-time audio synthesizer compiling byte arrays from mathematical equations (decay envelopes, sine, sawtooth, and noise waveforms).
- [settings.py](file:///c:/Users/user/Documents/catch-the-ball/settings.py): Contains global constants including dimensions, colors, and directory configurations.
- [utils.py](file:///c:/Users/user/Documents/catch-the-ball/utils.py): Provides high score operations and auxiliary drawing functions (gradient background rendering and volumetric heart shapes).

---

## 🚀 Installation & Running

### Prerequisites
Make sure you have **Python 3.10+** installed on your system.

### Install Dependencies
Run the following command to install Pygame:
```bash
pip install pygame
```

### Run the Game
Execute the entry script to start the game:
```bash
python main.py
```
