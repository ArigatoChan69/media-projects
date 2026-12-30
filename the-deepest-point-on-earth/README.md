[Marzuki · Film & Motion](../README.md) &nbsp; / &nbsp; [Screening room](../LIBRARY.md) &nbsp; / &nbsp; [Release](https://github.com/ArigatoChan69/media-projects/releases/tag/challenger-deep-v1.0)

# The Deepest Point on Earth

*A journey into the unknown* &nbsp; · &nbsp; A film by Marzuki

[![Silent trailer showing ABYSS-01 descending through the sunlit ocean to the depths of the Mariana Trench](preview.webp)](https://github.com/ArigatoChan69/media-projects/releases/download/challenger-deep-v1.0/Trailer.mp4)

[**Full film** · 5:00](https://github.com/ArigatoChan69/media-projects/releases/download/challenger-deep-v1.0/The-Deepest-Point-On-Earth.mp4) &nbsp; · &nbsp; [**Trailer with sound** · 0:25](https://github.com/ArigatoChan69/media-projects/releases/download/challenger-deep-v1.0/Trailer.mp4) &nbsp; · &nbsp; [**English SRT**](output/English.srt) &nbsp; · &nbsp; [**Production ZIP** · 65 MB](https://github.com/ArigatoChan69/media-projects/releases/download/challenger-deep-v1.0/Production-Source.zip)

The fictional research submersible ABYSS-01 follows the fading sunlight from the western Pacific to Challenger Deep. Along the way, a hatchetfish hides with light, a foam cup shrinks under pressure and a tiny crustacean appears on the seafloor.

The dive compresses hours into minutes. The animal encounters and instruments are illustrative. [Science notes and references](output/Scientific-References.md) explain the measurements and approximations.

## Dive log

| Start | Chapter | Look for |
| --- | --- | --- |
| 00:00 | The Invitation | First light over the research ship |
| 00:25 | A World of Light | Silver fish and microscopic phytoplankton |
| 00:55 | The Twilight Zone | A hatchetfish matching the light from above |
| 01:25 | Goodbye, Sunlight | Three seconds of darkness and the first flashes |
| 01:55 | Something Is Watching | A reconstructed giant squid encounter |
| 02:25 | The Crushing Weight | Foam compression and a buckling container |
| 02:55 | Into the Abyss | Marine snow as a food source |
| 03:25 | The Underworld | How the Pacific Plate bends into the trench |
| 03:55 | Beyond Everest | The water that would remain above the summit |
| 04:20 | Challenger Deep | An amphipod in the sediment |
| 04:45 | The Final Perspective | A pullback from the seafloor to Earth |

## How it was made

[Three.js](src/models.mjs) generates the indexed meshes for the vehicle and creatures. A [C++ renderer](src/main.cpp) animates them at 60 frames per second on four CPU cores. It renders the scene at 960 × 540 and draws the [captions and scientific graphics](src/titles.h) at 1920 × 1080. The reflections and beams use raster effects.

NOVA is a synthesized English voice. The [mix](src/mix.py) combines her narration with four original instrumental cues, waves, machinery and sonar. English captions are already visible in the picture.

| Master | Verified result |
| --- | --- |
| Picture | H.264 · Rec.709 · 1920 × 1080 · 60 fps |
| Timeline | 33 shots · 18,000 decoded frames · 300 seconds |
| Sound | Stereo AAC · 48 kHz · −13.9 LUFS · −1.2 dBTP |
| Captions | 147 timed phrases with animated word emphasis |

[Build instructions](BUILD.md) · [Source](src/) · [Isolated narration](https://github.com/ArigatoChan69/media-projects/releases/download/challenger-deep-v1.0/Narration.wav) · [Render report](output/Render-Report.json) · [Checksums](SHA256SUMS)

[![Contact sheet of twelve scenes](output/Preview-Contact-Sheet.jpg)](output/Preview-Contact-Sheet.jpg)

[Full-resolution poster](output/Thumbnail.png) · [Production brief](production-brief.txt)
