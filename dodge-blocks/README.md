# Dodge the Blocks

A simple arcade-style game built with Python and Pygame where the player must dodge falling blocks for as long as possible.

## Features

* Smooth player movement with keyboard controls
* Random falling obstacles with escalating difficulty over time
* Score tracking and persistent high score saving
* Game over screen with restart support
* Start screen with keyboard and mouse controls
* Settings button on the front menu with music toggle and volume control
* Soothing menu music and looping arcade music during gameplay
* Simple, polished arcade graphics

---

## Requirements

Make sure you have Python installed.

Install the project dependency using:

```bash
python -m pip install -r requirements.txt
```

---

## How to Run

1. Open a terminal in the project folder
2. Run:

```bash
python main.py
```

---

## Controls

| Key         | Action     |
| ----------- | ---------- |
| Enter / Space | Start the game or restart after a round |
| Left Arrow  | Move Left  |
| Right Arrow | Move Right |
| Window controls | Minimize, maximize, or resize the game |
| F11 | Toggle fullscreen |
| Escape | Exit fullscreen |

---

## Gameplay

* Red blocks fall from the top of the screen, with faster and varied obstacle types as your score grows.
* Move the cyan player block left and right to avoid them.
* Each block successfully avoided increases your score and raises the challenge level.
* Your best score is saved automatically between runs.
* The game ends when a falling block collides with the player, and you can restart instantly with Enter or Space.

---

## Project Structure

```text
project-folder/
│
├── main.py
├── game.py
├── music.py
├── player.py
├── falling_block.py
├── renderer.py
├── settings.py
└── README.md
```

---

## Technologies Used

* Python
* Pygame

---

## Future Improvements

Possible upgrades for the game:

* Restart button
* Increasing difficulty over time
* Sound effects
* Player animations
* High score saving system
* Different obstacle types

---

## License

This project is free to use for learning and personal projects.
