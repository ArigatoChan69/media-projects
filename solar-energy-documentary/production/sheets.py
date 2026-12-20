from pathlib import Path
import subprocess as sp, json, sys

doc = json.load(open("data/timeline.json"))
film = sys.argv[1]
tag = sys.argv[2]


def sheet(times, name, cols, width):
    filt = "+".join("eq(n\\," + str(round(i * 60)) + ")" for i in times)
    vf = f"select={filt},scale={width}:-2,tile={cols}x{(len(times)+cols-1)//cols}:padding=2:color=0x4a505a"
    sp.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-threads",
            "3",
            "-i",
            film,
            "-vf",
            vf,
            "-frames:v",
            "1",
            "-q:v",
            "2",
            "qa/" + tag + "-" + name + ".jpg",
        ],
        check=True,
    )


cuts = [s[0] for s in doc["shots"]] + [300]
scenes = [c["start"] for c in doc["scenes"]]
sheet(
    [s + d for s in scenes[1:] for d in [-0.68, -0.083, 0.083, 0.68]],
    "transitions",
    4,
    364,
)
sheet([(a + b) / 2 for a, b in zip(cuts, cuts[1:])], "shots", 6, 330)
