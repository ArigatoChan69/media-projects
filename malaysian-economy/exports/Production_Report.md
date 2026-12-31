# Episode 02 • RM100 masih boleh beli apa?

Produced 31 December 2026. No upload or publication. The question connects national growth to a measurable household comparison without presuming that all Malaysians experienced a loss of purchasing power.

## Series continuity and changes

The original “20 Liter, Dua Harga” project was inspected and left intact. This independent project reuses the Inter Display Black and Bold artwork fonts, ExtraBold ASS style, #FFCF26 accent, #08171F dark base, #FFFDF5 type, #A5DEDB secondary series, thin progress rule, moving yellow emphasis, receipt and source conventions. The 72 caption groups follow 266 spoken words. The 85–105–100% entrance runs over 180 ms. Selected groups peak at 107%, and the caption band drops 18 px near paper and budget scenes. The subtitle timing code now handles minutes and utterances beyond 100 seconds.

The first episode used 27 shots in 56 seconds. This edition uses 46 over 110 seconds, with longer reading time for GDP, category bars, price history, the indexed basket, purchasing power, matched wages and the two household simulations. Price graphs rebuild progressively. Growth rates and levels have different axes. The moving five-person rank example and rent stress test are explicitly illustrative.

## Production architecture

The local Meta MMS Malay model was reused before visual timing was locked. Some takes were regenerated for pronunciation, and the trimmed speech was adjusted with FFmpeg atempo of about 1.0413. Model durations supply caption onsets. Synthetic consonants and pauses remain perceptible, particularly in “November” and “peratus”. The narration spells out numbers and uses everyday terms for output rather than pronouncing initialisms. The OPR and policy discussion stays in the research report. No external speaker signed off the performance.

HyperFrames 0.10.82 provides the primary browser clock. A persistent Chromium process seeks its 110-second GSAP timeline through the HyperFrames player. The hf-seek event redraws native Canvas graphics. Hyper Motion is the MIT component kit from breslavsky/hyper-motion. Its camera functions, circular wipes and swift curve were integrated directly. The unrelated npm name hypermotion was not installed. Three.js projects a rotating original token into Canvas, while the measured graphics stay flat. The images are moving crops of twelve generated editorial illustrations, neither news footage nor fully modelled physical locations. Soft lower-resolution backgrounds contrast with native-resolution chart labels. No Remotion, Blender or Rust pass was needed.

Four virtual CPU cores, 7.8 GiB memory and 5.3 GiB free disk at start. No exposed GPU device. The first preview used 360 × 640 output. The token benchmark captured 60 native frames in 2.41 seconds without video encoding, 3.14 seconds during concurrent work. The render path sends quality-0.965 JPEG frames in memory to FFmpeg, with 22 checkpoints of 300 frames. Clean AVC segments are re-encoded with libass for the captioned version. This introduces a second lossy pass. There is no temporal upsampling. The initial full render ran from 16:07:39 to 16:12:59 MYT, 320 seconds including checkpoint recovery at 65 seconds. Subsequent changes affected the opening segment only.

## Final checks

The initial scan caught one blank first frame. Explicit canvas initialisation and a seek before frame zero resolved it. Adjusted the position of the opening token for more title clearance. The final remux completed at 16:15:00 MYT. Both deliverables decoded through 6,600 frames, 110.000 seconds, exact 60/1 fps and evenly spaced presentation timestamps. MP4 faststart, High Profile H.264, 1080 × 1920 yuv420p. Video rates were 21.46 Mb/s with captions and 21.38 Mb/s clean. Both have stereo AAC at 48 kHz, approximately 256 kb/s, measured −13.6 LUFS integrated and −3.0 dBTP.

No detected black intervals or freezes in the corrected files at the configured thresholds. Adjacent frame hashes at 180 × 320 were all distinct. Reviewed representative frames across all 46 shots, the cover, the first frame and the full mix in overlapping listening windows. Verified ordered subtitle times and a maximum of two authored lines. This review used samples and full-stream automated scans, without a continuous real-time phone viewing or manual verification of each syllable. The visual limitations and noncommercial speech-model terms are listed in sources/Manifest.md.

See previews/qc.txt, previews/masters.sha256 and scripts/audit.py. The economic report distinguishes published growth rates from calculations using displayed levels. No commercial reuse clearance is implied.
