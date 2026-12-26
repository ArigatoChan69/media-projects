#!/usr/bin/env python3
import os
import shutil
import subprocess
import sys

ARTIFACT_DIR = "/data/home/.t3/userdata/providers/antigravity/ac0a3dfd6dddb20962cecff6ee5fe65e19d3923be20e52c5ab52ff877f7e4c32/antigravity-acp/brain/7efeeb0c-99db-4ec0-bba8-0ececc73f22b"
WORKSPACE = "/data/home/.t3/scratch/2026-12-26-generate-using-character-reference-images-f7a60233"
FRAMES_DIR = os.path.join(WORKSPACE, "frames")
WORK_DIR = os.path.join(WORKSPACE, "work")
CLIPS_DIR = os.path.join(WORK_DIR, "clips")
REF_VIDEO = "/data/home/.t3/userdata/attachments/d4de8e9f-1d9f-496a-b288-0125f7a60233-54b07fa9-af15-4e43-a585-0bf78b9b6357-mp4.mp4"
OUT_VIDEO = os.path.join(WORKSPACE, "muhamad_marzuki_mv_15s.mp4")

SHOTS = [
    ("shot_01", "shot_01_1798291399235.jpg"),
    ("shot_02", "shot_02_1798291374259.jpg"),
    ("shot_03", "shot_03_1798291380942.jpg"),
    ("shot_04", "shot_04_1798291369364.jpg"),
    ("shot_05", "shot_05_1798291417626.jpg"),
    ("shot_06", "shot_06_1798291395733.jpg"),
    ("shot_07", "shot_07_1798291384888.jpg"),
    ("shot_08", "shot_08_1798291418156.jpg"),
]

FPS = 24
W, H = 1280, 720

def run(cmd):
    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print("FAILED:", " ".join(cmd))
        print(res.stderr[-2000:])
        sys.exit(1)
    return res

