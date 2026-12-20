from pathlib import Path
import math, json, re
import numpy as np

doc = json.load(open("data/timeline.json"))
site = json.load(open("data/site.json"))
el = json.load(open("data/electrical_data.json"))
assert len(set(map(tuple, site["positions"]))) == 80000
assert site["rating"] * len(site["positions"]) == 49600000
phases = np.array(el["ac"])
assert phases.shape == (600, 3) and np.max(abs(phases.sum(axis=1))) < 1e-12
assert np.allclose(np.roll(phases[:, 0], 200), phases[:, 1])
assert abs(el["amps"][0] / el["amps"][1] - 12) < 1e-12
u = np.linspace(0, 1, 100001)
mwh = 7 * np.trapezoid(
    32.6 * (np.sin(0.6 * math.pi * u) / math.sin(0.6 * math.pi)) ** 1.65, u
)
assert round(mwh, 1) == 151.3
print(
    "Calculated curve",
    round(mwh, 4),
    "MWh. Total three-phase losses in W",
    [3 * a * a for a in el["amps"]],
)
assert len(list(open("data/motion.tsv"))) == doc["frames"] == 18000
for lang in ["malay", "english"]:
    cues = Path("subtitles/" + lang + ".srt").read_text().strip().split("\n\n")

    def ms(s):
        a, b, c, d = map(int, re.split("[:,]", s))
        return (a * 3600 + b * 60 + c) * 1000 + d

    last = 0
    for j, block in enumerate(cues):
        n, tm, *lines = block.splitlines()
        start, end = map(ms, tm.split(" --> "))
        assert (
            last <= start < end <= 300000 and int(n) == j + 1 and 1 <= len(lines) <= 2
        )
        last = end
    script = " ".join(
        l[{"malay": "ms", "english": "en"}[lang]]
        for c in doc["scenes"]
        for l in c["lines"]
    )
    assert script == " ".join(" ".join(c.splitlines()[2:]) for c in cues)
    print(lang, len(cues), "ordered cues, script matches")
