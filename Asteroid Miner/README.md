# Asteroid Miner 🚀

A simple arcade-style space game built with Python and Pygame.

The player controls a spaceship and must collect gold asteroids while avoiding dangerous red asteroids. Survive as long as possible and achieve the highest score.

---

## Features

* Smooth spaceship movement
* Randomly spawning asteroids
* Asteroids spawn more frequently as you level up
* Score tracking
* Lives system
* Game over screen
* Simple retro arcade gameplay
* Adjustable background music volume in the settings menu

---

## Gameplay

### Controls

| Key             | Action     |
| --------------- | ---------- |
| Left Arrow / A  | Move Left  |
| Right Arrow / D | Move Right |
| Space           | Shoot      |
| Enter           | Start the game |
| Mouse           | Open settings, adjust music volume, and open Help |
| Escape          | Return from Help or Settings |

### Rules

* 🟡 Shooting a gold asteroid gives **20 points**; collecting one gives **15 points**
* 🔴 Shooting a red asteroid gives **10 points**; colliding with one costs a life
* ❤️ You start with **3 lives**
* 💀 The game ends when all lives are lost
* 🚀 Every **120 points** advances you to the next level, where asteroids get faster

Open **Settings → Help** from the main menu to see the controls and rules in-game.

---

## Installation

### 1. Install Python

Download Python from:

https://www.python.org/downloads/

---

### 2. Install the dependencies

From the project folder, run:

```bash
python -m pip install -r requirements.txt
```

---

## Running the Game

Run the game from the project folder:

```bash
python main.py
```

---

## Project Structure

```text
Asteroid-Miner/
│
├── main.py          # Game entry point
├── game.py          # Game loop, events, and gameplay updates
├── state.py         # Player, asteroid, star, and game state
├── renderer.py      # Drawing and on-screen text
├── config.py        # Screen dimensions and colors
├── high_score.py    # High-score persistence
└── README.md
```

---

## Requirements

* Python 3.x
* Pygame

---

## Future Improvements

Possible upgrades for the game:

* Sound effects and music
* Explosion animations
* Increasing difficulty
* Power-ups
* High score saving
* Start menu and restart button
* Different spaceship designs

---

## License

This project is free to use for learning and personal projects.

---

## Author

Created with Python and Pygame.
