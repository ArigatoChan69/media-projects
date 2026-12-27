#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(pwd)/livestream-highlights"
REPO_DIR="/tmp/media-projects"
ASSETS_DIR="/tmp/gh-release-assets"
TAG="opus-56-highlights-v1.0"

rm -rf "$REPO_DIR" "$ASSETS_DIR"
mkdir -p "$ASSETS_DIR"

echo "=== 1. Generating compact 720p (<9 MB) preview MP4s for easy GitHub web upload ==="
for id in 01 02 03 04 05; do
  cp "$ROOT_DIR/output/${id}_highlight.mp4" "$ASSETS_DIR/"
  cp "$ROOT_DIR/output/${id}_highlight.srt" "$ASSETS_DIR/"
  cp "$ROOT_DIR/output/${id}_thumbnail.png" "$ASSETS_DIR/"
  ffmpeg -y -i "$ROOT_DIR/output/${id}_highlight.mp4" \
    -vf "scale=1280:720:flags=lanczos" -r 30 \
    -c:v libx264 -crf 24 -preset veryfast -pix_fmt yuv420p \
    -c:a aac -b:a 128k -ar 48000 -movflags +faststart \
    "$ASSETS_DIR/${id}_highlight_720p.mp4" >/dev/null 2>&1
done
ls -lh "$ASSETS_DIR"

echo "=== 2. Cloning ArigatoChan69/media-projects ==="
gh repo clone ArigatoChan69/media-projects "$REPO_DIR" -- --depth 1

echo "=== 3. Copying production files, thumbnails, SRTs, and reports ==="
DEST="$REPO_DIR/opus-56-livestream-highlights"
mkdir -p "$DEST/output" "$DEST/analysis" "$DEST/reports"
cp -r "$ROOT_DIR/src" "$DEST/"
cp -r "$ROOT_DIR/hyperframes" "$DEST/"
cp -r "$ROOT_DIR/scripts" "$DEST/"
cp "$ROOT_DIR/package.json" "$ROOT_DIR/tsconfig.json" "$ROOT_DIR/remotion.config.ts" "$ROOT_DIR/README.md" "$DEST/"
cp "$ROOT_DIR/analysis/highlight-candidates.json" "$ROOT_DIR/analysis/selected-highlights.json" "$ROOT_DIR/analysis/speaker-segments.json" "$DEST/analysis/"
cp "$ROOT_DIR/reports/highlight-selection-report.md" "$ROOT_DIR/reports/technical-validation-report.md" "$ROOT_DIR/reports/validation-metrics.json" "$DEST/reports/"
cp "$ROOT_DIR/output/"*_thumbnail.png "$ROOT_DIR/output/"*_highlight.srt "$DEST/output/"

echo "=== 4. Updating README.md with Livestream Highlights section ==="
python3 - <<'PY'
from pathlib import Path

readme = Path("/tmp/media-projects/README.md")
text = readme.read_text(encoding="utf-8")

section = """
## Livestream Highlights

### Farhan Helmy · Opus 5.6 Dumber or Dumb · 5 Highlights (1080p60)

Five short-form landscape highlights (1920×1080, 60 FPS, H.264, AAC 48 kHz, -15 LUFS) edited in Remotion + TypeScript + FFmpeg with word-level Malay-English kinetic subtitles and Apple-keynote SaaS motion graphics.

| # | Highlight | Duration | 1080p60 Original | 720p Preview (<9 MB) | Subtitles |
|---|-----------|----------|------------------|----------------------|-----------|
| 01 | **Kenapa Vibe Coding Selalu Rosak? Belajar Semantic Versioning Dulu** | 0:48 | [01_highlight.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/01_highlight.mp4) | [01_highlight_720p.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/01_highlight_720p.mp4) | [SRT](opus-56-livestream-highlights/output/01_highlight.srt) |
| 02 | **Kat YouTube Pandai Explain Async/Await, Time Interview Sangkut** | 0:57 | [02_highlight.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/02_highlight.mp4) | [02_highlight_720p.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/02_highlight_720p.mp4) | [SRT](opus-56-livestream-highlights/output/02_highlight.srt) |
| 03 | **Rage-Prompting AI Video Editor: "Is This a Swimming Pool, Bro?!"** | 0:40 | [03_highlight.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/03_highlight.mp4) | [03_highlight_720p.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/03_highlight_720p.mp4) | [SRT](opus-56-livestream-highlights/output/03_highlight.srt) |
| 04 | **Screenshot vs Real-Time Screen Stream: Cara AI Kawal Komputer** | 1:00 | [04_highlight.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/04_highlight.mp4) | [04_highlight_720p.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/04_highlight_720p.mp4) | [SRT](opus-56-livestream-highlights/output/04_highlight.srt) |
| 05 | **Go-To-Market Zaman AI: Multi-Channel Tapi Jangan Spam** | 0:58 | [05_highlight.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/05_highlight.mp4) | [05_highlight_720p.mp4](https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/05_highlight_720p.mp4) | [SRT](opus-56-livestream-highlights/output/05_highlight.srt) |

[![Highlight 02 Thumbnail](opus-56-livestream-highlights/output/02_thumbnail.png)](https://github.com/ArigatoChan69/media-projects/releases/tag/opus-56-highlights-v1.0)

[Browse production files](opus-56-livestream-highlights/) &nbsp; · &nbsp; [Highlight Selection Report](opus-56-livestream-highlights/reports/highlight-selection-report.md) &nbsp; · &nbsp; [Technical QA Report](opus-56-livestream-highlights/reports/technical-validation-report.md) &nbsp; · &nbsp; [Release downloads](https://github.com/ArigatoChan69/media-projects/releases/tag/opus-56-highlights-v1.0)
"""

