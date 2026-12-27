#!/usr/bin/env python3
"""Build Remotion highlight configs (with corrected word-level kinetic subtitles) and individual .srt files."""
import json
import re
from pathlib import Path

ROOT = Path("livestream-highlights")
ANALYSIS = ROOT / "analysis"
OUT_DIR = ROOT / "output"
SRC_DATA = ROOT / "src" / "data"
SRC_DATA.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Targeted Malay-English ASR word corrections per clip
WORD_FIXES = {
    "01": {
        "bytecode": "vibe code",
        "semperonok.": "sembrono.",
        "semperonok": "sembrono",
        "byte": "Bun",
        "audited.": "outdated.",
        "audited": "outdated",
        "dokumentation": "documentation",
    },
    "02": {
        "kata": "time",
        "extract": "each thread",
        "goding,": "coding,",
    },
    "03": {
        "Picture": "Feature",
        "picture": "feature",
    },
    "04": {
        "komputer": "computer",
    },
    "05": {
        "EIA,": "AI,",
        "EIA": "AI",
        "suam": "spam",
        "call": "cold",
        "moment": "memang",
    },
}

KEYWORDS = {
    "01": {"semantic", "versioning", "major", "minor", "patch", "breaking", "changes", "vibe", "code", "ai", "outdated", "documentation", "golang", "box", "compute"},
    "02": {"async", "await", "youtube", "interview", "sangkut", "non-blocking", "non", "blocking", "request", "function", "insert", "thread", "node.js"},
    "03": {"ugly", "blue", "background", "barisan", "nasional", "party", "box", "compute", "design", "system", "swimming", "pool", "voice", "admin"},
    "04": {"skydive", "box", "compute", "computer", "use", "protokol", "screenshot", "real", "time", "stream", "model", "v2", "adapter", "desktop", "agent"},
    "05": {"gtm", "go-to-market", "scale", "channel", "ads", "sifu", "fokus", "ai", "spam", "cold", "email", "legit", "human", "proposal", "collab", "partnership", "experience"},
}

IMPACT_WORDS = {
    "01": {"breaking", "outdated", "sembrono", "semantic", "versioning"},
    "02": {"sangkut", "non-blocking", "100"},
    "03": {"ugly", "barisan", "nasional", "swimming", "pool"},
    "04": {"real", "time", "stream", "v2", "adapter"},
    "05": {"spam", "legit", "human", "gtm"},
}

def fmt_srt_ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")

def clean_token(word: str) -> str:
    return re.sub(r"[^a-zA-Z0-9\-\.]", "", word).lower()

def classify_word(cid: str, word: str) -> str:
    tok = clean_token(word)
    if re.fullmatch(r"\d+(\.\d+)?%?", tok) or tok in {"0", "1", "100", "v2"}:
        return "number"
    if tok in IMPACT_WORDS.get(cid, set()):
        return "impact"
    if tok in KEYWORDS.get(cid, set()):
        return "keyword"
    return "normal"

def build_phrases(cid: str, rel_start: float, rel_end: float):
    wdata = json.loads((ANALYSIS / f"clip_{cid}_whisper.json").read_text(encoding="utf-8"))
    fixes = WORD_FIXES.get(cid, {})
    raw_words = []
    for seg in wdata["segments"]:
        for w in seg.get("words", []):
            if w["end"] <= rel_start + 0.05 or w["start"] >= rel_end - 0.05:
                continue
            txt = w["word"].strip()
            if not txt:
                continue
            # Apply targeted ASR correction
            if txt in fixes:
                txt = fixes[txt]
            # Split multi-word replacements cleanly
            parts = txt.split()
            st = max(0.0, w["start"] - rel_start)
            en = min(rel_end - rel_start, max(st + 0.08, w["end"] - rel_start))
            step = (en - st) / max(1, len(parts))
            for i, p in enumerate(parts):
                # Merge stray hyphen/dot-prefixed tokens (e.g. "version" + "-version" -> "version-version")
                if raw_words and (p.startswith("-") or p.startswith(".")):
                    raw_words[-1]["word"] += p
                    raw_words[-1]["end"] = round(st + (i + 1) * step, 3)
                    raw_words[-1]["emphasis"] = classify_word(cid, raw_words[-1]["word"])
                    continue
                raw_words.append({
                    "word": p,
                    "start": round(st + i * step, 3),
                    "end": round(st + (i + 1) * step, 3),
                    "emphasis": classify_word(cid, p),
                })

    # Group into readable 5-8 word phrases (max 2 lines, splitting on pauses > 0.45s or punctuation)
    phrases = []
    cur = []
    for idx, w in enumerate(raw_words):
        if cur:
            gap = w["start"] - cur[-1]["end"]
            char_len = sum(len(x["word"]) + 1 for x in cur)
            prev_punct = cur[-1]["word"].endswith((".", "?", "!", ","))
            if gap > 0.48 or len(cur) >= 8 or char_len >= 44 or (prev_punct and len(cur) >= 4):
                has_impact = any(x["emphasis"] == "impact" for x in cur)
                phrases.append({
                    "id": len(phrases),
                    "start": cur[0]["start"],
                    "end": cur[-1]["end"],
                    "words": cur,
                    "layout": "editorial" if has_impact and len(cur) <= 7 else "standard",
                })
                cur = []
        cur.append(w)
    if cur:
        has_impact = any(x["emphasis"] == "impact" for x in cur)
        phrases.append({
            "id": len(phrases),
            "start": cur[0]["start"],
            "end": cur[-1]["end"],
            "words": cur,
            "layout": "editorial" if has_impact and len(cur) <= 7 else "standard",
        })
    return phrases

