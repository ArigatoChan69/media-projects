#!/usr/bin/env python3
"""Parse YouTube json3 transcript into structured analysis/transcript.json, transcript.srt, and readable chunks."""
import json
import os
import re
from pathlib import Path

ROOT = Path("livestream-highlights")
SRC = ROOT / "source" / "livestream_audio.ms.json3"
OUT_JSON = ROOT / "analysis" / "transcript.json"
OUT_SRT = ROOT / "analysis" / "transcript.srt"
OUT_TXT = ROOT / "analysis" / "transcript_readable.txt"

def fmt_ts(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

def fmt_mmss(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def main():
    data = json.loads(SRC.read_text(encoding="utf-8"))
    events = data.get("events", [])
    segments = []
    for ev in events:
        if "segs" not in ev:
            continue
        t_start = ev.get("tStartMs", 0) / 1000.0
        dur = ev.get("dDurationMs", 0) / 1000.0
        words = []
        parts = []
        for seg in ev["segs"]:
            txt = seg.get("utf8", "")
            if txt == "\n":
                continue
            off = seg.get("tOffsetMs", 0) / 1000.0
            clean = txt.strip()
            if clean:
                words.append({
                    "word": clean,
                    "start": round(t_start + off, 3),
                })
            parts.append(txt)
        text = re.sub(r"\s+", " ", "".join(parts)).strip()
        if not text:
            continue
        # Estimate word end times
        for i, w in enumerate(words):
            if i + 1 < len(words):
                w["end"] = words[i + 1]["start"]
            else:
                w["end"] = round(t_start + max(dur, 0.3), 3)
        segments.append({
            "id": len(segments),
            "start": round(t_start, 3),
            "end": round(t_start + max(dur, 0.3), 3),
            "text": text,
            "words": words,
        })

    # Fix overlapping segment ends
    for i in range(len(segments) - 1):
        if segments[i]["end"] > segments[i + 1]["start"]:
            segments[i]["end"] = segments[i + 1]["start"]

    OUT_JSON.write_text(json.dumps({
        "source": "youtube_ms_auto_captions",
        "language": "ms",
        "segment_count": len(segments),
        "duration": segments[-1]["end"] if segments else 0,
        "segments": segments,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    # Write SRT
    srt_lines = []
    for i, seg in enumerate(segments, 1):
        srt_lines.append(f"{i}\n{fmt_ts(seg['start'])} --> {fmt_ts(seg['end'])}\n{seg['text']}\n")
    OUT_SRT.write_text("\n".join(srt_lines), encoding="utf-8")

    # Write 2-minute grouped readable text for deep full-stream analysis
    buckets = {}
    for seg in segments:
        b = int(seg["start"] // 120) * 120
        buckets.setdefault(b, []).append(seg["text"])
    lines = []
    for b in sorted(buckets):
        lines.append(f"\n=== [{fmt_mmss(b)} - {fmt_mmss(b+120)}] ({b}s - {b+120}s) ===")
        lines.append(" ".join(buckets[b]))
    OUT_TXT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Parsed {len(segments)} segments, duration={segments[-1]['end']:.1f}s ({segments[-1]['end']/60:.1f} min)")
    print(f"Readable text size: {OUT_TXT.stat().st_size / 1024:.1f} KB, {len(buckets)} 2-min buckets")

if __name__ == "__main__":
    main()
