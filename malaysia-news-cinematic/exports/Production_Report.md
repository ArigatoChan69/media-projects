# Production report • 20 liter, dua harga

31 December 2026, Malaysia. Ten candidates scored. The film compares unsubsidised RON95 and a fully eligible BUDI95 purchase under the schedule effective 31 December 2026 to 6 January 2027. See Research_and_Sources.md and sources/Manifest.md.

## Master files

Both edits run 56.000 seconds with 3,360 individually timed frames at 60 fps. Portrait 1080 × 1920, progressive AVC High, yuv420p, MP4 faststart. FFprobe measured 19.56 Mb/s captioned and 19.45 Mb/s clean. Both use the same stereo AAC-LC 48 kHz, approximately 257 kb/s. Clean preserves reporting graphics, illustration notices and credits. The SRT contains 35 phrases. Word timing and highlights are in the project.

## Workflow

Four AMD EPYC vCPUs, 7.8 GiB memory, about 8 GiB disk initially free, no exposed /dev/dri device. Used a browser-free CPU renderer. A reduced 360 × 640 storyboard and a native 60-frame rack benchmark preceded production. The latter took 1.90 seconds. First picture pass started 15:46:27 MYT. Initial two exports finished at 15:48:20 including checkpoint recovery. Revised files finished at 15:49:05. Wall time from first full render through corrections was 158 seconds including review intervals.

Six generated, labelled illustration panels provide camera crops. Three.js projects the 20 measures through a moving perspective camera. Canvas draws the surfaces, lighting, counters, charts and illustrative receipts. This is motion design with still-image backgrounds and a procedural 3D sequence. No on-location recordings, aerial footage or geographic route are implied. Typography, motion and temporal sampling are native resolution and rate. Source illustrations have lower spatial detail.

Local Malay MMS speech was synthesized before picture timing. The delivery has some audible synthetic cadence and compressed consonants, particularly in “subsidi”. No native-speaker sign-off. Word alignment uses VITS durations with trim and tempo compensation. Sound generated only the instrumental bed. Local synthesis supplied the narration and effects. The mix uses voice-dependent ducking and loudness processing. The local TTS checkpoint is CC BY-NC 4.0. Keep use noncommercial unless separately cleared or replaced.

## Checks and revisions

Listened through the complete mix in overlapping windows and inspected representative frames for all 27 shots, the cover and the timing data. Reduced the size of the measures, raised the receipt clear of captions and corrected segment timestamps after the initial mux. Reviewed the revised receipt frames. Checked the price arithmetic and rechecked the ministry release. FFmpeg measured −14.3 LUFS integrated and −3.8 dBTP. Full-stream scans and frame timing results are in previews. Review used frame samples and automated decoding, without real-time playback on a physical phone. No posting or social upload.

Both exports decoded through frame 3360. No irregular presentation timestamps, detected black intervals, freezes of 0.20 seconds or longer, or adjacent matching frame hashes at 180 × 320.
