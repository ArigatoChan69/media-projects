# 20 liter, dua harga

A 56-second vertical Malay news explainer for the week beginning 31 December 2026. Read sources/Manifest.md before any reuse. The local speech model carries a noncommercial licence.

## Edit

The 27 shot boundaries in timeline/edit.json feed the camera and effects. The clip switch in scripts/render.mjs contains all graphic copy and pricing. scenes/volume.mjs handles the projected 3D arrangement. Replace the 3 by 2 illustration sheet in assets/film.png with a matching 1254 px square. Inter fonts are bundled. narration/lines.txt uses one local take per line with vertical bars separating captions. scripts/align.py converts per-character durations to words, SRT and PCM, then scripts/captions.py generates the animated ASS. scripts/mix.py sets the balance, synthesis and ducking. The score is an editable stereo stem.

## Rebuild

Use Linux, Node 22, FFmpeg with libass and libx264, Python 3.13. Run from this directory.

```bash
npm ci
python3 -m venv .venv
source .venv/bin/activate
pip install numpy==2.6.0 scipy==1.18.1 pillow==13.0.0
bash scripts/rebuild.sh
```

To regenerate the voice from text, also install torch 2.16.0+cpu from the PyTorch CPU index and transformers 4.53.3, then run bash scripts/rebuild.sh speech. The checkpoint and tokenizer are local. The script uses eager execution for compatibility with this Torch release. Recheck word boundaries, cut times, price copy, cover and script after changes. Source stems are preserved so ordinary edits require no speech generation.

The encoder skips completed segments. Move outdated numbered MP4s from checkpoints and their counterparts in checkpoints/caps before rebuilding changed pictures. For subtitle changes invalidate only caps. Keep completed files to resume after interruption. The archive omits generated video caches, installed packages and private Sound continuation data. The companion MP4s are delivered separately.
