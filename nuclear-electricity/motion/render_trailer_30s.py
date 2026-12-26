"""Renders the genuine 30-second (1,800 native 60 FPS frames, 1920x1080) cinematic trailer
for THE JOURNEY OF ELECTRICITY with native Malaysian Malay narration, original soundscape,
kinetic ASS subtitles, web preview MP4, animated preview.webp, and offline Player.html."""
import argparse
import os
import shutil
import subprocess
import time

# 10 iconic 3-second shots (180 native 60fps frames each = 1,800 frames = 30.00s)
TRAILER_SHOTS = [
    (1, "01_hook", 120, 299, "PERNAH TERFIKIR?", "DARI MANA DATANGNYA ELEKTRIK?"),
    (2, "02_power_station", 1300, 1479, "LOJI KUASA NUKLEAR", "Simulasi pendidikan • Loji rekaan"),
    (3, "03_nuclear_fission", 2560, 2739, "PEMBELAHAN NUKLEUS", "URANIUM-235  →  TENAGA HABA"),
    (4, "04_steam_generation", 4200, 4379, "PENJANA STIM", "Litar primer & sekunder berasingan"),
    (5, "05_turbine", 5560, 5739, "STEAM TURBINE", "TENAGA HABA  →  TENAGA MEKANIKAL"),
    (6, "06_generator", 7150, 7329, "PENJANA SINKRON", "ARUHAN ELEKTROMAGNET • 3 FASA • 50 Hz"),
    (7, "07_transformer", 8650, 8829, "STEP-UP TRANSFORMER", "20 kV  →  275 kV  •  P_loss = I²R"),
    (8, "08_transmission", 10150, 10329, "GRID PENGHANTARAN", "132 kV  •  275 kV  •  500 kV"),
    (13, "13_residential", 16650, 16829, "BEKALAN RUMAH", "230 V AC  →  5 V DC • Contoh"),
    (14, "14_finale", 17620, 17799, "DARI SEKECIL ATOM", "HINGGA MENERANGI DUNIA."),
]

TRAILER_NARRATION_MS = (
    "Pernah tak korang terfikir... dari mana sebenarnya datangnya elektrik setiap kali kita cas telefon? "
    "Semuanya bermula di dalam reaktor nuklear, apabila nukleus uranium terbelah untuk menghasilkan haba. "
    "Haba itu menghasilkan stim bertekanan tinggi, memutarkan turbin dan penjana elektrik tiga fasa lima puluh hertz. "
    "Voltan dinaikkan ke dua ratus tujuh puluh lima kilovolt merentasi rangkaian grid, "
    "sebelum diturunkan terus ke rumah kita. "
    "Dari sekecil atom... hinggalah menerangi dunia."
)

BLENDER_FAST_HELPER = r"""
import os, sys, time, bpy
argv = sys.argv[sys.argv.index("--") + 1:]
start_f, end_f, out_dir = int(argv[0]), int(argv[1]), argv[2]
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.fps = 60
scene.render.fps_base = 1.0
scene.eevee.taa_render_samples = 1
scene.eevee.use_raytracing = False
scene.eevee.use_shadows = False
scene.eevee.use_volumetric_shadows = False
scene.render.use_motion_blur = False
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 92
os.makedirs(out_dir, exist_ok=True)
t0 = time.time()
total = end_f - start_f + 1
for idx, f in enumerate(range(start_f, end_f + 1), start=1):
    scene.frame_set(f)
    scene.render.filepath = os.path.join(out_dir, f"frame_{f:06d}.jpg")
    bpy.ops.render.render(write_still=True)
    if idx % 45 == 0 or idx == total:
        dt = time.time() - t0
        print(f"[trailer_fast] {idx}/{total} ({idx/max(dt,0.001):.2f} f/s, {dt:.1f}s)", flush=True)
"""


