from PIL import Image
import sys

ts = list(map(float, sys.argv[1:])) or [
    10,
    22,
    40,
    70,
    110,
    132,
    160,
    190,
    220,
    248,
    273,
    294,
]
o = Image.new("RGB", (1500, 282 * ((len(ts) + 2) // 3)))
for i, t in enumerate(ts):
    a = Image.open("work/p%d.png" % round(t * 60))
    a.thumbnail((500, 282))
    o.paste(a, (500 * (i % 3), 282 * (i // 3)))
o.save("work/review.jpg", quality=94)
