#!/usr/bin/env python3
"""Download 1080p60 padded source clips for the 5 selected highlights using yt-dlp."""
import json
import subprocess
from pathlib import Path

ROOT = Path("livestream-highlights")
SEL = json.loads((ROOT / "analysis" / "selected-highlights.json").read_text())
CLIPS_DIR = ROOT / "source" / "clips"
CLIPS_DIR.mkdir(parents=True, exist_ok=True)
URL = "https://www.youtube.com/live/_6t6tKg9Hh0?si=sH5I3J59lwHsVu1Z"

def fmt_sec(s: float) -> str:
    h = int(s // 3600)
    m = int((s % 3600) // 60)
    rem = s % 60
    return f"{h:02d}:{m:02d}:{rem:05.2f}"

for item in SEL["selected_highlights"]:
    cid = item["id"]
    out_path = CLIPS_DIR / f"raw_{cid}.mp4"
    if out_path.exists() and out_path.stat().st_size > 500_000:
        print(f"[{cid}] Already exists: {out_path} ({out_path.stat().st_size/1e6:.1f} MB)")
        continue
    start = max(0.0, item["source_start_s"] - item.get("pad_before_s", 5.0))
    end = item["source_end_s"] + item.get("pad_after_s", 5.0)
    section = f"*{fmt_sec(start)}-{fmt_sec(end)}"
    print(f"[{cid}] Downloading {section} -> {out_path}")
    cmd = [
        "yt-dlp",
        "-f", "299+140/299+251/bestvideo[height<=1080]+bestaudio",
        "--download-sections", section,
        "--force-keyframes-at-cuts",
        "--merge-output-format", "mp4",
        "--no-warnings",
        "-o", str(out_path),
        URL,
    ]
    subprocess.run(cmd, check=True)
    # Record exact download window
    meta = {"id": cid, "download_start_s": start, "download_end_s": end, "section": section}
    (CLIPS_DIR / f"raw_{cid}.meta.json").write_text(json.dumps(meta, indent=2))
    print(f"[{cid}] Done: {out_path.stat().st_size/1e6:.1f} MB")
