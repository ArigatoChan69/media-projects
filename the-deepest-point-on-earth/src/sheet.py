from PIL import Image, ImageDraw
import sys, glob

files = sorted(glob.glob("work/p[0-9]*.png"), key=lambda p: int(p[6:-4]))
o = Image.new("RGB", (1600, 225 * ((len(files) + 3) // 4)))
for i, p in enumerate(files):
    a = Image.open(p)
    a.thumbnail((400, 225))
    ImageDraw.Draw(a).text((4, 6), str(int(p[6:-4]) // 60), fill="yellow")
    o.paste(a, (i % 4 * 400, i // 4 * 225))
o.save("work/all.jpg", quality=91)
