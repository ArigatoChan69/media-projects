import numpy as np
from scipy import signal
import wave, subprocess, json

sr = 48000
N = 300 * sr
rng = np.random.default_rng(689)


def load(p):
    w = wave.open(p, "rb")
    assert w.getframerate() == sr
    return (
        np.frombuffer(w.readframes(w.getnframes()), "<i2")
        .astype("f")
        .reshape(-1, w.getnchannels())
        / 32768
    )


voice = load("output/Narration.wav")
mix = np.zeros((N, 2), "f")


def place(a, y, level, pan=0, fade=0.1, tail=0.32):
    i = round(a * sr)
    n = min(N - i, len(y))
    y = y[:n].copy()
    if y.ndim == 1:
        y = y[:, None]
    y *= level / max(0.000001, np.sqrt(np.mean(y * y)))
    f = min(n, int(fade * sr))
    b = min(n, int(tail * sr))
    y[:f] *= np.linspace(0, 1, f)[:, None]
    y[-b:] *= np.linspace(1, 0, b)[:, None]
    mix[i : i + n] += y * [1 - pan, 1 + pan]


for k, a, level in [(1, 0, 0.065), (2, 98, 0.052), (3, 174, 0.062), (4, 267, 0.066)]:
    y = load("assets/score%d.wav" % k)
    print(k, len(y) / sr, np.max(abs(y)), np.std(y), flush=True)
    place(a, y, level, 0, 1.9, 2.65)
env = np.interp(
    np.arange(30000) * 0.01,
    [0, 1, 92, 95, 98, 101, 256, 260, 266, 268, 296, 299],
    [0, 1, 1, 0.03, 0.03, 1, 1, 0.05, 0.02, 1, 1, 0],
)
detection = np.sqrt((voice.reshape(-1, 480) ** 2).mean(1))
duck = np.convolve(np.minimum(1, detection * 35), np.hanning(82) / 40.5, "same")
mix *= np.repeat(env * (1 - 0.55 * duck), 480)[:, None]


def time(d):
    return np.arange(round(sr * d), dtype="f") / sr


def noise(d, hz, lo=25):
    t = time(d)
    return signal.sosfilt(
        signal.butter(2, [lo, hz], fs=sr, btype="bandpass", output="sos"),
        rng.standard_normal(len(t)),
    ).astype("f")


def ping(a, f=880, vol=0.018, d=1.8):
    t = time(d)
    place(
        a,
        (np.sin(6.283 * f * t) + 0.17 * np.sin(6.283 * (f * 2 + 0.7) * t))
        * np.exp(-4 * t / d),
        vol,
        0,
        0.022,
        0.45,
    )


for k in [-1, 1]:
    t = time(23)
    place(
        0,
        noise(23, 2550, 170)
        * (0.54 + 0.29 * np.sin(1.7 * t + k) + 0.16 * np.sin(2.48 * t)),
        0.009,
        k * 0.68,
        0.85,
        2.45,
    )
    place(0, noise(23, 440), 0.012, k * 0.65, 1, 1.4)
    for a in range(20, 290, 10):
        t = time(12)
        place(
            a,
            noise(12, 225) * (0.72 + 0.19 * np.sin(t * 1.3 + k)),
            0.006 if a not in [90, 260] else 0.002,
            k * 0.65,
            2,
            2,
        )
for a in range(20, 282, 12):
    t = time(14)
    place(
        a,
        np.sin(6.283 * (46 * t + 0.14 * np.sin(t * 2)))
        + 0.24 * np.sin(6.283 * 92.3 * t),
        0.0036,
        0,
        2,
        2,
    )
for a in [
    20.8,
    34.85,
    45.64,
    54.65,
    84.5,
    103,
    124.68,
    144.86,
    166.55,
    174.57,
    204.74,
    214.61,
    234.55,
    243.57,
    252.6,
    259.37,
    284.6,
    290.52,
]:
    d = 2.8 if a in [20.8, 124.68, 204.74, 259.37] else 1.24
    t = time(d)
    place(
        a,
        noise(d, 355) * np.exp(-t * 2.9)
        + 0.024 * np.sin(6.28 * (39 * t - 11 * np.exp(-5 * t))) * np.exp(-3 * t),
        0.03,
        0,
        0.135,
        0.55,
    )
for a in [21.5, 24.4, 34.97, 45, 78, 124, 142, 252.3, 266.7, 276.8, 286]:
    for j in range(179 if a == 21.5 else 42):
        f = rng.uniform(280, 2400)
        t = time(0.14)
        place(
            a + rng.uniform(0, 2.7),
            np.sin(6.283 * f * (t + t * t * 0.82)) * np.exp(-38 * t),
            rng.uniform(0.00045, 0.003) * (3 if a == 21.5 else 1),
            rng.uniform(-0.8, 0.8),
            0.003,
            0.026,
        )
for a in [
    77.8,
    79.34,
    94.55,
    119.2,
    122.17,
    154,
    156.25,
    159.5,
    164.5,
    217,
    247,
    253,
    255.5,
    271,
]:
    ping(a, 680 if 115 < a < 125 else 1260, 0.0075, 0.86)
for a in [57, 90.5, 121.5, 151, 169.4, 190, 208.4, 253.8]:
    t = time(2.1)
    place(
        a,
        np.sin(6.28 * (124 * t - 14 * t * t + np.sin(23 * t) * 0.14)) * noise(2.1, 77),
        0.014,
        0.32,
        0.39,
        0.88,
    )
place(169.87, noise(0.87, 4600), 0.025, 0, 0.013, 0.65)
ping(298.8, 731, 0.021, 1.19)
mix += voice
raw = np.tanh(mix * 1.42).astype("f")
cmd = "ffmpeg -v error -y -f f32le -ar 48000 -ac 2 -i - -af".split()
subprocess.run(
    cmd
    + [
        "loudnorm=I=-14:TP=-1.6:LRA=10,aresample=48000,apad=whole_dur=300,atrim=duration=300",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "work/mix.m4a",
    ],
    input=raw.tobytes(),
    check=True,
)