def write_srt(cid: str, phrases: list):
    lines = []
    for i, p in enumerate(phrases, 1):
        txt = " ".join(w["word"] for w in p["words"])
        lines.append(f"{i}\n{fmt_srt_ts(p['start'])} --> {fmt_srt_ts(p['end'])}\n{txt}\n")
    (OUT_DIR / f"{cid}_highlight.srt").write_text("\n".join(lines), encoding="utf-8")

def main():
    trims = json.loads((ANALYSIS / "clip_trims.json").read_text())
    sel = {x["id"]: x for x in json.loads((ANALYSIS / "selected-highlights.json").read_text())["selected_highlights"]}

    # Bespoke per-clip camera choreography, info cards, quotes, counters, and SFX cues
    CREATIVE = {
        "01": {
            "cameraKeyframes": [
                {"time": 0.0, "scale": 1.0, "originX": 78, "originY": 78},
                {"time": 6.0, "scale": 1.06, "originX": 85, "originY": 82},
                {"time": 24.0, "scale": 1.04, "originX": 76, "originY": 78},
                {"time": 34.0, "scale": 1.10, "originX": 88, "originY": 84},
                {"time": 47.6, "scale": 1.05, "originX": 84, "originY": 80},
            ],
            "infoCards": [
                {
                    "id": "c01-vibe",
                    "start": 25.0,
                    "end": 44.5,
                    "eyebrow": "AI CODING REALITY",
                    "title": "Why Vibe Coding Breaks",
                    "items": [
                        {"label": "RISK", "value": "AI installs random / deprecated versions"},
                        {"label": "CAUSE", "value": "Model training data is outdated"},
                        {"label": "FIX", "value": "Feed fresh docs directly to AI", "highlight": True},
                    ],
                    "position": "top-left",
                }
            ],
            "quotes": [],
            "counters": [],
            "sfxCues": [
                {"time": 0.08, "file": "sfx_whoosh.wav", "volume": 0.28},
                {"time": 4.5, "file": "sfx_chime.wav", "volume": 0.24},
                {"time": 25.0, "file": "sfx_whoosh.wav", "volume": 0.25},
                {"time": 43.0, "file": "sfx_tick.wav", "volume": 0.22},
            ],
        },
        "02": {
            "cameraKeyframes": [
                {"time": 0.0, "scale": 1.0, "originX": 80, "originY": 80},
                {"time": 5.5, "scale": 1.08, "originX": 88, "originY": 84},
                {"time": 18.0, "scale": 1.03, "originX": 70, "originY": 65},
                {"time": 38.0, "scale": 1.09, "originX": 86, "originY": 82},
                {"time": 57.4, "scale": 1.04, "originX": 80, "originY": 78},
            ],
            "infoCards": [],
            "quotes": [
                {
                    "id": "c02-interview",
                    "start": 4.8,
                    "end": 11.5,
                    "quote": "Time kat YouTube pandai explain — time interview sangkut.",
                    "attribution": "Farhan Helmy",
                    "position": "top-left",
                }
            ],
            "counters": [
                {
                    "id": "c02-100req",
                    "start": 36.5,
                    "end": 49.5,
                    "from": 1,
                    "to": 100,
                    "suffix": " req",
                    "label": "Concurrent Requests",
                    "sublabel": "Handled non-blocking via async / await",
                    "position": "top-left",
                }
            ],
            "sfxCues": [
                {"time": 0.08, "file": "sfx_whoosh.wav", "volume": 0.28},
                {"time": 4.8, "file": "sfx_tick.wav", "volume": 0.25},
                {"time": 22.0, "file": "sfx_chime.wav", "volume": 0.24},
                {"time": 36.5, "file": "sfx_impact.wav", "volume": 0.26},
            ],
        },
        "03": {
            "cameraKeyframes": [
                {"time": 0.0, "scale": 1.02, "originX": 88, "originY": 84},
                {"time": 3.0, "scale": 1.12, "originX": 90, "originY": 85},
                {"time": 16.0, "scale": 1.14, "originX": 91, "originY": 86},
                {"time": 24.0, "scale": 1.08, "originX": 89, "originY": 84},
                {"time": 40.2, "scale": 1.03, "originX": 86, "originY": 82},
            ],
            "infoCards": [
                {
                    "id": "c03-voice",
                    "start": 27.5,
                    "end": 38.5,
                    "eyebrow": "UNRELEASED FEATURE",
                    "title": "Box Compute Voice Prompting",
                    "body": "Admin-only voice input — currently being stress-tested live on stream.",
                    "position": "top-left",
                }
            ],
            "quotes": [
                {
                    "id": "c03-pool",
                    "start": 16.5,
                    "end": 23.0,
                    "quote": "Do you think this is swimming pool, bro? Use Box Compute Design System!",
                    "attribution": "Live Voice Prompt to AI",
                    "position": "top-left",
                }
            ],
            "counters": [],
            "sfxCues": [
                {"time": 0.08, "file": "sfx_impact.wav", "volume": 0.28},
                {"time": 16.5, "file": "sfx_tick.wav", "volume": 0.25},
                {"time": 27.5, "file": "sfx_chime.wav", "volume": 0.22},
            ],
        },
        "04": {
            "cameraKeyframes": [
                {"time": 0.0, "scale": 1.0, "originX": 78, "originY": 78},
                {"time": 12.0, "scale": 1.06, "originX": 86, "originY": 82},
                {"time": 34.0, "scale": 1.09, "originX": 88, "originY": 84},
                {"time": 50.0, "scale": 1.11, "originX": 89, "originY": 84},
                {"time": 59.8, "scale": 1.04, "originX": 82, "originY": 80},
            ],
            "infoCards": [
                {
                    "id": "c04-q",
                    "start": 4.4,
                    "end": 12.5,
                    "eyebrow": "VIEWER QUESTION",
                    "title": "Why is PC control faster on some agents?",
                    "body": "Comparing Box Compute's custom CLI / computer-use protocol against real-time streaming.",
                    "position": "top-left",
                }
            ],
            "quotes": [],
            "counters": [],
            "sfxCues": [
                {"time": 0.08, "file": "sfx_whoosh.wav", "volume": 0.26},
                {"time": 14.0, "file": "sfx_chime.wav", "volume": 0.24},
                {"time": 38.0, "file": "sfx_tick.wav", "volume": 0.24},
            ],
        },
        "05": {
            "cameraKeyframes": [
                {"time": 0.0, "scale": 1.0, "originX": 80, "originY": 80},
                {"time": 12.0, "scale": 1.06, "originX": 87, "originY": 83},
                {"time": 26.0, "scale": 1.10, "originX": 89, "originY": 84},
                {"time": 45.0, "scale": 1.07, "originX": 86, "originY": 82},
                {"time": 58.3, "scale": 1.03, "originX": 82, "originY": 80},
            ],
            "infoCards": [],
            "quotes": [
                {
                    "id": "c05-human",
                    "start": 31.5,
                    "end": 43.0,
                    "quote": "Jangan spam — yang penting nampak legit and human.",
                    "attribution": "Farhan Helmy · Box Compute",
                    "position": "top-left",
                }
            ],
            "counters": [],
            "sfxCues": [
                {"time": 0.08, "file": "sfx_whoosh.wav", "volume": 0.26},
                {"time": 12.0, "file": "sfx_chime.wav", "volume": 0.24},
                {"time": 31.5, "file": "sfx_impact.wav", "volume": 0.24},
            ],
        },
    }

    configs = []
    for t in trims:
        cid = t["id"]
        meta = sel[cid]
        dur = round(t["rel_end_s"] - t["rel_start_s"], 3)
        phrases = build_phrases(cid, t["rel_start_s"], t["rel_end_s"])
        write_srt(cid, phrases)
        env = json.loads((ANALYSIS / f"clip_{cid}_audio_envelope.json").read_text())
        cr = CREATIVE[cid]
        configs.append({
            "id": cid,
            "compositionId": f"Highlight{cid}",
            "videoFile": f"clip_{cid}.mp4",
            "durationSec": dur,
            "headline": meta["headline"],
            "subheadline": meta["subheadline"],
            "speakerName": "Farhan Helmy",
            "speakerRole": "Box Compute",
            "captionPosition": "bottom-left",
            "cameraKeyframes": cr["cameraKeyframes"],
            "phrases": phrases,
            "infoCards": cr["infoCards"],
            "quotes": cr["quotes"],
            "counters": cr["counters"],
            "sfxCues": cr["sfxCues"],
            "audioEnvelope": env,
        })
        print(f"[{cid}] Built {len(phrases)} caption phrases, dur={dur}s -> output/{cid}_highlight.srt")

    ts_out = (
        'import { HighlightClipConfig } from "../types";\n\n'
        "export const HIGHLIGHTS_DATA: HighlightClipConfig[] = "
        + json.dumps(configs, indent=2, ensure_ascii=False)
        + ";\n"
    )
    (SRC_DATA / "highlightsData.ts").write_text(ts_out, encoding="utf-8")
    print("Wrote src/data/highlightsData.ts")

if __name__ == "__main__":
    main()
