# From Sunlight to Your Smartphone

[Portfolio](../README.md) · [Documentary](../LIBRARY.md#documentary) · [Project ZIP](https://github.com/ArigatoChan69/media-projects/releases/download/archive-2026-12-20/solar-energy-documentary-project.zip)

The project ZIP includes the media and working files referenced below. Paths in backticks refer to the extracted project.

**Daripada Cahaya Matahari ke Telefon Anda**  
The Invisible Journey of Solar Energy

Five minutes, eleven chapters and 43 shots. This is the native 1920 × 1080, 60 fps preview edition with synthetic Malaysian Malay narration. The UHD configuration is included for a future render.

## Watch

- [Captioned film](https://github.com/ArigatoChan69/media-projects/releases/download/archive-2026-12-20/Solar_Energy_Documentary_1080p60.mp4) with Bahasa Melayu subtitles permanently visible.
- [Clean film](https://github.com/ArigatoChan69/media-projects/releases/download/archive-2026-12-20/Solar_Energy_Documentary_1080p60_Clean.mp4) with the same sound and on-screen technical graphics.
- [QuickTime master](https://github.com/ArigatoChan69/media-projects/releases/download/archive-2026-12-20/Cahaya_1080p60.mov) with H.264 picture, PCM sound and two optional text tracks.
- [Bahasa Melayu](subtitles/malay.srt) and [English](subtitles/english.srt) sidecars for the clean file.
- Five thumbnail options (`renders/thumbnails/`) and contact sheet (`qa/thumbnails.jpg`).

## Edit

Extract the whole package before opening Cahaya_Edit.blend (`blender/Cahaya_Edit.blend`) in Blender 4.3. The Video Sequencer references the clean film using a relative path. Each shot is a trimmed movie strip. The mix plays by default. To remix, mute the mix and enable the narration, music and effects strips. These individual stems are pre-mastering sources. The editable cut uses the finished picture, with the animation itself controlled by the code below.

| Folder | Contents |
|---|---|
| `blender/scenes/` | 26 Cycles camera setups with the 3D geometry and materials |
| [blender/scripts](blender/scripts/) | Scene generation, edit assembly and media checks |
| `blender/plates/` | Native 1080p RGB and transparent component renders |
| [src](src/) | Rust layout, timing, waveform samples, chapter scheduling and validation |
| [data](data/) | Shared timeline, shot paths, plant layout, electrical data and voice timing |
| [motion](motion/) | HyperFrames title, Motion curves and C++ compositor |
| `audio/` | 58 speech takes, assembled voice, original score, effects and final mix |
| [production](production/) | Render, audio, subtitle, export and validation scripts |
| `qa/` | Frame and audio tests, manifests, render logs and visual samples |

See the [conformed storyboard](documentation/storyboard.md), original storyboard (`documentation/brief.txt`), [cue sheet](documentation/cue_sheet.csv), [technical sources](documentation/technical_references.md), [credits](documentation/credits.md) and [production report](documentation/production_report.md).

## Rebuild in Linux

Run from the project root. The supplied plates, title, voice and audio mix let you rebuild without contacting a speech provider or rendering Blender scenes. Use a fresh copy when modifying assets. The default temporary path is /var/tmp/sun. Do not run two copies sharing this cache at once.

The build uses Rust with Cargo, Node 22, FFmpeg 7 with libx264 and libass, FFprobe, a C++17 compiler, Cairo development files, libswscale and libavutil development files, ImageMagick, Inter and DejaVu fonts. The machine used Python 3.13 for production and a separate Python 3.11 environment for Blender. With uv installed, the following sets up the source build.

```bash
mkdir -p /var/tmp/sun
uv venv /var/tmp/sun/venv --python 3.13
uv pip install --python /var/tmp/sun/venv/bin/python -r requirements.txt
npm ci --ignore-scripts
bash production/rebuild.sh
```

The Rust executable checks completed MP4 chapter checkpoints for expected rate and frame count. Changes to code or source data do not invalidate old checkpoints automatically. To replace selected chapters after recompiling, run the following with the relevant chapter numbers. The pickup script uses one-based chapter numbers without leading zeroes.

```bash
export PATH=/var/tmp/sun/venv/bin:$PATH CARGO_TARGET_DIR=/var/tmp/sun/target
cargo run --locked
node motion/curves.mjs
bash production/build.sh
bash production/pickup.sh 1 11
bash production/preview.sh
bash production/export.sh
bash production/thumbs.sh
bash production/qc.sh
```

- Source language text is in data/voice.txt. Changing a line requires replacing its matching numbered MP3 before regenerating the timing table with production/voice.py. That script uses the online speech service only for missing takes. Rebuild timing with Cargo, then run production/sound.py, production/mix.sh and production/captions.py. Review the phrase split hints if the script changes.
- The supplied motion/intro.mov contains 240 transparent frames. To rebuild the HTML composition, use production/title.sh with Chromium available. GSAP is copied from the installed package for capture.
- To regenerate the 3D sources use a Python 3.11 environment with bpy 4.3.0 and NumPy 1.26.4. The default executable is /var/tmp/sun/b/bin/python. The BPY variable can override this for the plate generator. Run production/rebuild-plates.sh after moving any plates you want regenerated to a backup location. Run blender/scripts/edit.py and blender/scripts/validate.py with the Blender Python environment after exporting the clean movie.
- [UHD settings](data/production.json) and [the UHD render entry point](production/uhd.sh) are untested. Use only in a separate working copy after the normal setup and title extraction. The UHD script regenerates the plates at 3840 × 2160 with 64 samples, reuses the title asset and replaces working plates and scene files in that copy. It is computationally expensive. The included QA assertions target the 1080p edition.
- To check the supplied media without rebuilding, run `sha256sum -c qa/sha256.txt`. Re-encoding with different libraries or fonts can change checksums.
