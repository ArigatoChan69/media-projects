from pathlib import Path
from collections import Counter
import subprocess as sp, json, hashlib, re

files = sorted(Path("renders").glob("*.mp4")) + list(
    Path("renders/masters").glob("*.mov")
)
summary = {}
for f in files:
    print(f, flush=True)
    q = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_chapters",
                "-show_format",
                "-of",
                "json",
                str(f),
            ]
        )
    )
    (Path("qa") / (f.stem + "-probe.json")).write_text(json.dumps(q, indent=2))
    data = q["streams"]
    v, a = data[:2]
    assert (
        v["nb_frames"] == "18000" and v["avg_frame_rate"] == v["r_frame_rate"] == "60/1"
    )
    assert v["width"] == 1920 and v["height"] == 1080 and v["codec_name"] == "h264"
    assert a["channels"] == 2 and a["sample_rate"] == "48000"
    assert (
        float(a["duration"])
        == float(v["duration"])
        == float(q["format"]["duration"])
        == 300
    )
    assert len(q["chapters"]) == 11
    assert len([x for x in data if x["codec_type"] == "subtitle"]) == (
        2 if f.suffix == ".mov" else 0
    )
    packets = sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_packets",
            "-show_entries",
            "packet=pts,duration",
            "-of",
            "csv=p=0",
            str(f),
        ],
        text=True,
    )
    rows = sorted(
        [tuple(map(int, line.split(",")[:2])) for line in packets.splitlines() if line]
    )
    assert rows == [(i * 1000, 1000) for i in range(18000)]
    loud = sp.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-xerror",
            "-i",
            str(f),
            "-map",
            "0:a",
            "-filter:a",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        stderr=sp.PIPE,
        text=True,
        check=True,
    ).stderr
    (Path("qa") / (f.stem + "-level.log")).write_text(loud)
    lu = float(re.findall(r"I:\s+(-?\d+\.\d+) LUFS", loud)[-1])
    tp = float(re.findall(r"Peak:\s+(-?\d+\.\d+) dBFS", loud)[-1])
    assert tp <= -1 and abs(lu + 14) < 0.5
    with open(f, "rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    summary[str(f)] = dict(
        bytes=f.stat().st_size,
        sha256=digest,
        video="1920x1080p60 H.264 / BT.709",
        frames=len(rows),
        duration=300,
        chapters=len(q["chapters"]),
        audio=a["codec_name"],
        rate=48000,
        channels=2,
        lufs=lu,
        true_peak_dbtp=tp,
        continuous_pts=True,
    )
    print(summary[str(f)], flush=True)
assert len(summary) == 3
vhash = []
for f in files[1:]:
    r = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(f),
            "-map",
            "0:v",
            "-c",
            "copy",
            "-f",
            "hash",
            "-",
        ],
        text=True,
    ).strip()
    vhash.append(r)
assert vhash[0] == vhash[1], vhash
Path("qa/media.json").write_text(json.dumps(summary, indent=2))
Path("qa/sha256.txt").write_text(
    "".join(e["sha256"] + "  " + f + "\n" for f, e in summary.items())
)
