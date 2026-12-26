"""Composites the 1920x1080 cinematic thumbnail using FFmpeg drawtext & Inter Display typography."""
import argparse
import os
import subprocess


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    args = p.parse_args()
    root = args.root

    bg_img = os.path.join(root, "renders", "previews", "scene_08_08_transmission.png")
    inset_img = os.path.join(root, "renders", "previews", "scene_06_06_generator.png")
    out_png = os.path.join(root, "output", "thumbnails", "Nuclear_Electricity_Thumbnail.png")
    os.makedirs(os.path.dirname(out_png), exist_ok=True)

    font_bold = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
    font_med = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
    if not os.path.exists(font_bold):
        font_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        font_med = font_bold

    # Dramatic left-to-right split/inset with dark midnight navy scrim + bold editorial typography
    fc = (
        "[0:v]scale=1920:1080,eq=contrast=1.08:saturation=1.12[base];"
        "[1:v]scale=640:360,drawbox=x=0:y=0:w=640:h=360:color=0x00D9FF@0.7:t=4[inset];"
        "[base]drawbox=x=0:y=0:w=1120:h=1080:color=0x07111F@0.72:t=fill[scrim];"
        "[scrim][inset]overlay=1200:640[comp];"
        f"[comp]drawtext=fontfile='{font_med}':text='THE JOURNEY OF ELECTRICITY':fontcolor=0x00D9FF:fontsize=34:x=96:y=220,"
        f"drawtext=fontfile='{font_bold}':text='DARI SEKECIL ATOM':fontcolor=0xF5F5F2:fontsize=96:x=92:y=290,"
        f"drawtext=fontfile='{font_bold}':text='HINGGA MENERANGI':fontcolor=0xFF941F:fontsize=96:x=92:y=400,"
        f"drawtext=fontfile='{font_bold}':text='DUNIA.':fontcolor=0x00D9FF:fontsize=116:x=92:y=510,"
        f"drawtext=fontfile='{font_med}':text='NUKLEAR  →  TURBIN  →  PENJANA  →  GRID 275 kV  →  RUMAH':fontcolor=0xE6EDF4:fontsize=28:x=96:y=690,"
        f"drawtext=fontfile='{font_med}':text='A FILM BY MARZUKI  •  1080p60 EDUCATIONAL DOCUMENTARY':fontcolor=0xE8BC65:fontsize=26:x=96:y=960[out]"
    )

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            bg_img,
            "-i",
            inset_img,
            "-filter_complex",
            fc,
            "-map",
            "[out]",
            "-frames:v",
            "1",
            "-update",
            "1",
            out_png,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"[thumbnail] Generated {out_png}", flush=True)


if __name__ == "__main__":
    main()
