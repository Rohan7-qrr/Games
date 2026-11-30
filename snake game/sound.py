import threading
import time

# Try importing winsound for retro audio effects on Windows
try:
    import winsound
    HAS_WINSOUND = True
except ImportError:
    HAS_WINSOUND = False


class SoundManager:
    """Manages audio effects and background music loop on Windows."""
    def __init__(self):
        self.muted = False
        self.bgm_running = False
        self.bgm_thread = None

    def play_sound(self, sound_type):
        """Plays standard retro beeps on a background thread so GUI doesn't stutter."""
        if not HAS_WINSOUND or self.muted:
            return
        threading.Thread(target=self._play_sound_thread, args=(sound_type,), daemon=True).start()

    def _play_sound_thread(self, sound_type):
        try:
            if sound_type == "eat":
                winsound.Beep(600, 50)
                winsound.Beep(850, 70)
            elif sound_type == "game_over":
                winsound.Beep(450, 150)
                winsound.Beep(300, 200)
                winsound.Beep(200, 300)
            elif sound_type == "powerup":
                winsound.Beep(600, 50)
                winsound.Beep(800, 50)
                winsound.Beep(1000, 100)
            elif sound_type == "win":
                # Upbeat fanfare
                winsound.Beep(523, 100)  # C5
                winsound.Beep(659, 100)  # E5
                winsound.Beep(784, 100)  # G5
                winsound.Beep(1046, 250) # C6
            elif sound_type == "countdown":
                winsound.Beep(480, 100)
            elif sound_type == "countdown_go":
                winsound.Beep(960, 250)
            elif sound_type == "alert":
                winsound.Beep(500, 150)
        except Exception:
            pass  # Absorb failures if hardware doesn't support beeping

    def start_bgm(self):
        """Starts background music loop."""
        if not HAS_WINSOUND or self.bgm_running:
            return
        self.bgm_running = True
        self.bgm_thread = threading.Thread(target=self._bgm_loop, daemon=True)
        self.bgm_thread.start()

    def stop_bgm(self):
        self.bgm_running = False

    def toggle_mute(self):
        self.muted = not self.muted
        return self.muted

    def _bgm_loop(self):
        # Very low retro synth base melody (frequencies under 200Hz are non-obtrusive)
        melody = [
            (110, 400), (110, 400), (131, 400), (147, 400),
            (110, 400), (110, 400), (165, 400), (147, 400),
            (110, 400), (110, 400), (131, 400), (147, 400),
            (196, 400), (165, 400), (147, 400), (131, 400)
        ]
        idx = 0
        while self.bgm_running:
            if self.muted:
                time.sleep(0.5)
                continue
            freq, duration = melody[idx]
            try:
                # Beep slightly shorter than note sleep to separate sounds
                winsound.Beep(freq, duration - 60)
                time.sleep(0.06)
            except Exception:
                time.sleep(duration / 1000.0)
            idx = (idx + 1) % len(melody)
