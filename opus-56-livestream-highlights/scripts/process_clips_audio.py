#!/usr/bin/env python3
"""Trim exact highlight clips, apply broadcast audio enhancement (-15 LUFS, 48kHz), and extract 10Hz audio envelope."""
import json
import subprocess
from pathlib import Path
import numpy as np
from scipy.io import wavfile

ROOT = Path("livestream-highlights")
CLIPS_RAW = ROOT / "source" / "clips"
CLIPS_PUB = ROOT / "public" / "clips"
ANALYSIS = ROOT / "analysis"
CLIPS_PUB.mkdir(parents=True, exist_ok=True)

AUDIO_FILTER = (
    "highpass=f=70,"
    "afftdn=nf=-26,"
    "equalizer=f=2800:t=q:w=1.2:g=2.0,"
    "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120:makeup=2,"
    "loudnorm=I=-15:TP=-1.5:LRA=11"
)

def extract_envelope(mp4_path: Path) -> list[float]:
    tmp_wav = Path("/tmp/env_tmp.wav")
    subprocess.run([
        "ffmpeg", "-y", "-i", str(mp4_path),
        "-vn", "-ac", "1", "-ar", "16000", str(tmp_wav)
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sr, data = wavfile.read(str(tmp_wav))
    tmp_wav.unlink(missing_ok=True)
    arr = data.astype(np.float32) / 32768.0
    hop = int(sr * 0.1)  # 10 Hz
    rms = []
    for i in range(0, len(arr), hop):
        chunk = arr[i:i+hop]
        if len(chunk) == 0:
            break
        rms.append(float(np.sqrt(np.mean(chunk * chunk))))
    if not rms:
        return []
    p95 = float(np.percentile(rms, 95)) + 1e-6
    return [round(min(1.0, v / p95), 3) for v in rms]

def main():
    trims = json.loads((ANALYSIS / "clip_trims.json").read_text())
    for item in trims:
        cid = item["id"]
        in_mp4 = CLIPS_RAW / f"raw_{cid}.mp4"
        out_mp4 = CLIPS_PUB / f"clip_{cid}.mp4"
        rel_start = item["rel_start_s"]
        rel_end = item["rel_end_s"]
        dur = round(rel_end - rel_start, 3)
        print(f"[{cid}] Trimming {rel_start:.2f}s -> {rel_end:.2f}s (dur={dur:.2f}s) with broadcast audio chain...")
        cmd = [
            "ffmpeg", "-y",
            "-ss", f"{rel_start:.3f}",
            "-i", str(in_mp4),
            "-t", f"{dur:.3f}",
            "-vf", "fps=60,scale=1920:1080:flags=lanczos",
            "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p",
            "-af", AUDIO_FILTER,
            "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart",
            str(out_mp4),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        env = extract_envelope(out_mp4)
        (ANALYSIS / f"clip_{cid}_audio_envelope.json").write_text(json.dumps(env))
        print(f"[{cid}] Ready: {out_mp4} ({out_mp4.stat().st_size/1e6:.1f} MB, {len(env)} envelope samples)")

if __name__ == "__main__":
    main()
