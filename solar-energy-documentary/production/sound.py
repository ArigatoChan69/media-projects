import json, math, numpy as np, soundfile as sf, scipy.signal as sig, textwrap
from pathlib import Path

D = json.loads(Path("data/timeline.json").read_text())
R = 48000
N = R * 300
rng = np.random.default_rng(814)
voice = np.zeros(N, np.float32)


def tc(f):
    m = round(f * 1000 / 60)
    return f"{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}"


cues = {"ms": [], "en": []}
for c in D["scenes"]:
    for l in c["lines"]:
        a, s = sf.read("audio/narration/" + l["id"] + ".mp3")
        a = sig.resample_poly(a[l["trim"] : l["end"]], 2, 1)
        a = sig.sosfilt(sig.butter(2, 75, "highpass", fs=R, output="sos"), a)
        a *= 0.104 / np.sqrt((a * a).mean())
        a = 0.80 * np.tanh(a / 0.80)
        a[:300] *= np.linspace(0, 1, 300)
        a[-500:] *= np.linspace(1, 0, 500)
        st = l["frame"] * 800
        voice[st : st + len(a)] = a
        for k in cues:
            words = l[k].split()
            parts = [l[k]]
            if len(l[k]) > 83:
                split = min(
                    range(2, len(words) - 1),
                    key=lambda i: abs(len(" ".join(words[:i])) - len(l[k]) / 2)
                    - (10 if words[i - 1].endswith(",") else 0),
                )
                parts = [" ".join(words[:split]), " ".join(words[split:])]
            f = l["frame"]
            used = 0
            for p in parts:
                used += len(p.split())
                end = l["frame"] + round(l["length"] * used / len(words))
                cues[k].append(
                    f"{len(cues[k])+1}\n{tc(f)} --> {tc(end)}\n"
                    + textwrap.fill(p, width=43, break_on_hyphens=False)
                    + "\n\n"
                )
                f = end
for k, n in [("ms", "malay"), ("en", "english")]:
    Path("subtitles/" + n + ".srt").write_text("".join(cues[k]))
sf.write("audio/narration/voice.flac", voice, R, subtype="PCM_24")


def grid(d):
    return np.arange(int(R * d)) / R


def put(at, x, g, pan=0):
    i = round(R * at)
    n = min(len(x), N - i)
    if n <= 0:
        return
    for j in [0, 1]:
        track[i : i + n, j] += x[:n] * g * math.sqrt(1 + (j * 2 - 1) * pan)


def note(at, m, d, g, pan, soft=False):
    f = 440 * 2 ** ((m - 69) / 12)
    t = grid(d)
    ang = 2 * np.pi * f * t
    if soft:
        x = (
            0.55 * np.sin(ang)
            + 0.25 * np.sin(ang * 1.003 + 0.4)
            + 0.26 * np.sin(ang * 0.998)
            + 0.12 * np.sin(ang * 2.001)
        )
        x *= np.sin(np.pi * t / d) ** 1.45
    else:
        x = (
            np.sin(ang)
            + 0.44 * np.sin(ang * 2.0009 + 0.4) * np.exp(-1.5 * t)
            + 0.21 * np.sin(ang * 3.003) * np.exp(-2 * t)
            + 0.095 * np.sin(ang * 4.02) * np.exp(-4 * t)
        )
        x *= np.exp(-t * 5 / d) * (1 - np.exp(-t * 240)) * np.clip((d - t) / 0.16, 0, 1)
    put(at, x, g, pan)


def noise(at, d, lo, hi, g, pan=0, sharp=0):
    x = sig.sosfilt(
        sig.butter(2, [lo, hi], "bandpass", fs=R, output="sos"),
        rng.normal(size=int(d * R)),
    )
    t = grid(d)
    x /= max(0.0001, x.std())
    x *= (
        np.sin(np.pi * t / d) ** 0.72
        if not sharp
        else np.exp(-t * sharp / d) * np.minimum(t * 2000, 1)
    )
    put(at, x, g, pan)