if "## Livestream Highlights" not in text:
    # Add nav link at top if present
    text = text.replace("[Music Video](#music-video)", "[Livestream Highlights](#livestream-highlights) &nbsp; / &nbsp; [Music Video](#music-video)", 1)
    # Insert right before ## Music Video
    if "## Music Video" in text:
        text = text.replace("## Music Video", section.lstrip() + "\n## Music Video", 1)
    else:
        text = text.rstrip() + "\n\n" + section.lstrip()
    readme.write_text(text, encoding="utf-8")
    print("Updated README.md")
else:
    print("README.md already has Livestream Highlights section")
PY

echo "=== 5. Committing and pushing to main ==="
cd "$REPO_DIR"
git config user.name "ArigatoChan69"
git config user.email "ArigatoChan69@users.noreply.github.com"
git add opus-56-livestream-highlights README.md
git commit -m "Add Opus 5.6 Livestream Highlights (5 x 1080p60 Remotion edits, SRTs, thumbnails, reports)"
git push origin main

echo "=== 6. Creating GitHub Release $TAG with all MP4s, SRTs, and thumbnails ==="
gh release delete "$TAG" -R ArigatoChan69/media-projects -y 2>/dev/null || true
gh release create "$TAG" "$ASSETS_DIR"/* \
  -R ArigatoChan69/media-projects \
  --title "Opus 5.6 Livestream Highlights · 5 × 1080p60" \
  --notes "Five short-form 1920×1080 60 FPS highlights from Farhan Helmy's *Opus 5.6 Dumber or Dumb* livestream. Includes full-quality 1080p60 MP4s, compact <9 MB 720p preview MP4s (ready for GitHub inline video drag-and-drop), word-level Malay-English SRTs, and 1080p PNG thumbnails."

echo "=== 7. Posting to Screening Room Issue #1 ==="
gh issue comment 1 -R ArigatoChan69/media-projects --body "### Farhan Helmy · Opus 5.6 Livestream Highlights · 5 × 1080p60

Five polished landscape highlights (1920×1080, 60 FPS, H.264, AAC 48 kHz, -15 LUFS) with word-level Malay-English kinetic subtitles and SaaS motion graphics.

- **01 — Semantic Versioning & Vibe Coding (0:48):** https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/01_highlight.mp4
- **02 — Async/Await Explained: YouTube vs Interview (0:57):** https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/02_highlight.mp4
- **03 — Rage-Prompting AI: Swimming Pool? (0:40):** https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/03_highlight.mp4
- **04 — Screenshot vs Real-Time Screen Stream V2 (1:00):** https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/04_highlight.mp4
- **05 — Go-To-Market in the AI Era: Stay Human (0:58):** https://github.com/ArigatoChan69/media-projects/releases/download/opus-56-highlights-v1.0/05_highlight.mp4
- **All Release Assets (1080p60 + 720p previews + SRTs + Thumbnails):** https://github.com/ArigatoChan69/media-projects/releases/tag/opus-56-highlights-v1.0"

echo "=== DONE! ==="
