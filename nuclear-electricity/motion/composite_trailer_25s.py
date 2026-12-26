"""Composites the 25-second (1,500 native 60 FPS frames) 1080p60 trailer from the 8 completed
3-second shots (Scenes 01-08) + the completed 1-second Finale City Skyline clip (Scene 14),
with native Malaysian Malay narration, original soundscape (-14 LUFS), kinetic ASS subtitles,
clean cut, web-optimized Preview MP4 (with audio), animated preview.webp, and Player.html."""
import os
import subprocess

ROOT = "/data/home/.t3/scratch/2026-12-26-pasted-text-txt-t3-context-d1a65f5c/nuclear-electricity"
CLIPS = [
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_01_s01.mp4"),
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_02_s02.mp4"),
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_03_s03.mp4"),
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_04_s04.mp4"),
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_05_s05.mp4"),
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_06_s06.mp4"),
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_07_s07.mp4"),
    os.path.join(ROOT, "renders/cache/trailer_clips/shot_08_s08.mp4"),
    os.path.join(ROOT, "renders/previews/poc_s14_finale.mp4"),
]

NARRATION = (
    "Pernah tak korang terfikir... dari mana sebenarnya datangnya elektrik setiap kali kita cas telefon? "
    "Semuanya bermula di dalam reaktor nuklear, apabila nukleus uranium terbelah untuk menghasilkan haba. "
    "Haba itu menghasilkan stim bertekanan tinggi, memutarkan turbin dan penjana elektrik tiga fasa lima puluh hertz. "
    "Voltan dinaikkan ke dua ratus tujuh puluh lima kilovolt merentasi rangkaian grid. "
    "Dari sekecil atom... hinggalah menerangi dunia."
)

