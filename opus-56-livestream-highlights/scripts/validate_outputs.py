#!/usr/bin/env python3
"""Autonomous QA & FFprobe validation for all 5 rendered highlight MP4s."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path("livestream-highlights")
OUT_DIR = ROOT / "output"
PREVIEWS = ROOT / "previews"
REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)

def probe_file(path: Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ]
    res = subprocess.run(cmd, check=True, capture_output=True, text=True)
    return json.loads(res.stdout)

def measure_loudness(path: Path) -> dict:
    cmd = [
        "ffmpeg", "-i", str(path),
        "-af", "loudnorm=I=-15:TP=-1.5:LRA=11:print_format=json",
        "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", res.stderr, re.S)
    if not m:
        return {"input_i": None, "input_tp": None, "input_lra": None}
    d = json.loads(m.group(0))
    return {
        "integrated_lufs": float(d["input_i"]),
        "true_peak_dbtp": float(d["input_tp"]),
        "loudness_range_lu": float(d["input_lra"]),
    }

def check_black_frames(path: Path) -> int:
    cmd = [
        "ffmpeg", "-i", str(path),
        "-vf", "blackdetect=d=0.5:pix_th=0.05",
        "-an", "-f", "null", "-",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return len(re.findall(r"black_duration:", res.stderr))

def extract_qa_frames(path: Path, cid: str, dur: float):
    for tag, frac in [("start", 0.08), ("mid", 0.50), ("end", 0.88)]:
        ts = max(0.5, dur * frac)
        out = PREVIEWS / f"qa_{cid}_{tag}.jpg"
        subprocess.run([
            "ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(path),
            "-frames:v", "1", "-q:v", "3", str(out)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    results = []
    all_pass = True
    for cid in ["01", "02", "03", "04", "05"]:
        mp4 = OUT_DIR / f"{cid}_highlight.mp4"
        srt = OUT_DIR / f"{cid}_highlight.srt"
        thumb = OUT_DIR / f"{cid}_thumbnail.png"
        if not mp4.exists():
            print(f"[{cid}] MISSING {mp4}")
            all_pass = False
            continue
        info = probe_file(mp4)
        vstream = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
        astream = next((s for s in info["streams"] if s["codec_type"] == "audio"), {})
        fmt = info["format"]

        w = int(vstream.get("width", 0))
        h = int(vstream.get("height", 0))
        fps_str = vstream.get("r_frame_rate", "0/1")
        num, den = (int(x) for x in fps_str.split("/"))
        fps = round(num / max(1, den), 3)
        vcodec = vstream.get("codec_name", "")
        acodec = astream.get("codec_name", "")
        sr = int(astream.get("sample_rate", 0))
        dur = round(float(fmt.get("duration", 0)), 2)
        size_mb = round(mp4.stat().st_size / (1024 * 1024), 2)

        loud = measure_loudness(mp4)
        black_runs = check_black_frames(mp4)
        extract_qa_frames(mp4, cid, dur)

        checks = {
            "resolution_1920x1080": (w == 1920 and h == 1080),
            "fps_60": abs(fps - 60.0) < 0.05,
            "vcodec_h264": vcodec == "h264",
            "acodec_aac": acodec == "aac",
            "audio_48khz": sr == 48000,
            "duration_30_60s": (30.0 <= dur <= 60.5),
            "true_peak_below_minus_1dbtp": (loud["true_peak_dbtp"] is not None and loud["true_peak_dbtp"] <= -1.0),
            "no_unexpected_black_runs": black_runs == 0,
            "srt_exists": srt.exists(),
            "thumbnail_exists": thumb.exists(),
        }
        passed = all(checks.values())
        if not passed:
            all_pass = False

        rec = {
            "id": cid,
            "file": str(mp4),
            "size_mb": size_mb,
            "width": w,
            "height": h,
            "fps": fps,
            "vcodec": vcodec,
            "acodec": acodec,
            "sample_rate": sr,
            "duration_s": dur,
            "loudness": loud,
            "black_runs_gt_0_5s": black_runs,
            "checks": checks,
            "passed": passed,
        }
        results.append(rec)
        print(f"[{cid}] {w}x{h}@{fps}fps {vcodec}/{acodec}@{sr}Hz dur={dur}s {size_mb}MB LUFS={loud['integrated_lufs']} TP={loud['true_peak_dbtp']} PASS={passed}")

    (REPORTS / "validation-metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")

    # Write Markdown report
    lines = [
        "# Technical Validation & QA Report",
        "",
        f"**Overall Status**: {'PASS — All 5 deliverables meet every technical specification' if all_pass else 'ATTENTION REQUIRED — See failed checks below'}",
        "",
        "| Clip | Resolution | FPS | Video / Audio | Sample Rate | Duration | Size | Integrated LUFS | True Peak | Black Runs | Status |",
        "|------|------------|-----|---------------|-------------|----------|------|-----------------|-----------|------------|--------|",
    ]
    for r in results:
        lu = r["loudness"]
        lines.append(
            f"| `{r['id']}_highlight.mp4` | {r['width']}×{r['height']} | {r['fps']} | "
            f"{r['vcodec'].upper()} / {r['acodec'].upper()} | {r['sample_rate']} Hz | "
            f"{r['duration_s']} s | {r['size_mb']} MB | {lu['integrated_lufs']} LUFS | "
            f"{lu['true_peak_dbtp']} dBTP | {r['black_runs_gt_0_5s']} | {'PASS' if r['passed'] else 'FAIL'} |"
        )
    lines.append("")
    lines.append("## Deliverables Verified")
    for r in results:
        lines.append(f"- `output/{r['id']}_highlight.mp4`, `output/{r['id']}_highlight.srt`, `output/{r['id']}_thumbnail.png`")
    (REPORTS / "technical-validation-report.md").write_text("\n".join(lines), encoding="utf-8")
    print("Wrote reports/technical-validation-report.md")

if __name__ == "__main__":
    main()
