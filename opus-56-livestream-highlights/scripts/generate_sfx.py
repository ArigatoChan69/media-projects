#!/usr/bin/env python3
"""Synthesize clean, subtle, studio-grade UI sound effects (48kHz stereo WAV) for motion sync."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

SR = 48000
OUT = Path("livestream-highlights/assets/audio")
OUT.mkdir(parents=True, exist_ok=True)

def save_wav(name: str, signal: np.ndarray, gain_db: float = -18.0):
    peak = np.max(np.abs(signal)) + 1e-9
    norm = signal / peak * (10 ** (gain_db / 20.0))
    stereo = np.stack([norm, norm], axis=-1)
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    wavfile.write(str(OUT / name), SR, pcm)

def main():
    # 1. Soft typography tick (65ms)
    t = np.linspace(0, 0.065, int(SR * 0.065), endpoint=False)
    env = np.exp(-t * 85.0) * (1 - np.exp(-t * 800.0))
    tick = (np.sin(2 * np.pi * 1680 * t) * 0.6 + np.sin(2 * np.pi * 3360 * t) * 0.25) * env
    save_wav("sfx_tick.wav", tick, gain_db=-20.0)

    # 2. Gentle transition whoosh (380ms)
    t = np.linspace(0, 0.38, int(SR * 0.38), endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(len(t))
    b, a = butter(3, [220 / (SR / 2), 1800 / (SR / 2)], btype="band")
    filtered = filtfilt(b, a, noise)
    env = np.sin(np.pi * (t / 0.38)) ** 1.8
    whoosh = filtered * env
    save_wav("sfx_whoosh.wav", whoosh, gain_db=-19.0)

    # 3. Minimal keynote harmonic chime (420ms)
    t = np.linspace(0, 0.42, int(SR * 0.42), endpoint=False)
    env = np.exp(-t * 9.5) * (1 - np.exp(-t * 180.0))
    chime = (
        np.sin(2 * np.pi * 587.33 * t) * 0.55
        + np.sin(2 * np.pi * 880.0 * t) * 0.30
        + np.sin(2 * np.pi * 1174.66 * t) * 0.15
    ) * env
    save_wav("sfx_chime.wav", chime, gain_db=-20.0)

    # 4. Soft sub impact (260ms)
    t = np.linspace(0, 0.26, int(SR * 0.26), endpoint=False)
    freq = 115.0 * np.exp(-t * 6.0) + 48.0
    phase = 2 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 14.0) * (1 - np.exp(-t * 240.0))
    impact = np.sin(phase) * env
    save_wav("sfx_impact.wav", impact, gain_db=-16.0)

    print("Generated 4 studio SFX files in", OUT)

if __name__ == "__main__":
    main()
