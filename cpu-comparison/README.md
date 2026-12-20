# Intel vs AMD · Beyond the Numbers

[Back to the video library](../README.md) · [Release](https://github.com/ArigatoChan69/media-projects/releases/tag/intel-vs-amd-v1.0) · [Checksums](SHA256SUMS)

[![Intel Core Ultra 5 225F vs AMD Ryzen 5 7500F](output/poster.jpg)](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Intel_vs_AMD_Marzuki_Final.mp4)

A 90-second comparison of CPU rendering, gaming, power specifications and the limits of the evidence on lifespan.

| Download | Contents |
|---|---|
| [Final MP4](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Intel_vs_AMD_Marzuki_Final.mp4) | 1920 × 1080 at 60 fps with stereo narration and music |
| [Preview MP4](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Intel_vs_AMD_Preview.mp4) | 960 × 540 at 30 fps |
| [Offline player](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Player.html) | Open the downloaded file in a browser for chapters and captions |
| [Complete delivery](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Intel_vs_AMD_Delivery.zip) | Film, player, editable project, artwork, sources and QA |
| [Editable project](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/cpu-comparison-project.zip) | Rebuild scripts, fonts, artwork, Blender passes and dry narration |
| [English captions](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Intel_vs_AMD_Captions.srt) | Timed SRT for upload |
| [Thumbnail](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Intel_vs_AMD_Thumbnail.png) | Full-resolution artwork |

[Benchmark data](data/Benchmark_Data.json) · [Sources](SOURCES.md) · [Narration](output/Intel_vs_AMD_Narration.txt) · [Validation](output/Validation.md) · [Contact sheet](https://github.com/ArigatoChan69/media-projects/releases/download/intel-vs-amd-v1.0/Contact_Sheet.jpg)

This folder contains the browsable source. Download and extract the editable project above for the production assets.

## Reproduce

From the root of a fresh source archive, run one command.

```bash
bash scripts/rebuild.sh
```

The build was tested on Debian with Python 3.13, venv, libegl1, libGL, FFmpeg and FFprobe 7.1.6 with libx264 and AAC. The first run needs network access for pinned Python wheels. Blender 4.3.2 is only required to regenerate the included house passes. No GPU or cloud service is required. Allow 2 GB of free space for dependencies, intermediate audio, segments and validation. Three concurrent workers encode five-second chunks with two x264 threads apiece. An interruption leaves all verified chunks reusable. For visual edits, move previews/cache aside or remove affected numbered MP4 chunks before rebuilding.

## Edit

* src/film.py owns the 60 Hz clock, boundaries, compositing bridges, thumbnail and export modes. Frame ranges use an exclusive endpoint. scenes/story.py contains the nine shots. components/studio.py and components/packages.py implement Skia geometry, type, glass, projections, surface textures and reflections. The film uses direct CPU rasterization and FFmpeg pipes to avoid live browser clocks and full-frame image sequences.
* blender/studio.py builds the house, roof modules, utility wall, inverter and landscaping. Run Blender in background mode with this script from the project root to replace the cached clay, finished and vector passes. The package meshes use layered planar projection. The night track uses procedural perspective geometry and an illustrated coupe. These are stylized visualizations.
* data/Benchmark_Data.json holds the measurements. Chart values and percentage labels derive from the same rows. Specification text, voice and summary copy are editorial and must be checked separately if changing processors.
* audio/score.py makes the 108 BPM music, effects and ducked mix, and writes timed captions and text. The 23 dry WAV phrases plus data/cues.json are sufficient for an offline rebuild after dependency setup. To change narration, edit audio/voice.py and move the changed WAV takes aside. Put kokoro-v1.0.int8.onnx and voices-v1.0.bin from the linked model release in audio and run .venv/bin/python audio/voice.py before rebuilding.
* bash scripts/draft.sh generates a time-compressed silent contact preview. scripts/validate.py checks presentation timestamps, decodes every frame and both streams, tests luma variation, measures AAC loudness and makes both frame sheets. The master uses Rec.709 conversion, CRF 17, 48 kHz stereo and fast start.

See [the evidence notes](SOURCES.md) for test conditions and limitations.
