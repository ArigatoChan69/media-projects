# Opus 5.6 · Livestream highlights

[Portfolio](../README.md) · [Five highlights](../LIBRARY.md#livestream-highlights) · [All downloads](https://github.com/ArigatoChan69/media-projects/releases/tag/opus-56-highlights-v1.0)

Autonomous editorial production pipeline transforming the 111.7-minute YouTube livestream **Opus 5.6 Dumber or Dumb** (`farhanhelmycode`) into 5 polished, 1920×1080 60 FPS landscape short-form highlights using **Remotion**, **TypeScript**, **FFmpeg**, **faster-whisper-large-v3-turbo**, and **HyperFrames**.

## Project Architecture

```text
livestream-highlights/
├── source/               # Metadata, full audio, captions, padded 1080p60 source clips
├── analysis/             # Full transcript, 15 scored candidates, selected 5, Whisper word timings, envelopes
├── assets/audio/         # Original studio UI SFX (48kHz stereo WAV)
├── src/
│   ├── compositions/     # HighlightComposition.tsx
│   ├── components/       # EditorialHeadline, InformationCard, AnimatedQuote, AnimatedCounter,
│   │                     # SpeakerFocus, SmoothCamera, SceneTransition, GlassOverlay,
│   │                     # AudioReactiveAccent, EditorialDiagram
│   ├── captions/         # AnimatedCaption.tsx, KeywordHighlight.tsx
│   ├── animations/       # motion.ts (spring presets & easing)
│   ├── themes/           # designSystem.ts (controlled palette & typography)
│   └── data/             # highlightsData.ts (generated word-level kinetic captions & cues)
├── hyperframes/          # HyperFrames HTML motion-graphic editorial card source
├── scripts/              # End-to-end download, Whisper, audio, data-build, render & QA scripts
├── previews/             # Source framing captures & rendered QA inspection frames
├── output/               # Final 5 MP4 highlights, 5 SRT files, 5 PNG thumbnails
└── reports/              # Highlight selection report & FFprobe technical validation report
```

## Reproduction Instructions

```bash
# 1. Activate Python environment (yt-dlp, faster-whisper, opencv, scipy)
source /data/workspace/editing-tools/.venv/bin/activate

# 2. Download padded 1080p60 highlight segments
python3 livestream-highlights/scripts/download_clips.py

# 3. Run word-level Whisper alignment & framing analysis
python3 livestream-highlights/scripts/whisper_and_vision.py

# 4. Generate studio UI SFX, trim clips with broadcast audio (-15 LUFS, 48kHz), and build Remotion data
python3 livestream-highlights/scripts/generate_sfx.py
python3 livestream-highlights/scripts/process_clips_audio.py
python3 livestream-highlights/scripts/build_remotion_data.py

# 5. Typecheck and render all 5 1080p60 MP4 highlights + 5 PNG thumbnails
cd livestream-highlights && npm run typecheck
bash scripts/render_all.sh

# 6. Validate technical specifications with FFprobe & loudness analysis
cd .. && python3 livestream-highlights/scripts/validate_outputs.py
```