def main():
    os.makedirs(os.path.join(ROOT, "output/final"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "output/clean"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "output/thumbnails"), exist_ok=True)

    for c in CLIPS:
        assert os.path.exists(c), f"Missing clip: {c}"

    concat_txt = os.path.join(ROOT, "renders/cache/trailer25_concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for c in CLIPS:
            f.write(f"file '{c}'\n")

    # 1. Generate Malaysian Malay narration via ms-MY-OsmanNeural
    vo_mp3 = os.path.join(ROOT, "renders/cache/trailer25_vo.mp3")
    vo_wav = os.path.join(ROOT, "renders/cache/trailer25_vo.wav")
    mix_wav = os.path.join(ROOT, "renders/cache/trailer25_mix.wav")
    bg_wav = os.path.join(ROOT, "assets/audio/soundscape_300s.wav")

    subprocess.run(
        [
            "uvx", "edge-tts",
            "--voice", "ms-MY-OsmanNeural",
            "--rate", "+10%",
            "--text", NARRATION,
            "--write-media", vo_mp3,
        ],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", vo_mp3, "-ar", "48000", "-ac", "2", vo_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # Mix 25s soundscape + ducked Malay narration -> -14 LUFS / -1 dBTP
    subprocess.run(
        [
            "ffmpeg", "-y",
            "-ss", "85", "-t", "25", "-i", bg_wav,
            "-i", vo_wav,
            "-filter_complex",
            "[0:a]volume=0.62,afade=t=in:st=0:d=0.5,afade=t=out:st=23.2:d=1.8[bg];"
            "[1:a]adelay=500|500,apad=whole_dur=25,asplit=2[vo_sc][vo_mix];"
            "[bg][vo_sc]sidechaincompress=threshold=0.04:ratio=5:attack=40:release=300[bg_duck];"
            "[bg_duck][vo_mix]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "2", "-t", "25", mix_wav,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # 2. Write kinetic ASS subtitles & badges for exact 25.00s timeline
    ass_path = os.path.join(ROOT, "renders/cache/trailer25.ass")
    ass_text = """[Script Info]
Title: THE JOURNEY OF ELECTRICITY - 25s Trailer
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Badge,Inter,34,&H00FFD900,&H00F2F5F5,&H001F1107,&HC807111F,-1,0,0,0,100,100,2.0,0,3,10.0,0.0,7,84,84,54,1
Style: Sub,Inter,58,&H00F2F5F5,&H00FFD900,&H001F1107,&H9007111F,-1,0,0,0,100,100,1.0,0,1,3.2,1.5,2,140,140,86,1
Style: HeroTitle,Inter Display,100,&H00F2F5F5,&H001F94FF,&H001F1107,&H8007111F,-1,0,0,0,100,100,4.0,0,1,4.0,2.0,5,120,120,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 1,0:00:00.15,0:00:02.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 01  •  DARI MANA DATANGNYA ELEKTRIK?
Dialogue: 1,0:00:03.15,0:00:05.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 02  •  LOJI KUASA NUKLEAR (Simulasi pendidikan)
Dialogue: 1,0:00:06.15,0:00:08.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 03  •  PEMBELAHAN NUKLEUS  •  URANIUM-235
Dialogue: 1,0:00:09.15,0:00:11.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 04  •  PENJANA STIM  •  LITAR PRIMER & SEKUNDER
Dialogue: 1,0:00:12.15,0:00:14.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 05  •  STEAM TURBINE  •  HABA → MEKANIKAL
Dialogue: 1,0:00:15.15,0:00:17.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 06  •  PENJANA 3 FASA  •  50 Hz  •  20 kV
Dialogue: 1,0:00:18.15,0:00:20.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 07  •  STEP-UP TRANSFORMER  •  20 kV → 275 kV
Dialogue: 1,0:00:21.15,0:00:23.90,Badge,,0,0,0,,{\\fad(160,160)}▸  SCENE 08  •  GRID PENGHANTARAN  •  132 / 275 / 500 kV
Dialogue: 3,0:00:00.70,0:00:02.50,HeroTitle,,0,0,0,,{\\fad(120,180)\\fscx94\\fscy94\\t(0,180,\\fscx103\\fscy103)\\t(180,280,\\fscx100\\fscy100)}PERNAH TERFIKIR?
Dialogue: 3,0:00:24.00,0:00:24.98,HeroTitle,,0,0,0,,{\\fad(120,180)}DARI SEKECIL ATOM\\N{\\fs62\\c&HFFD900&}HINGGA MENERANGI DUNIA  •  A FILM BY MARZUKI
Dialogue: 4,0:00:00.50,0:00:05.20,Sub,,0,0,0,,{\\move(960,994,960,972,0,180)\\fad(130,130)}Pernah tak korang terfikir... dari mana datangnya {\\c&HFFD900&}ELEKTRIK{\\c&HF2F5F5&} setiap kali kita cas telefon?
Dialogue: 4,0:00:05.30,0:00:10.50,Sub,,0,0,0,,{\\move(960,994,960,972,0,180)\\fad(130,130)}Semuanya bermula di dalam {\\c&H1F94FF&}REAKTOR NUKLEAR{\\c&HF2F5F5&}, apabila nukleus uranium terbelah menghasilkan haba.
Dialogue: 4,0:00:10.60,0:00:16.80,Sub,,0,0,0,,{\\move(960,994,960,972,0,180)\\fad(130,130)}Haba itu menghasilkan stim, memutarkan {\\c&HFFD900&}TURBIN & PENJANA{\\c&HF2F5F5&} tiga fasa 50 Hz.
Dialogue: 4,0:00:16.90,0:00:21.50,Sub,,0,0,0,,{\\move(960,994,960,972,0,180)\\fad(130,130)}Voltan dinaikkan ke {\\c&HFFD900&}275 kV{\\c&HF2F5F5&} merentasi rangkaian grid.
Dialogue: 4,0:00:21.60,0:00:24.90,Sub,,0,0,0,,{\\move(960,994,960,972,0,180)\\fad(130,130)}Dari sekecil {\\c&H1F94FF&}ATOM{\\c&HF2F5F5&}... hinggalah menerangi dunia.
"""
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(ass_text)

    out_clean = os.path.join(ROOT, "output/clean/Nuclear_Electricity_Trailer_Clean_1080p60.mp4")
    out_final = os.path.join(ROOT, "output/final/Nuclear_Electricity_Trailer_1080p60.mp4")
    out_preview = os.path.join(ROOT, "output/final/Nuclear_Electricity_Preview.mp4")
    out_webp = os.path.join(ROOT, "output/thumbnails/preview.webp")
    out_player = os.path.join(ROOT, "output/final/Player.html")

    # 3. Clean 25s 1080p60 master (with full audio, no burned-in subtitles)
    subprocess.run(
        [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt,
            "-i", mix_wav, "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
            "-pix_fmt", "yuv420p", "-crf", "17", "-r", "60",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "320k",
            "-t", "25", "-movflags", "+faststart", out_clean,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # 4. Final 25s 1080p60 master (with kinetic Malay subtitles & callouts + full audio)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", out_clean, "-vf", f"ass='{ass_path}'",
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
            "-pix_fmt", "yuv420p", "-crf", "17", "-r", "60",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-c:a", "copy", "-t", "25", "-movflags", "+faststart", out_final,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # 5. Web Preview MP4 (<7 MB, 720p60 + AAC 128k stereo sound)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", out_final,
            "-vf", "scale=1280:720",
            "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-b:v", "1800k", "-maxrate", "2200k", "-bufsize", "4000k",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
            "-t", "25", "-movflags", "+faststart", out_preview,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # 6. Animated preview.webp for GitHub README
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", out_final,
            "-vf", "fps=10,scale=640:360:flags=lanczos",
            "-c:v", "libwebp", "-lossless", "0", "-compression_level", "5",
            "-q:v", "55", "-loop", "0", "-an", "-t", "25", out_webp,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    # 7. Standalone HTML5 Player with audio playback & release stream fallback
    release_base = "https://github.com/ArigatoChan69/media-projects/releases/download/nuclear-electricity-v1.0"
    player_html = f"""<!doctype html>
<html lang="ms">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>THE JOURNEY OF ELECTRICITY · Dari Sekecil Atom Hingga Menerangi Dunia</title>
<style>
  body {{ margin:0; background:#07111F; color:#F5F5F2; font-family:Inter,system-ui,sans-serif; display:flex; flex-direction:column; align-items:center; min-height:100vh; padding:24px; box-sizing:border-box; }}
  .wrap {{ width:100%; max-width:1120px; }}
  h1 {{ margin:0 0 6px; font-size:1.5rem; letter-spacing:0.04em; color:#00D9FF; }}
  p {{ margin:0 0 18px; color:#A8B8C8; font-size:0.95rem; }}
  video {{ width:100%; border-radius:12px; border:1px solid rgba(0,217,255,0.35); background:#000; box-shadow:0 20px 60px rgba(0,0,0,0.6); }}
  .meta {{ display:flex; flex-wrap:wrap; gap:10px; margin-top:14px; font-size:0.85rem; }}
  .pill {{ background:rgba(0,217,255,0.12); border:1px solid rgba(0,217,255,0.3); padding:6px 12px; border-radius:999px; color:#E6EDF4; }}
  a {{ color:#FF941F; text-decoration:none; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>THE JOURNEY OF ELECTRICITY · DARI SEKECIL ATOM HINGGA MENERANGI DUNIA</h1>
  <p>A Film by Marzuki · Native 1080p60 · Blender 4.3 + Rust + Malaysian Malay Narration (ms-MY-OsmanNeural)</p>
  <video controls playsinline preload="metadata" poster="Nuclear_Electricity_Thumbnail.png">
    <source src="Nuclear_Electricity_Trailer_1080p60.mp4" type="video/mp4">
    <source src="{release_base}/Nuclear_Electricity_Trailer_1080p60.mp4" type="video/mp4">
    Your browser does not support HTML5 video playback.
  </video>
  <div class="meta">
    <span class="pill">1920 × 1080 · 60 FPS (1,500 native frames)</span>
    <span class="pill">H.264 High · Rec.709</span>
    <span class="pill">AAC 48 kHz Stereo · -14 LUFS</span>
    <span class="pill">Malaysian Malay Voiceover &amp; Kinetic Subtitles</span>
  </div>
</div>
</body>
</html>
"""
    with open(out_player, "w", encoding="utf-8") as f:
        f.write(player_html)

    print("Composited 25s 1080p60 trailer, clean cut, preview MP4, preview.webp, and Player.html!")

if __name__ == "__main__":
    main()
