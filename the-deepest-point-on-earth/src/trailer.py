"""25 second cutdown. Match the opening voice track to later expedition images."""

import subprocess as sp

ranges = [
    (0, 3.55),
    (12.6, 3.8),
    (37.7, 2.35),
    (109, 2.35),
    (239.4, 2.4),
    (130.3, 2.8),
    (270.5, 2.9),
    (255.9, 2.55),
    (22.7, 2.3),
]
import os

assert round(sum(d for _, d in ranges) * 60) == 1500
enc = sp.Popen(
    "ffmpeg -v error -y -f rawvideo -framerate 60 -s 1920x1080 -pixel_format yuv420p -i - -i work/mix.m4a -vf fade=t=out:st=24.5:d=0.5 -af atrim=duration=25,afade=t=out:st=23.6:d=1.4 -t 25 -c:v libx264 -preset superfast -threads 2 -b:v 8600k -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart output/Trailer.mp4".split(),
    stdin=sp.PIPE,
)
cursor = 0
for start, d in ranges:
    sp.run(
        ["work/teaser", str(round(start * 60)), str(round(d * 60))],
        stdout=enc.stdin,
        env={**os.environ, "TEASER": str(cursor - start)},
        check=True,
    )
    cursor += d
enc.stdin.close()
assert enc.wait() == 0
sp.run(["bash", "src/tag-trailer.sh"], check=True)