track = np.zeros((N, 2), np.float32)
# Original score. Six-second bars, open fifths, added ninths and suspended cadences.
chords = [
    [38, 45, 52, 53, 57, 64],
    [34, 41, 48, 50, 53, 60],
    [41, 48, 55, 57, 60, 65],
    [36, 43, 50, 52, 55, 62],
    [31, 38, 45, 46, 50, 57],
    [33, 40, 47, 48, 52, 60],
    [38, 45, 50, 57, 62, 66],
]
for i in range(50):
    start = i * 6
    ch = chords[
        ([0, 1, 2, 3, 0, 4, 1, 3, 2, 5, 1, 3][i % 12] if i < 47 else (1, 3, 6)[i - 47])
    ]
    for j, m in enumerate(ch[:5]):
        note(
            start + j * 0.12,
            m,
            8.3,
            (0.023 if j < 2 else 0.012)
            * (1.19 if 15 <= start < 40 or 140 < start < 210 else 0.83),
            (-1) ** j * 0.5,
            True,
        )
    pattern = [3, 5, 4, 2, 3, 4, 5, 4] if i % 3 else [4, 3, 5, 2, 4, 3, 2, 4]
    for j, k in enumerate(pattern):
        if (start < 40 or 130 <= start < 165 or start > 282) and j not in [0, 3, 6]:
            continue
        if j % 2 and 70 <= start < 135:
            continue
        if start > 290 and j > 3:
            continue
        note(
            start + 0.75 * j,
            ch[k] + (12 if i % 4 == 1 and j in (3, 6) else 0),
            3.75,
            0.023 * (0.7 if j else 1.1),
            0.35 * (-1) ** j,
        )
    if 40 <= start < 75 or 165 <= start < 210:
        for j in range(8):
            p = start + 0.75 * j
            if j % 2 == 0:
                t = grid(0.47)
                put(
                    p,
                    np.sin(2 * np.pi * (48 * t - 13 * np.exp(-20 * t)))
                    * np.exp(-10 * t)
                    * np.minimum(200 * t, 1),
                    0.052,
                )
            noise(p + 0.37, 0.115, 3100, 8400, 0.011, 0.5 * (-1) ** j, 8)
for j in [0, 1]:
    for tm, g in [(0.23, 0.13), (0.41, 0.08), (0.85, 0.05)]:
        a = int(tm * R)
        track[a:, j] += track[:-a, 1 - j] * g
track[-R * 4 :] *= np.linspace(1, 0, R * 4)[:, None] ** 1.5
sf.write("audio/music/meridian.flac", track, R)
track.fill(0)
for a, d in [(0, 10), (38, 38), (163, 38), (197, 58), (285, 14)]:
    for j in [-1, 1]:
        noise(a, d, 115, 860, 0.006, j * 0.82)
    for i in range(0, d - 2, 6):
        t = grid(0.29)
        put(
            a + i + 1.2,
            np.sin(2 * np.pi * (2350 * t - 129 * t * t + 27 * np.sin(12 * t)))
            * np.sin(t / 0.29 * np.pi) ** 3,
            0.004,
            j * 0.62,
        )
for a in [
    4.6,
    6.2,
    9.3,
    14.6,
    24,
    30,
    39.7,
    47.9,
    54.9,
    62.8,
    74.8,
    81,
    86,
    97,
    105,
    114,
    123,
    135,
    141,
    152,
    164.8,
    174,
    181,
    195,
    211,
    225,
    236,
    251,
    255,
    265,
    276,
    285,
    292,
    296,
]:
    noise(a - 0.56, 1.04, 95, 1450, 0.011, -0.32)
    noise(a - 0.35, 0.68, 380, 1850, 0.006, 0.54)
    note(a, 35, 1.6, 0.027, 0)
for j in range(12):
    a = 48.4 + j * 0.98
    noise(a, 0.28, 390, 5300, 0.029, 0.24, 7)
    note(a, 45 + j % 3 * 7, 0.48, 0.035, -0.37)
    note(a + 0.02, 88, 0.31, 0.012, 0.44)
noise(45, 17, 47, 143, 0.024)
noise(114, 20, 110, 1611, 0.008)
for a, d in [(135, 16), (165, 10), (200, 11), (236, 8)]:
    t = grid(d)
    put(
        a,
        (np.sin(t * 2 * np.pi * 100) + 0.38 * np.sin(t * 2 * np.pi * 200))
        * np.sin(t / d * np.pi),
        0.011,
    )
for a in [4.75, 7, 285.45]:
    noise(a, 1.25, 460, 4100, 0.009)
for a in [250.2, 286.79, 286.84]:
    noise(a, 0.095, 1500, 9500, 0.109, 0.06, 8)
    note(a, 64, 0.108, 0.105, 0.12)
for a, m in [(287.01, 76), (287.18, 81), (287.38, 85)]:
    note(a, m, 2.2, 0.054, 0.1)
sf.write("audio/sfx/foley.flac", track, R)
