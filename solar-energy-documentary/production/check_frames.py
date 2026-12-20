from pathlib import Path
import subprocess as sp, json, sys
import itertools


def video(file):
    p = sp.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "3",
            "-i",
            str(file),
            "-map",
            "0:v",
            "-fps_mode",
            "passthrough",
            "-f",
            "framecrc",
            "-",
        ],
        stdout=sp.PIPE,
        text=True,
    )
    d = []
    last = ""
    n = 0
    for line in p.stdout:
        if line[0] == "#":
            continue
        _, pts, dts, duration, size, checksum = line.strip().split(",")[:6]
        if checksum == last:
            d += [n]
        assert int(pts) == n and int(dts) == n and int(duration) == 1, (file, n, line)
        n += 1
        last = checksum
    assert p.wait() == 0
    return dict(
        frames=n,
        consecutive_equal=len(d),
        ranges=[
            [a[0], a[-1]]
            for a in [
                [s[1] for s in v]
                for k, v in itertools.groupby(enumerate(d), lambda x: x[0] - x[1])
            ]
        ],
    )


for f in sys.argv[1:]:
    q = video(f)
    print(Path(f).name, q, flush=True)
    Path("qa/" + Path(f).stem + "-decode.json").write_text(json.dumps(q, indent=2))
