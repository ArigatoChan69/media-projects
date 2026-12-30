# Marzuki TikTok Studio

[Portfolio](../README.md) · [Five shorts](../LIBRARY.md#shorts) · [Project ZIP](https://github.com/ArigatoChan69/media-projects/releases/download/archive-2026-12-20/marzuki-tiktok-studio-project.zip)

The project ZIP includes the media and working files referenced below. Paths in backticks refer to the extracted project.

The five final films are in `output/videos`. Their Malay subtitles are burned in. Use the matching SRT files (`output/subtitles`) as sidecars or transcripts. Enabling them over the finished picture would duplicate the captions. The PNG covers (`output/thumbnails`) and Malay post copy (`output/metadata`) use the same filename stems.

Start with the production report (`reports/production_report.md`) and listening notes (`reports/listening_notes.md`). The interview has been edited for length. Review permission to republish and listen to the highlighted language before posting. Nothing in this project uploads or publishes a video.

## Rebuild in the prepared workspace

Use Bash from the project root. The source, local dependencies, transcript, tracks and cache are retained there.

```bash
./scripts/regenerate.sh
```

For one changed film, use `./scripts/regenerate.sh 3` when the other four exports and their validation reports are present. The script rebuilds the edit list and all SRTs, then renders only the numbers supplied. Run all five after a global change. It checks and packages the complete set, including covers and listening excerpts. It does not rewrite the editorial review notes, archive or previous speech hypotheses. Refresh these after any revision.

## Rebuild after extracting the archive

The ZIP contains the final set and editable production files. It omits source and reference videos, installed dependencies, model weights for speech recognition, and regenerable caches including the score stems. Use the same 1920 × 1080 VP9, 30000/1001 fps interview and Opus track for identical cut positions. Restore the authorised MKV at `source/livestream/livestream.mkv`. If public access and your permission allow, the acquisition command below retrieves it. If you have already restored it, skip acquisition.

Use Python 3.13, uv, Node.js 22 with npm, FFmpeg and ffprobe with libx264 and AAC, and Chromium. Set CHROMIUM for a browser outside /usr/bin/chromium. No CUDA device or cloud account is required.

```bash
uv venv --python 3.13 .venv
source .venv/bin/activate
uv pip install -r requirements.lock
npm ci --ignore-scripts --no-audit --no-fund
python scripts/acquire_media.py livestream
./scripts/regenerate.sh
```

## Editing and analysis

- Set ranges, ranking and post text in [analyse_candidates.py](scripts/analyse_candidates.py). Ranges are ordered. The out frame is excluded. The stored frame numbers take precedence over rounded time displays.
- dialogue.txt (`scripts/dialogue.txt`) uses source seconds, a slash for a line break and paired stars for emphasis with its onset appended. Put intentional gaps in the stops map in [build_captions.py](scripts/build_captions.py). Keep emphasis inside the phrase.
- [overlays.mjs](scripts/overlays.mjs) uses HyperFrames and GSAP in local Chromium. It emits HTML and transparent states. Each composition contains only the text layer. [render.py](scripts/render.py) applies its camera map and composites onto the source pixels. [process_audio.py](scripts/process_audio.py) writes the programmed score stems and final mix.
- Change the cover frame numbers in [package.py](scripts/package.py) if the edits move. Check the thumbnail options and the cue sheets in previews before replacing the delivery ZIP.
- The original analysis is preserved. To repeat it, obtain the reference media and the Malay JSON3 track with the acquisition script. The local transcription passes may fetch model files the first time. Each stage caches its work. Move stale checkpoints aside if replacing the media. The settings are tuned to this interview.
- See `.agents/skills` for the seven local guides. To recheck the whole set with an activated environment use the following commands. The last recognition pass is optional for regeneration.

```bash
python scripts/validate.py
python scripts/playback_check.py
python scripts/verify_output.py
```

For a new analysis run from the extracted project, use the commands below before rebuilding. The included transcripts are sufficient if the website no longer returns captions. Review the existing shot maps and track JSON before changing the source.

```bash
mkdir -p cache previews
python scripts/acquire_media.py
python scripts/reference.py
python scripts/survey.py
python scripts/sampling.py
python scripts/transcribe.py
python scripts/verify_speech.py
python scripts/spotcheck.py
python scripts/analyse_candidates.py
python scripts/track_faces.py
python scripts/track_faces.py --report
python scripts/rough.py
```

Quality results (`reports/quality_control.json`) include hashes and frame indices. The asset ledger (`reports/asset_ledger.csv`) records the sources and usage of external and original assets. A successful decode cannot certify wording, rights or subjective sound balance.
