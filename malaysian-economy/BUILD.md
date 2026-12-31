# RM100 masih boleh beli apa?

An independent 110-second second episode in the “20 Liter, Dua Harga” series. Original RON95 materials are unchanged. Start with the reports in exports. The master MP4 files are distributed separately.

## Run on Linux

Use Node 22, Chromium at /usr/bin/chromium, Python 3.13 and FFmpeg with libx264, libass and ebur128. Run commands from the project root. Install the Inter Display fonts locally if the machine lacks them. Font files are also supplied to libass and the browser.

```bash
npm ci --ignore-scripts
python3 -m venv .venv
source .venv/bin/activate
pip install numpy==2.6.0 scipy==1.18.1 pillow==13.0.0
mkdir -p checkpoints/caps previews exports
python scripts/data.py
python scripts/audit.py
python scripts/captions.py
bash scripts/audio.sh
node scripts/capture.mjs test
bash scripts/export.sh
python scripts/qc.py
```

The saved WAV, word timeline, source extracts and illustration sheets allow an ordinary rebuild without voice synthesis, web research, or new generation. To record edited text install torch 2.16.0+cpu from the PyTorch CPU index and transformers 4.53.3, then run bash scripts/speech.sh in the active environment. The optional requirements file captures the original Python environment. Use the local model in models/zlm for noncommercial work. The eager-mode compatibility assignment in speak.py is specific to the Torch version. The letter v is approximated in the pronunciation input to fit the checkpoint alphabet. The text file retains normal spelling.

## Edit

- narration/lines.txt holds one local take per line. A vertical bar starts a new caption. Check duration and re-time the visual cuts after any new speech pass. scripts/align.py targets 110 seconds and writes the SRT. scripts/captions.py builds the animated ASS.
- timeline/edit.json is the master cut list in seconds. It controls the HyperFrames canvas sequence and foley cues. timeline/data.json holds chart inputs from scripts/data.py. Update reporting, on-screen reference periods, narration, simulation constants and cover together when changing observations.
- index.html is a local HyperFrames composition. scripts/capture.mjs drives the browser runtime and captures its canvas. scenes/film.mjs contains the shot treatments and graphics, scenes/token.mjs the perspective token, and scenes/hm the licensed motion functions. Assets a and b each form a 3 × 2 photographic sheet. Top row then bottom row, zero based.
- scripts/render.sh retries interrupted captures and skips finished files. For changes move affected numbered segments and their matching caps files out of checkpoints. Each filename is a starting frame, for example 0300.mp4 starts at five seconds. For subtitle-only edits invalidate caps alone. Run export.sh again. The production run overlapped capture and caption encoding via the stream argument. Normal rebuilding can run the two passes in sequence.
- The archive contains sources, audio stems, model, research extracts, thumbnail, diagnostics and documentation. Dependencies, temporary video caches and private audio continuation state are excluded. See sources/Manifest.md.