def main():
    os.makedirs(FRAMES_DIR, exist_ok=True)
    os.makedirs(CLIPS_DIR, exist_ok=True)

    shot_paths = {}
    for key, fname in SHOTS:
        src = os.path.join(ARTIFACT_DIR, fname)
        dst = os.path.join(FRAMES_DIR, f"{key}.jpg")
        shutil.copy2(src, dst)
        shot_paths[key] = dst

    # 1. Build 15.0s audio track from reference video (0..9.5s + crossfade into 4.0..9.6s + clean fadeout)
    audio_15s = os.path.join(WORK_DIR, "audio_15s.m4a")
    run([
        "ffmpeg", "-y",
        "-i", REF_VIDEO,
        "-filter_complex",
        "[0:a]asplit=2[a1][a2];"
        "[a1]atrim=0:9.6,asetpts=PTS-STARTPTS[p1];"
        "[a2]atrim=4.0:9.6,asetpts=PTS-STARTPTS[p2];"
        "[p1][p2]acrossfade=d=0.20:c1=tri:c2=tri,atrim=0:15.0,afade=t=out:st=14.65:d=0.35[aout]",
        "-map", "[aout]",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
        audio_15s,
    ])

    # 2. Define 15.00s timeline (exact 360 frames @ 24fps)
    # Each entry: (shot_key, frames, effect_type, neg_flash_head_frames)
    # Sum of frames MUST equal 360 (15.0s * 24fps)
    timeline = [
        # --- Section 1: Bold showcase cuts synced to ~0.5s beats (0.0s - 10.0s = 240 frames) ---
        ("shot_01", 30, "punch_tilt_pos", 0),   # 1.25s: Fighting stance punch-in + snappy tilt
        ("shot_02", 28, "snap_zoom_in",   2),   # 1.17s: Wink & point close-up + negative flash hit
        ("shot_03", 30, "dutch_rock_neg", 0),   # 1.25s: Reaching hand wide-angle + Dutch rock
        ("shot_04", 30, "fisheye_bounce", 2),   # 1.25s: High-angle grin + stop-motion bounce
        ("shot_05", 30, "slide_zoom_pos", 0),   # 1.25s: Side-profile laugh + snappy zoom
        ("shot_06", 32, "impact_drop",    2),   # 1.33s: Low-angle superhero crouch + impact shake
        ("shot_07", 30, "wink_pop",       0),   # 1.25s: Finger-snap wink + tilt pop
        ("shot_08", 30, "finale_sweep",   2),   # 1.25s: Arms-wide lookbook hero shot

        # --- Section 2: Rapid jump-cut climax! (10.0s - 15.0s = 120 frames) ---
        ("shot_02", 12, "tight_punch_l",  2),   # 0.50s
        ("shot_06", 12, "tight_punch_r",  0),   # 0.50s
        ("shot_04", 12, "dutch_rock_pos", 2),   # 0.50s
        ("shot_01", 10, "tight_punch_r",  0),   # 0.42s
        ("shot_07", 10, "tight_punch_l",  2),   # 0.42s
        ("shot_03",  8, "snap_zoom_in",   0),   # 0.33s
        ("shot_05",  8, "dutch_rock_neg", 2),   # 0.33s
        ("shot_02",  6, "tight_punch_r",  0),   # 0.25s
        ("shot_06",  6, "tight_punch_l",  2),   # 0.25s
        ("shot_01",  6, "snap_zoom_in",   0),   # 0.25s
        ("shot_08", 30, "grand_finale",   2),   # 1.25s: Grand finale hold with stop-motion energy
    ]

    total_frames = sum(x[1] for x in timeline)
    assert total_frames == 360, f"Expected 360 frames, got {total_frames}"

    # Render each segment cleanly at 1280x720 24fps
    # Using stop-motion stepped time (floor(t*8)/8 or floor(t*12)/12) for TRIGGER/zine snappiness!
    clip_list_path = os.path.join(WORK_DIR, "concat.txt")
    clip_paths = []

    for idx, (shot_key, nframes, fx, neg_frames) in enumerate(timeline):
        img = shot_paths[shot_key]
        out_clip = os.path.join(CLIPS_DIR, f"seg_{idx:02d}.mp4")
        dur = nframes / FPS

        # High-res overscan canvas (1920x1080) so rotate + crop never show borders
        # Stepped stop-motion frame index: q = floor(on/2)*2 (12fps feel) or floor(on/3)*3 (8fps feel)
        if fx == "punch_tilt_pos":
            # Snappy zoom out from 1.22 -> 1.06 in stepped bursts + +4 deg tilt
            zp = f"zoompan=z='1.06+0.16*exp(-floor(on/2)*0.22)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0.065*sin(floor(t*6)*0.9)':fillcolor=black"
        elif fx == "snap_zoom_in":
            # Stop-motion punch-in 1.05 -> 1.22
            zp = f"zoompan=z='1.05+0.17*(floor(on/3)*3/{nframes})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='-0.055*cos(floor(t*8)*0.7)':fillcolor=black"
        elif fx == "dutch_rock_neg":
            zp = f"zoompan=z='1.12+0.06*sin(floor(on/3)*1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='-0.08+0.05*sin(floor(t*6)*1.2)':fillcolor=black"
        elif fx == "dutch_rock_pos":
            zp = f"zoompan=z='1.14+0.05*cos(floor(on/2)*1.2)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0.08-0.05*sin(floor(t*8)*1.3)':fillcolor=black"
        elif fx == "fisheye_bounce":
            zp = f"zoompan=z='1.06+0.14*abs(sin(floor(on/3)*0.65))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0.05*sin(floor(t*8)*1.4)':fillcolor=black"
        elif fx == "slide_zoom_pos":
            zp = f"zoompan=z='1.15-0.07*(floor(on/2)*2/{nframes})':x='iw/2-(iw/zoom/2)+18*sin(floor(on/3))':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='-0.045':fillcolor=black"
        elif fx == "impact_drop":
            # Heavy slam zoom + shake
            zp = f"zoompan=z='1.08+0.20*exp(-floor(on/2)*0.25)':x='iw/2-(iw/zoom/2)+22*sin(on*2.5)*exp(-on*0.18)':y='ih/2-(ih/zoom/2)+18*cos(on*2.1)*exp(-on*0.18)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0.07*exp(-t*4)*sin(t*30)':fillcolor=black"
        elif fx == "wink_pop":
            zp = f"zoompan=z='1.08+0.12*(floor(on/3)*3/{nframes})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0.06*sin(floor(t*6)*1.1)':fillcolor=black"
        elif fx == "finale_sweep":
            zp = f"zoompan=z='1.20-0.14*(floor(on/2)*2/{nframes})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = f"rotate='-0.06+0.06*(floor(t*8)/8/{dur:.3f})':fillcolor=black"
        elif fx == "tight_punch_l":
            zp = f"zoompan=z='1.22+0.10*(floor(on/2)*2/{nframes})':x='iw/2-(iw/zoom/2)-25':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='-0.09':fillcolor=black"
        elif fx == "tight_punch_r":
            zp = f"zoompan=z='1.22+0.10*(floor(on/2)*2/{nframes})':x='iw/2-(iw/zoom/2)+25':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0.09':fillcolor=black"
        elif fx == "grand_finale":
            zp = f"zoompan=z='1.24-0.18*min(1,floor(on/2)*2/16.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0.07*exp(-t*3.5)*cos(floor(t*12))':fillcolor=black"
        else:
            zp = f"zoompan=z='1.10':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nframes}:s=1536x864:fps={FPS}"
            rot = "rotate='0':fillcolor=black"

        # Build filter chain: scale up clean -> zoompan -> rotate -> center crop to 1280x720 -> optional sudden negative-flash frames -> punchy contrast/saturation
        filters = [
            "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
            zp,
            rot,
            f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/2",
            "eq=contrast=1.06:saturation=1.12",
        ]
        if neg_frames > 0:
            # Sudden negative-flash on the first `neg_frames` frames of the cut!
            filters.append(f"negate=enable='lt(n,{neg_frames})'")
        # Slight crisp punch on beat 0
        filters.append("format=yuv420p")

        vf = ",".join(filters)
        run([
            "ffmpeg", "-y",
            "-i", img,
            "-vf", vf,
            "-frames:v", str(nframes),
            "-r", str(FPS),
            "-c:v", "libx264", "-preset", "fast", "-crf", "16",
            "-pix_fmt", "yuv420p",
            out_clip,
        ])
        clip_paths.append(out_clip)
        print(f"Rendered seg_{idx:02d} ({shot_key}, {nframes}f, {fx}, neg={neg_frames})")

    with open(clip_list_path, "w") as f:
        for p in clip_paths:
            f.write(f"file '{p}'\n")

    # 3. Concatenate all segments and mux with the 15.0s audio track
    run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", clip_list_path,
        "-i", audio_15s,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart",
        "-shortest",
        OUT_VIDEO,
    ])
    print("DONE:", OUT_VIDEO)

if __name__ == "__main__":
    main()
