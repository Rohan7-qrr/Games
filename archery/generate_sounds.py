import math
import struct
import wave
import random

# Use a fixed random seed for reproducibility
random.seed(42)

def write_wav(filename, data, sample_rate=22050):
    with wave.open(filename, 'wb') as wav_file:
        nchannels = 1
        sampwidth = 2  # 16-bit
        nframes = len(data)
        wav_file.setparams((nchannels, sampwidth, sample_rate, nframes, 'NONE', 'not compressed'))
        for val in data:
            val = max(-1.0, min(1.0, val))
            int_val = int(val * 32767)
            wav_file.writeframes(struct.pack('<h', int_val))
    print(f"Generated {filename}")

def generate_click():
    sr = 22050
    dur = 0.05
    data = []
    for i in range(int(sr * dur)):
        t = i / sr
        freq = 800 - 400 * (t / dur)
        phase = 2 * math.pi * freq * t
        val = math.sin(phase)
        env = 1.0 - (t / dur)
        data.append(val * env * 0.3)
    return data

def generate_shoot():
    sr = 22050
    dur = 0.15
    data = []
    for i in range(int(sr * dur)):
        t = i / sr
        freq = 600 - 450 * (t / dur)
        phase = 2 * math.pi * freq * t
        # Triangle wave
        val = 2.0 * abs(2.0 * (phase / (2 * math.pi) - math.floor(phase / (2 * math.pi) + 0.5))) - 1.0
        # Add a tiny bit of white noise for string texture
        noise = random.uniform(-0.15, 0.15)
        env = math.exp(-6 * (t / dur))
        data.append((val + noise) * env * 0.4)
    return data

def generate_hit():
    sr = 22050
    dur = 0.25
    data = []
    for i in range(int(sr * dur)):
        t = i / sr
        if t < 0.07:
            freq = 400
            phase = 2 * math.pi * freq * t
            val = 1.0 if math.sin(phase) > 0 else -1.0
            env = 1.0 - (t / 0.07) * 0.3
        else:
            freq = 800
            phase = 2 * math.pi * freq * (t - 0.07)
            val = 1.0 if math.sin(phase) > 0 else -1.0
            env = 1.0 - ((t - 0.07) / 0.18)
        data.append(val * env * 0.25)
    return data

def generate_miss():
    sr = 22050
    dur = 0.3
    data = []
    for i in range(int(sr * dur)):
        t = i / sr
        freq = 180 - 100 * (t / dur)
        phase = 2 * math.pi * freq * t
        # Sawtooth wave
        val = (phase % (2 * math.pi)) / math.pi - 1.0
        env = 1.0 - (t / dur)
        data.append(val * env * 0.2)
    return data

def generate_game_over():
    sr = 22050
    notes = [440, 392, 349, 293]
    durations = [0.25, 0.25, 0.25, 0.5]
    data = []
    for note_freq, note_dur in zip(notes, durations):
        num_samples = int(sr * note_dur)
        for i in range(num_samples):
            t_note = i / sr
            phase = 2 * math.pi * note_freq * t_note
            # Triangle wave
            val = 2.0 * abs(2.0 * (phase / (2 * math.pi) - math.floor(phase / (2 * math.pi) + 0.5))) - 1.0
            env = 1.0 - (t_note / note_dur)
            data.append(val * env * 0.3)
    return data

def generate_music():
    sr = 22050
    bpm = 120
    beat_dur = 60.0 / bpm  # 0.5 seconds
    total_beats = 16
    total_duration = beat_dur * total_beats  # 8.0 seconds
    num_samples = int(sr * total_duration)
    
    bass_progression = [110.0, 87.3, 130.8, 98.0]
    
    melody_prog = [
        659.3, 784.0, 880.0, 784.0, 
        659.3, 587.3, 523.3, 587.3, 
        659.3, 659.3, 659.3, 0.0, 
        587.3, 587.3, 659.3, 784.0
    ]
    
    data = [0.0] * num_samples
    
    for i in range(num_samples):
        t = i / sr
        current_beat = int(t / beat_dur) % total_beats
        
        bass_freq = bass_progression[current_beat // 4]
        melody_freq = melody_prog[current_beat]
        
        # Bass: triangle wave
        bass_phase = 2 * math.pi * bass_freq * t
        bass_val = 2.0 * abs(2.0 * (bass_phase / (2 * math.pi) - math.floor(bass_phase / (2 * math.pi) + 0.5))) - 1.0
        
        # Melody: sine wave
        melody_val = 0.0
        if melody_freq > 0.0:
            t_within_beat = t % beat_dur
            env = math.exp(-3 * (t_within_beat / beat_dur))
            melody_phase = 2 * math.pi * melody_freq * t
            melody_val = math.sin(melody_phase) * env
            
        sample = bass_val * 0.12 + melody_val * 0.1
        data[i] = sample
        
    return data

if __name__ == "__main__":
    write_wav("click.wav", generate_click())
    write_wav("shoot.wav", generate_shoot())
    write_wav("hit.wav", generate_hit())
    write_wav("miss.wav", generate_miss())
    write_wav("game_over.wav", generate_game_over())
    write_wav("music.wav", generate_music())
