import os


SAVE_PATH = os.path.join(os.path.dirname(__file__), "high_score.txt")


def load_high_score() -> int:
    try:
        with open(SAVE_PATH, "r", encoding="utf-8") as file:
            return max(0, int(file.read().strip() or 0))
    except (FileNotFoundError, ValueError):
        return 0


def save_high_score(score: int) -> None:
    try:
        with open(SAVE_PATH, "w", encoding="utf-8") as file:
            file.write(str(score))
    except OSError:
        pass
