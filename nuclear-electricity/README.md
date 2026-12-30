# The Journey of Electricity

[Portfolio](../README.md) · [25-second trailer](../LIBRARY.md#documentary) · [Download MP4](https://github.com/ArigatoChan69/media-projects/releases/download/nuclear-electricity-v1.0/Nuclear_Electricity_Trailer_1080p60.mp4)

**Available cut** · The release contains a 25-second trailer. The production notes below describe the full five-minute timeline.

### *Dari Sekecil Atom Hingga Menerangi Dunia*
**A Film by Marzuki**

A 5-minute (300 s, 18,000 frames, native 1920×1080 @ 60 FPS, Rec.709, H.264 High Profile, AAC 48 kHz 320 kbps stereo) cinematic 3D educational documentary production pipeline combining **Rust**, **Blender 4.3 (EEVEE Next + AgX)**, **FFmpeg**, **Malaysian Malay neural narration (`ms-MY-OsmanNeural`)**, and **kinetic ASS motion-graphics subtitles**.

---

## Architecture

- **Rust Production Controller (`src/`)**: Deterministic timeline validation (14 scenes = exact 18,000 frames), Catmull-Rom spline camera path generation (`glam`), hyperbolic catenary transmission conductor solver, multi-stage steam turbine & magnetic field line generators, 3-phase 50 Hz waveform & `P_loss = I²R` data synthesis, Blender orchestration, resumable render manifest (`renders/manifest.json`), FFmpeg encoding, and FFprobe verification.
- **Blender 4.3 Python Layer (`blender/`)**: Procedural PBR materials (`materials.py`), AgX color management & Malaysian sunrise/golden-hour/blue-hour lighting (`lighting.py`), flip-free TrackTo spline camera rigs (`camera_rig.py`), detailed bevelled 3D machinery & Malaysian architecture (`procedural_assets.py`), master 14-scene builder (`build_project.py`), and headless EEVEE Next renderer (`render_scene.py`).
- **Audio & Motion Graphics (`motion/`, `narration/`)**: Native Malaysian Malay narration (`ms-MY-OsmanNeural`), original synthesized 300 s cinematic industrial soundscape (50 Hz grid hum, steam & turbine sweeps, rhythmic pulse, ducked & normalized to `-14 LUFS / -1 dBTP`), vector SVG scientific diagrams (`motion/diagrams/`), and kinetic ASS + SRT subtitles (`output/subtitles/`).

---

## Reproducible Commands

Run all commands from inside `nuclear-electricity/`:

```bash
# 1. Inspect hardware, Blender, FFmpeg, Rust toolchain and render estimate
cargo run --release -- inspect

# 2. Generate deterministic manifests, camera paths, geometry data, and all 14 editable .blend scenes
cargo run --release -- build

# 3. Render 1920x1080 representative preview frames for all 14 scenes + contact sheet
cargo run --release -- preview

# 4. Generate Malaysian Malay narration, 300s soundscape, -14 LUFS master mix, SRT & kinetic ASS subtitles
cargo run --release -- composite

# 5. Render a single scene animation (e.g. Scene 06 - Synchronous Generator)
cargo run --release -- render --scene 06

# 6. Render all 14 scenes sequentially with automatic resume support
cargo run --release -- render --all --resume

# 7. Composite final subtitled + clean 1080p60 masters and verify with FFprobe
cargo run --release -- export
cargo run --release -- verify
```

### Rendering on a GPU Workstation
On a headless 4-core CPU (llvmpipe software OpenGL), 1080p60 EEVEE Next renders at ~1.6–2.5 s/frame (~8–12 hours for all 18,000 frames). Running `cargo run --release -- render --all --resume` on any machine with an OpenGL/Vulkan GPU (e.g., RTX 3060/4070) reduces total render time for all 18,000 frames to ~15–30 minutes without changing any source files.
