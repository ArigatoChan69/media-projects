import numpy as np, subprocess, wave, json, re

R = 24000
dialog = np.zeros(R * 300)
groups = [
    (0, 1.3),
    (1, 4.2),
    (2, 9.1),
    (3, 15),
    (4, 20.1),
    (5, 21.8),
    (6, 25.6),
    (8, 30.45),
    (10, 40.9),
    (12, 48.4),
    (14, 55.6),
    (18, 64.1),
    (20, 71.3),
    (21, 77),
    (24, 85.05),
    (25, 88),
    (29, 94),
    (30, 99.1),
    (33, 104.25),
    (35, 110.1),
    (37, 115.4),
    (39, 120),
    (41, 125.45),
    (42, 127.35),
    (43, 134.1),
    (44, 139.1),
    (46, 143.26),
    (47, 145.4),
    (50, 153.7),
    (51, 158.76),
    (52, 163.07),
    (54, 168.96),
    (55, 175.3),
    (58, 184.45),
    (60, 189.8),
    (61, 193.1),
    (62, 196.85),
    (64, 200.6),
    (65, 205.45),
    (67, 209.9),
    (68, 215.2),
    (69, 220.4),
    (70, 226.64),
    (74, 235.23),
    (75, 237.55),
    (76, 245.24),
    (77, 250.84),
    (78, 253.38),
    (79, 259.14),
    (80, 260.38),
    (81, 261.72),
    (82, 264.56),
    (83, 266.64),
    (84, 268.63),
    (85, 273.6),
    (86, 276.26),
    (88, 278.56),
    (89, 280.74),
    (90, 284.04),
    (91, 285.34),
    (93, 291.16),
    (95, 297.06),
]


def read(i):
    f = np.load("work/tts/%d.npz" % i)
    y = f["y"]
    e = f["e"] / R
    active = np.where(abs(y) > 0.005)[0]
    a = max(0, active[0] - 1700)
    b = min(len(y), active[-1] + 2400)
    y = y[a:b].copy()
    e -= a / R
    e[-1] = len(y) / R - 0.06
    return y, e, str(f["line"])


def fmt(s):
    t = int(round(1000 * s))
    return "00:%02d:%02d,%03d" % (t // 60000, t // 1000 % 60, t % 1000)


captions = []
srt = ""
tsv = ""
for (i, start), (j, end) in zip(groups, groups[1:]):
    takes = list(map(read, range(i, j)))
    tot = sum(len(y) / R for y, e, l in takes)
    gap = min(0.72, max(0.145, (end - start - tot * 1.04) / (j - i)))
    tempo = np.clip(tot / (end - start - gap * (j - i)), 0.855, 1.7)
    print(i, round(tempo, 2), round(gap, 2))
    t = start
    for y, e, l in takes:
        if abs(tempo - 1) > 0.02:
            old = len(y)
            y = np.frombuffer(
                subprocess.check_output(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-f",
                        "f32le",
                        "-ar",
                        "24000",
                        "-i",
                        "-",
                        "-af",
                        "atempo=%f" % tempo,
                        "-f",
                        "f32le",
                        "-",
                    ],
                    input=y.astype("f").tobytes(),
                ),
                "f",
            ).copy()
            e *= len(y) / old
        y *= min(0.099 / (np.mean(y * y) ** 0.5), 0.97 / max(abs(y)))
        y[:250] *= np.linspace(0, 1, 250)
        y[-380:] *= np.linspace(1, 0, 380)
        a = round(t * R)
        dialog[a : a + len(y)] += y
        e += t
        t += len(y) / R + gap
        words = l.split()
        k = 0
        while k < len(words):
            n = len(words) - k
            h = min(n, 6 if n > 7 else 7)
            if n - h in [1, 2]:
                h = (n + 1) // 2
            for b in range(3, h + 1):
                if words[k + b - 1].endswith((",", "...", ".", "?")) and n - b >= 3:
                    h = b
                    break
            w = words[k : k + h]
            st = e[k] - 0.065
            en = min(
                e[k + h] - 0.066
                if k + h < len(words)
                else min(t - 0.018, e[-1] + 0.16),
                end - 0.01,
            )
            captions.append([float(st), float(en), w, e[k : k + h].tolist()])
            srt += f"{len(captions)}\n{fmt(st)} --> {fmt(en)}\n{' '.join(w)}\n\n"
            tsv += (
                f"{st} {en} {h} "
                + " ".join(f"{z} {s}" for s, z in zip(w, e[k : k + h]))
                + "\n"
            )
            k += h
open("output/English.srt", "w").write(srt)
open("assets/words.txt", "w").write(tsv)
json.dump(captions, open("assets/words.json", "w"))
subprocess.run(
    "ffmpeg -v error -y -f f32le -ar 24000 -i - -af highpass=f=72,acompressor=threshold=0.11:ratio=2.5:attack=8:release=140:makeup=1.65,aresample=48000 output/Narration.wav".split(),
    input=dialog.astype("f").tobytes(),
    check=True,
)
