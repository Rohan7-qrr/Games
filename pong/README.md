# Pong Game using Pygame

A simple and fun **Pong game** built with Python and Pygame.
This project recreates the classic arcade Pong experience with two-player controls, score tracking, smooth ball movement, and clean visuals.

---

## Features

* Computer or two-player gameplay
* Smooth paddle movement
* Ball collision physics
* Real-time score tracking
* Clean UI with center divider
* Lightweight and beginner-friendly code

---

## Technologies Used

* Python 3
* Pygame

## Project Structure

* `main.py` initializes Pygame and runs the main loop.
* `config.py` contains shared game dimensions and settings.
* `game.py` manages game state, paddle movement, collisions, and scoring.
* `audio.py` creates and plays the game's sounds and title music.
* `ui.py` draws the menus, game field, scores, and winner screen.

---

## Installation

### 1. Clone the repository

```bash id="v2e4ls"
git clone https://github.com/Rohan7-qrr/pong.git
cd pong
```

### 2. Install Pygame

```bash id="c7f9aa"
pip install pygame
```

### 3. Run the game

```bash id="t9k1pm"
python main.py
```

---

## Controls

Choose a mode from the start screen, or use `1` for computer mode and `2` for multiplayer.

| Player       | Keys             |
| ------------ | ---------------- |
| Mode         | Controls                         |
| ------------ | -------------------------------- |
| Computer     | Right player: ↑ / ↓ arrows       |
| Multiplayer  | Left: W / S, Right: ↑ / ↓ arrows |

---

## Game Rules

* The ball bounces off paddles and screen edges.
* If the ball passes a paddle, the opposing player scores a point.
* The ball resets to the center after each score.

---

## Future Improvements

* Add sound effects
* Add difficulty levels
* Add pause feature

---

## License

This project is open-source and available under the MIT License.

---

## Author

Created by **Rohan**

GitHub: https://github.com/Rohan7-qrr