def build_trailer_audio(root: str) -> str:
    vo_mp3 = os.path.join(root, "renders", "cache", "trailer_vo.mp3")
    vo_wav = os.path.join(root, "renders", "cache", "trailer_vo.wav")
    mix_wav = os.path.join(root, "renders", "cache", "trailer_mix_30s.wav")
    bg_wav = os.path.join(root, "assets", "audio", "soundscape_300s.wav")

    if not os.path.exists(vo_wav):
        subprocess.run(
            [
                "uvx",
                "edge-tts",
                "--voice",
                "ms-MY-OsmanNeural",
                "--rate",
                "+6%",
                "--text",
                TRAILER_NARRATION_MS,
                "--write-media",
                vo_mp3,
            ],
            check=True,
        )
        subprocess.run(
            ["ffmpeg", "-y", "-i", vo_mp3, "-ar", "48000", "-ac", "2", vo_wav],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    # Mix 30s of our original cinematic soundscape (starting at 85s where turbine+beat+50Hz shine) + fade out at 28-30s
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-ss",
            "85",
            "-t",
            "30",
            "-i",
            bg_wav,
            "-i",
            vo_wav,
            "-filter_complex",
            "[0:a]volume=0.62,afade=t=in:st=0:d=0.6,afade=t=out:st=27.8:d=2.2[bg];"
            "[1:a]adelay=700|700,apad=whole_dur=30,asplit=2[vo_sc][vo_mix];"
            "[bg][vo_sc]sidechaincompress=threshold=0.04:ratio=5:attack=40:release=320[bg_duck];"
            "[bg_duck][vo_mix]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[out]",
            "-map",
            "[out]",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-t",
            "30",
            mix_wav,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return mix_wav


def write_trailer_ass(ass_path: str):
    header = """[Script Info]
Title: THE JOURNEY OF ELECTRICITY - 30s Trailer
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Badge,Inter,34,&H00FFD900,&H00F2F5F5,&H001F1107,&HC807111F,-1,0,0,0,100,100,2.0,0,3,10.0,0.0,7,84,84,54,1
Style: Sub,Inter,58,&H00F2F5F5,&H00FFD900,&H001F1107,&H9007111F,-1,0,0,0,100,100,1.0,0,1,3.2,1.5,2,140,140,86,1
Style: HeroTitle,Inter Display,104,&H00F2F5F5,&H001F94FF,&H001F1107,&H8007111F,-1,0,0,0,100,100,4.0,0,1,4.0,2.0,5,120,120,60,1
Style: Credit,Inter Display,48,&H00FFD900,&H00F2F5F5,&H001F1107,&H00000000,-1,0,0,0,100,100,7.0,0,1,2.0,0.0,5,120,120,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def ts(s):
        return f"0:00:{s:05.2f}"

    events = []
    for i, (sid, _slug, _a, _b, top, sub) in enumerate(TRAILER_SHOTS):
        t0 = i * 3.0
        t1 = t0 + 3.0
        if sid < 14:
            events.append(
                f"Dialogue: 1,{ts(t0 + 0.15)},{ts(t1 - 0.1)},Badge,,0,0,0,,{{\\fad(160,160)}}▸  {top}  •  {sub}"
            )
    # Impact & Finale typography
    events.append(
        "Dialogue: 3,0:00:00.80,0:00:02.60,HeroTitle,,0,0,0,,{\\fad(120,180)\\fscx94\\fscy94\\t(0,180,\\fscx103\\fscy103)\\t(180,280,\\fscx100\\fscy100)}PERNAH TERFIKIR?"
    )
    events.append(
        "Dialogue: 3,0:00:27.10,0:00:28.80,HeroTitle,,0,0,0,,{\\fad(200,200)}DARI SEKECIL ATOM\\N{\\fs68\\c&HFFD900&}HINGGA MENERANGI DUNIA."
    )
    events.append(
        "Dialogue: 3,0:00:28.85,0:00:29.90,Credit,,0,0,0,,{\\fad(200,300)}A FILM BY MARZUKI"
    )

    # Timed Malay subtitles synced to trailer VO
    subs = [
        (0.7, 5.2, "Pernah tak korang terfikir... dari mana datangnya {\\c&HFFD900&}ELEKTRIK{\\c&HF2F5F5&} setiap kali kita cas telefon?"),
        (5.3, 10.2, "Semuanya bermula di dalam {\\c&H1F94FF&}REAKTOR NUKLEAR{\\c&HF2F5F5&}, apabila nukleus uranium terbelah menghasilkan haba."),
        (10.3, 16.5, "Haba itu menghasilkan stim, memutarkan {\\c&HFFD900&}TURBIN & PENJANA{\\c&HF2F5F5&} tiga fasa 50 Hz."),
        (16.6, 22.8, "Voltan dinaikkan ke {\\c&HFFD900&}275 kV{\\c&HF2F5F5&} merentasi rangkaian grid, sebelum diturunkan terus ke rumah kita."),
        (22.9, 27.0, "Dari sekecil {\\c&H1F94FF&}ATOM{\\c&HF2F5F5&}... hinggalah menerangi dunia."),
    ]
    for a, b, txt in subs:
        events.append(
            f"Dialogue: 4,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\move(960,994,960,972,0,180)\\fad(130,130)}}{txt}"
        )

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(events) + "\n")


def write_player_html(out_html: str, mp4_url: str, title: str):
    html = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>
  body {{ margin:0; background:#07111F; color:#F5F5F2; font-family:Inter,system-ui,sans-serif; display:flex; flex-direction:column; align-items:center; min-height:100vh; padding:24px; box-sizing:border-box; }}
  .wrap {{ width:100%; max-width:1120px; }}
  h1 {{ margin:0 0 6px; font-size:1.5rem; letter-spacing:0.04em; color:#00D9FF; }}
  p {{ margin:0 0 18px; color:#A8B8C8; font-size:0.95rem; }}
  video {{ width:100%; border-radius:12px; border:1px solid rgba(0,217,255,0.35); background:#000; box-shadow:0 20px 60px rgba(0,0,0,0.6); }}
  .meta {{ display:flex; flex-wrap:wrap; gap:12px; margin-top:14px; font-size:0.85rem; color:#E6EDF4; }}
  .pill {{ background:rgba(0,217,255,0.12); border:1px solid rgba(0,217,255,0.3); padding:6px 12px; border-radius:999px; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>THE JOURNEY OF ELECTRICITY · DARI SEKECIL ATOM HINGGA MENERANGI DUNIA</h1>
  <p>A Film by Marzuki · Native 1080p60 · Blender 4.3 + Rust + Malaysian Malay Narration (ms-MY-OsmanNeural)</p>
  <video controls playsinline preload="metadata" poster="Nuclear_Electricity_Thumbnail.png">
    <source src="{mp4_url}" type="video/mp4">
    Your browser does not support HTML5 video playback.
  </video>
  <div class="meta">
    <span class="pill">1920 × 1080 · 60 FPS</span>
    <span class="pill">H.264 High · Rec.709</span>
    <span class="pill">AAC 48 kHz Stereo · -14 LUFS</span>
    <span class="pill">Malaysian Malay Narration &amp; Kinetic Subtitles</span>
  </div>
</div>
</body>
</html>
"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    args = p.parse_args()
    root = args.root

    helper_py = os.path.join(root, "renders", "cache", "blender_fast_trailer.py")
    os.makedirs(os.path.dirname(helper_py), exist_ok=True)
    with open(helper_py, "w", encoding="utf-8") as f:
        f.write(BLENDER_FAST_HELPER)

    clips_dir = os.path.join(root, "renders", "cache", "trailer_clips")
    os.makedirs(clips_dir, exist_ok=True)

    clip_paths = []
    t_all = time.time()
    for idx, (sid, slug, f0, f1, _top, _sub) in enumerate(TRAILER_SHOTS, start=1):
        clip_mp4 = os.path.join(clips_dir, f"shot_{idx:02d}_s{sid:02d}.mp4")
        clip_paths.append(clip_mp4)
        if os.path.exists(clip_mp4) and os.path.getsize(clip_mp4) > 50_000:
            print(f"[trailer] Shot {idx:02d}/10 (Scene {sid:02d}) already rendered, skipping.", flush=True)
            continue

        blend_path = os.path.join(root, "scenes", slug, f"scene_{sid:02d}.blend")
        tmp_dir = f"/tmp/ne_trailer_shot_{idx:02d}"
        shutil.rmtree(tmp_dir, ignore_errors=True)
        os.makedirs(tmp_dir, exist_ok=True)

        print(f"[trailer] Rendering Shot {idx:02d}/10: Scene {sid:02d} frames {f0}..={f1} (180 native frames)...", flush=True)
        t0 = time.time()
        subprocess.run(
            [
                "blender",
                "--background",
                blend_path,
                "--python",
                helper_py,
                "--",
                str(f0),
                str(f1),
                tmp_dir,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-framerate",
                "60",
                "-start_number",
                str(f0),
                "-i",
                os.path.join(tmp_dir, "frame_%06d.jpg"),
                "-c:v",
                "libx264",
                "-profile:v",
                "high",
                "-level:v",
                "4.2",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "16",
                "-r",
                "60",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-movflags",
                "+faststart",
                clip_mp4,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        shutil.rmtree(tmp_dir, ignore_errors=True)
        print(f"[trailer] Shot {idx:02d}/10 done in {time.time() - t0:.1f}s -> {clip_mp4}", flush=True)

    # Audio & ASS subtitles
    print("[trailer] Building 30s Malaysian Malay audio mix (-14 LUFS)...", flush=True)
    mix_wav = build_trailer_audio(root)
    ass_path = os.path.join(root, "renders", "cache", "trailer_30s.ass")
    write_trailer_ass(ass_path)

    concat_txt = os.path.join(root, "renders", "cache", "trailer_concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for cp in clip_paths:
            f.write(f"file '{cp}'\n")

    out_final = os.path.join(root, "output", "final", "Nuclear_Electricity_Trailer_30s.mp4")
    out_clean = os.path.join(root, "output", "clean", "Nuclear_Electricity_Trailer_Clean_30s.mp4")
    out_preview = os.path.join(root, "output", "final", "Nuclear_Electricity_Trailer_Preview.mp4")
    out_webp = os.path.join(root, "output", "thumbnails", "preview.webp")
    out_player = os.path.join(root, "output", "final", "Player.html")

    # 1. Clean 30s 1080p60 trailer (with audio, no burned-in subtitles)
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-i", mix_wav, "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
            "-pix_fmt", "yuv420p", "-crf", "17", "-r", "60",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "320k",
            "-t", "30", "-movflags", "+faststart", out_clean,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 2. Final 30s 1080p60 trailer (with kinetic Malay subtitles & callouts + audio)
    vf_ass = f"ass='{ass_path}'"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", out_clean, "-vf", vf_ass,
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
            "-pix_fmt", "yuv420p", "-crf", "17", "-r", "60",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "copy", "-t", "30", "-movflags", "+faststart", out_final,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 3. Web-optimized Preview MP4 (<9 MB, 720p30/60 + AAC 128k stereo audio for fast GitHub playback)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", out_final,
            "-vf", "scale=1280:720",
            "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-b:v", "1800k", "-maxrate", "2200k", "-bufsize", "4000k",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
            "-t", "30", "-movflags", "+faststart", out_preview,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 4. Animated preview.webp (for instant GitHub README preview, ~4-6 MB)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", out_final,
            "-vf", "fps=10,scale=640:360:flags=lanczos",
            "-c:v", "libwebp", "-lossless", "0", "-compression_level", "5",
            "-q:v", "55", "-loop", "0", "-an", "-t", "30", out_webp,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    # 5. Standalone HTML5 Player with audio playback
    write_player_html(
        out_player,
        "Nuclear_Electricity_Trailer_30s.mp4",
        "THE JOURNEY OF ELECTRICITY · Dari Sekecil Atom Hingga Menerangi Dunia",
    )

    print(f"[trailer] ALL COMPLETE in {(time.time() - t_all)/60.0:.1f} min!", flush=True)
    print(f"  Final 1080p60: {out_final}", flush=True)
    print(f"  Clean 1080p60: {out_clean}", flush=True)
    print(f"  Preview MP4:   {out_preview}", flush=True)
    print(f"  Preview WebP:  {out_webp}", flush=True)
    print(f"  Player HTML:   {out_player}", flush=True)


if __name__ == "__main__":
    main()
