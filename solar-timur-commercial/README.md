# Solar Timur — Let The Sun Pay Your Bills

[Portfolio](../README.md) · [Commercials](../LIBRARY.md#solar-timur) · [Project ZIP](https://github.com/ArigatoChan69/media-projects/releases/download/archive-2026-12-20/solar-timur-commercial-project.zip)

The project ZIP includes the media and working files referenced below. Paths in backticks refer to the extracted project.

An editable Malaysian residential solar commercial. The nine scenes run for 45 seconds at 60 fps. All headline, interface and qualification text is set in the picture. The soundtrack is instrumental.

## Working files

| File | Purpose |
| --- | --- |
| `src/index.tsx` | Remotion compositions Wide, Vertical, Logo, Alpha and Thumbnail |
| `src/config/timeline.json` | Frame boundaries, bills in sen, rolling stops, load and PV in hundredths of a kW |
| `src/config/film.ts` | Colours, type sizes, copy, website, phone number, number format and savings calculations |
| `src/components` | Layout, frame-sampled Motion curves and spring, word masks, cursor, sun and moving power line |
| `src/scenes/Bills.tsx` | Opening, editable bill and staggered six-month chart |
| `src/three/House.tsx` | Orthographic camera transforms, roof, modules, custom materials, palms, walls, fittings and appliances |
| `src/scenes/Solar.tsx` | Chart transformation, orbit, sunlight transitions and cutaway power paths |
| `src/scenes/Brand.tsx` | Masks over the original logo, independent reveal, close and contacts |
| `src/scenes/Dashboard.tsx` and `hyperframes/index.html` | React cards and toggle, HyperFrames SVG graph driven by a paused GSAP timeline |
| `src/scenes/Savings.tsx` and `Services.tsx` | Rolling digits, comparison, monthly and annual cards, custom service illustrations |
| `scripts/score.py` and `mix.py` | Seeded instrumental score, effect placements and two-pass FFmpeg master |
| `scripts/render.mjs` and `deliver.sh` | Browser, native rendering, stream encoders, mux and HD scaling |
| `quality-control` | Review sheets, audio cue list, metadata, measurements and review report |
| `research` | Asset provenance, reference study, claim checks and licensing |

The supplied chart frames and sound files let you inspect scenes directly. The full build regenerates them. The included music and effects WAVs are editing stems. The master also uses nonlinear mixing and loudness processing, so a dry sum of the stems will sound different.

## Set up

Tested on Debian 13 x86-64 with Node 22.23.3, npm 10.9.9, Python 3.13.5, NumPy 2.5.5 and FFmpeg/FFprobe 7.1.6. FFmpeg needs libx264, prores_ks, AAC, loudnorm and drawtext. Review sheets use DejaVu Sans from the standard Debian path. Allow several GB of free working space for dependencies, browser, caches and encodes. Initial setup downloads packages and the browser. The renderer used four virtual cores, about 8 GiB RAM, swap and software WebGL.

From the unpacked directory run the following commands.

```bash
npm ci --ignore-scripts --legacy-peer-deps --no-audit --no-fund
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
npx --no-install remotion browser ensure
npm run typecheck
```

The npm lock pins the production and authoring packages. The skills lock records upstream design references. Agent skills are optional during editing and rendering. Review software and asset terms (`research/licensing.md`) for your organisation.

## Preview and render

```bash
node scripts/render.mjs proof Wide 120,350,552,665,835,1283,1638,1950,2319,2620
node scripts/render.mjs proof Vertical 150,650,1283,1602,2055,2319,2620
WORKERS=2 node scripts/render.mjs draft Wide 3
WORKERS=2 npm run render
```

Proof PNGs go to `previews`. The draft makes a silent per-scene MP4. Full renders go to `deliverables`. For visual edits, Remotion Studio can open `src/index.tsx` with `assets` as its public directory via `npm run studio`. Run that command only on a private development machine. The build itself uses a headless browser and requires no preview server left running.

The Wide composition renders at 3840 × 2160 with a 2× device pixel ratio for the 3D layer. The HD file is a Lanczos reduction. The Vertical composition has separate 1080 × 1920 layouts and framing. Each portrait or landscape pass writes high-quality JPEG 97 frames for one segment, encodes them once to H.264 High CRF 14, then frees those frames. The transparent reveal uses PNGs and ProRes 4444. The master clock is Remotion's frame number. Audio starts at frame zero and is muxed once after joining the scenes. The stereo AAC encoder was tuned to measured 320 kb/s on this mix. Re-measure when changing music.

## Edit and resume

| Scene | Frames inclusive | Sequence |
| --- | --- | --- |
| 1 | 0–239 | Three monthly bills |
| 2 | 240–479 | Cost, chart and click |
| 3 | 480–719 | Graph becomes rooftop modules |
| 4 | 720–959 | Brand reveal |
| 5 | 960–1379 | DC, inverter, AC, home and grid |
| 6 | 1380–1739 | Simulated power and switch |
| 7 | 1740–2099 | Bill reduction and annual illustration |
| 8 | 2100–2399 | Four service cards |
| 9 | 2400–2699 | Tagline, website and WhatsApp |

Completed numbered segments are checkpoints. Rerunning the build reuses them. Set `FORCE=1` for a full visual rebuild after edits. An interrupted encode leaves a temporary file separate from its finished segment. To regenerate the two dashboard and savings scenes in both layouts after a targeted edit, use the following commands in an already rendered project.

```bash
npm run graph
FORCE=1 WORKERS=2 bash scripts/queue.sh 6,7
bash scripts/deliver.sh
bash scripts/poster.sh
python3 scripts/qc.py deliverables/*.mp4 deliverables/*.mov deliverables/*.wav deliverables/*.png deliverables/Stills/*.png
python3 scripts/sheets.py deliverables/*4K*.mp4 deliverables/*Vertical*.mp4
python3 scripts/audit.py
```

Changing the March bill also affects scenes 1–3. The original price and simulated new price determine both saving figures in integer sen. The supplied roll is laid out for three whole-number digits and two cents digits. Recompose the price field for wider or shorter values and choose appropriate intermediate stops. The dashboard derives grid import and the percentage from the load and solar values. Regenerate the HyperFrames graph after changing them. The model assumes a positive load and solar no greater than that load.

Timing is authored at 60 fps. Retiming a cut requires adjusting the associated scene animation anchors, cue frames and validation constants. At 48 kHz each frame covers 800 samples. A 120 BPM quarter note spans 30 frames. Check edited work at delivery size and on the intended platform. The original QC report (`quality-control/REPORT.md`) applies to the supplied exports only.
