# Rebuild the dive

[Film overview](README.md) · [Original production bundle](https://github.com/ArigatoChan69/media-projects/releases/download/challenger-deep-v1.0/Production-Source.zip)

The release ZIP preserves the original film source and all five audio recordings. The Git checkout adds formatted code, locked Node dependencies and a checksum-verified restore command. These instructions use the Git checkout.

## Linux setup

Use Node 22, Python 3.13, a C++20 compiler, pkg-config, FFmpeg 7 with libx264, FFprobe, ImageMagick 6 and the development headers for Cairo, FreeType, libswscale and libavutil. The fonts are Inter Display Bold, Inter SemiBold and DejaVu Sans Mono at the Debian paths in [titles.h](src/titles.h). Anton is bundled with its [font license](assets/OFL.txt). Allow at least 1.5 GB of free working space after installing dependencies.

From the repository root, run the following.

```bash
cd the-deepest-point-on-earth
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
npm run setup
npm run render:test
```

Open the two-second motion test at `work/motion.mp4`. It runs without audio or a browser. The optional `node src/test.cjs` checks WebGL in a separate local Chromium session.

## Restore and render

```bash
npm run restore
npm run production
```

Restore downloads the original 65 MB production archive, verifies [its SHA-256 digest](SHA256SUMS), then installs only the four missing score files and missing narration. Existing recordings stay untouched. For an offline restore from a downloaded ZIP use `npm run restore -- /path/to/Production-Source.zip`. Once recordings and packages are installed, the master render runs locally.

The production command builds the meshes, mixes audio, renders the film, creates the trailer and thumbnail, then checks the master. Look in `output/` for the results. A fresh render replaces derived artwork and the render report in your working copy.

| Task | Command |
| --- | --- |
| Rebuild meshes and executable | `npm run assets` |
| Review twelve timecodes | `npm run preview` |
| Time four render widths after building assets | `npm run benchmark` |
| Mix the local voice and music | `npm run audio` |
| Resume the master | `npm run render:resume` |
| Render the trailer after the master | `npm run trailer` |
| Verify the master and regenerate the contact sheet | `npm run validate` |
| Render frame 7,920 after building assets | `work/master 7920 1 1` |

## Resume and revise

Two workers stream frames into five-second segments. The coordinator checks packet timing, dimensions and frame counts on resume. Animation depends on the absolute frame index. A partial segment can be rendered again without simulating the preceding shots.

When editing a scene, rebuild the assets and move affected segments out of `checkpoints/` before resuming. For instance, segment 26 spans 02:10 to 02:15. For a remix with unchanged caption timing, run `npm run audio` then `npm run render:resume`.

## Optional voice generation

The original voice is included in the release. To regenerate NOVA, start with an empty `work/tts` directory. The following commands download the quantized model and three voice styles, generate timed lines and replace the local voice and captions. Back up edits first. Timing can change, so render the affected picture again.

```bash
mkdir -p work/tts
(cd work/tts && bash ../../src/get-voice.sh)
python3 src/nova.py
python3 src/voice.py
npm run audio
```

The performance blends Kokoro heart, bella and sky. The script uses “We're approaching ten thousand meters” to match the depth indicator. Caption highlights use model timing with interpolation for joined words.

## Credits

Marzuki created the film. The musical cues were generated with Sound. The [Kokoro model and style data](https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX), [Earth texture from Three.js](https://threejs.org/examples/textures/planets/earth_atmos_2048.jpg) and [Anton](https://github.com/google/fonts/tree/main/ofl/anton) are credited separately. See the [science notes](output/Scientific-References.md) for research sources.
