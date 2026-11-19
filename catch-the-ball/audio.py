import pygame
import math
import array
import random

def init_audio():
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=1)
        return True
    except Exception as e:
        print(f"Warning: Audio mixer failed to initialize: {e}")
        return False

def make_menu_ambience():
    mixer_settings = pygame.mixer.get_init()
    if not mixer_settings:
        return None
    try:
        sample_rate, _, channels = mixer_settings
        duration = 8.0
        num_samples = int(sample_rate * duration)
        buf = array.array('h')

        for i in range(num_samples):
            t = i / sample_rate
            breath = 0.85 + 0.15 * math.sin(2 * math.pi * 0.125 * t)
            tone = (
                0.48 * math.sin(2 * math.pi * 174 * t)
                + 0.32 * math.sin(2 * math.pi * 220 * t)
                + 0.22 * math.sin(2 * math.pi * 261 * t)
                + 0.08 * math.sin(2 * math.pi * 348 * t)
            )
            sample = int(tone * breath * 10000)
            for _ in range(channels):
                buf.append(sample)

        sound = pygame.mixer.Sound(buffer=buf)
        sound.set_volume(0.16)
        return sound
    except Exception as e:
        print(f"Warning: Menu ambience could not be created: {e}")
        return None

def make_bounce_sound(frequency, duration, btype="rubber"):
    if not pygame.mixer.get_init():
        return None
    try:
        sample_rate = 22050
        num_samples = int(sample_rate * duration)
        buf = array.array('h')
        
        # Select wave type based on ball characteristics
        if btype == "tennis":
            wav_type = "sine"
        elif btype == "bowling":
            wav_type = "sawtooth"
        elif btype == "beach":
            wav_type = "triangle"
        else:
            wav_type = "triangle"
            
        slide_to = frequency * 0.55
        
        for i in range(num_samples):
            t = i / sample_rate
            # Frequency slide downwards on hit
            freq = frequency + (slide_to - frequency) * (i / num_samples)
            
            if wav_type == "sine":
                val = math.sin(2 * math.pi * freq * t)
            elif wav_type == "sawtooth":
                val = 2.0 * (t * freq - math.floor(t * freq + 0.5))
            else: # triangle
                val = 2.0 * abs(2.0 * (t * freq - math.floor(t * freq + 0.5))) - 1.0
                
            # Linear decay envelope
            envelope = (num_samples - i) / num_samples
            val *= envelope
            
            if btype == "bowling":
                val *= 0.55 # bowling thud is quieter/lower frequency
                
            sample = int(val * 16384)
            buf.append(sample)
            
        return pygame.mixer.Sound(buffer=buf)
    except Exception:
        return None

def make_catch_sound():
    if not pygame.mixer.get_init():
        return None
    try:
        sample_rate = 22050
        dur1 = 0.07
        dur2 = 0.15
        num_samples = int(sample_rate * (dur1 + dur2))
        buf = array.array('h')
        
        for i in range(num_samples):
            t = i / sample_rate
            if i < sample_rate * dur1:
                # Note 1: C5 (523.25 Hz)
                freq = 523.25
                val = math.sin(2 * math.pi * freq * t)
                envelope = 1.0
            else:
                # Note 2: E5 (659.25 Hz)
                freq = 659.25
                val = math.sin(2 * math.pi * freq * (t - dur1))
                envelope = (num_samples - i) / (num_samples - sample_rate * dur1)
                
            sample = int(val * envelope * 14000)
            buf.append(sample)
            
        return pygame.mixer.Sound(buffer=buf)
    except Exception:
        return None

def make_damage_sound():
    if not pygame.mixer.get_init():
        return None
    try:
        sample_rate = 22050
        duration = 0.22
        num_samples = int(sample_rate * duration)
        buf = array.array('h')
        
        for i in range(num_samples):
            t = i / sample_rate
            freq = 160 - 100 * (i / num_samples)
            # Square wave + noise crunch
            val = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
            val = 0.6 * val + 0.4 * random.uniform(-1.0, 1.0)
            
            envelope = (num_samples - i) / num_samples
            sample = int(val * envelope * 10000)
            buf.append(sample)
            
        return pygame.mixer.Sound(buffer=buf)
    except Exception:
        return None

def make_game_over_sound():
    if not pygame.mixer.get_init():
        return None
    try:
        sample_rate = 22050
        duration = 0.75
        num_samples = int(sample_rate * duration)
        buf = array.array('h')
        
        for i in range(num_samples):
            t = i / sample_rate
            # Descending retro chord step
            if t < 0.22:
                freq = 196.00 # G3
            elif t < 0.44:
                freq = 164.81 # E3
            else:
                freq = 130.81 # C3
                
            val = math.sin(2 * math.pi * freq * t)
            # Add square buzz
            val = 0.75 * val + 0.25 * (1.0 if math.sin(2 * math.pi * freq * 2 * t) >= 0 else -1.0)
            
            envelope = (num_samples - i) / num_samples
            sample = int(val * envelope * 12000)
            buf.append(sample)
            
        return pygame.mixer.Sound(buffer=buf)
    except Exception:
        return None
