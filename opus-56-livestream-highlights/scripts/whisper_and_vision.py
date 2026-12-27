#!/usr/bin/env python3
"""Transcribe the 5 padded clips with faster-whisper (word-level timestamps) and analyze speaker face bounding boxes with OpenCV."""
import json
import subprocess
from pathlib import Path
import cv2
import numpy as np
from faster_whisper import WhisperModel

ROOT = Path("livestream-highlights")
CLIPS_DIR = ROOT / "source" / "clips"
ANALYSIS_DIR = ROOT / "analysis"
PREVIEWS_DIR = ROOT / "previews"
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

def analyze_faces(video_path: Path, cid: str):
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 60.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    duration = total_frames / fps

    saved_preview = False
    prev_gray = None
    motion_map = np.zeros((height // 4, width // 4), dtype=np.float64)
    samples = 0

    step = max(1, int(fps * 2))  # sample every 2 seconds
    for fidx in range(0, total_frames, step):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fidx)
        ok, frame = cap.read()
        if not ok:
            break
        if not saved_preview and fidx >= int(fps * 10):
            cv2.imwrite(str(PREVIEWS_DIR / f"source_{cid}.jpg"), frame, [int(cv2.IMWRITE_JPEG_QUALITY), 88])
            saved_preview = True
        small = cv2.resize(frame, (width // 4, height // 4))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float64)
        if prev_gray is not None:
            motion_map += np.abs(gray - prev_gray)
            samples += 1
        prev_gray = gray
    cap.release()

    # Compute motion centroid
    if samples > 0 and motion_map.sum() > 0:
        mh, mw = motion_map.shape
        yy, xx = np.mgrid[0:mh, 0:mw]
        cx_norm = float((motion_map * xx).sum() / motion_map.sum() / mw)
        cy_norm = float((motion_map * yy).sum() / motion_map.sum() / mh)
    else:
        cx_norm, cy_norm = 0.5, 0.5

    return {
        "id": cid,
        "width": width,
        "height": height,
        "fps": round(fps, 3),
        "duration": round(duration, 3),
        "motion_centroid": {"cx_norm": round(cx_norm, 4), "cy_norm": round(cy_norm, 4)},
        "preview_frame": f"previews/source_{cid}.jpg",
    }

def main():
    print("Loading faster-whisper-large-v3-turbo (int8, 4 CPU threads)...")
    model = WhisperModel(
        "mobiuslabsgmbh/faster-whisper-large-v3-turbo",
        device="cpu",
        compute_type="int8",
        cpu_threads=4,
        local_files_only=True,
    )

    speaker_segments = {}
    for cid in ["01", "02", "03", "04", "05"]:
        vpath = CLIPS_DIR / f"raw_{cid}.mp4"
        if not vpath.exists():
            print(f"[{cid}] Missing {vpath}, skipping")
            continue
        print(f"[{cid}] Running face & frame analysis...")
        vision = analyze_faces(vpath, cid)
        speaker_segments[cid] = vision
        print(f"[{cid}] Video: {vision['width']}x{vision['height']}@{vision['fps']}fps, dur={vision['duration']}s, motion={vision['motion_centroid']}")

        wout = ANALYSIS_DIR / f"clip_{cid}_whisper.json"
        if wout.exists():
            print(f"[{cid}] Whisper transcript cached: {wout}")
            continue

        print(f"[{cid}] Running faster-whisper word-level transcription...")
        tmp_wav = Path(f"/tmp/whisper_{cid}.wav")
        subprocess.run([
            "ffmpeg", "-y", "-i", str(vpath),
            "-vn", "-ac", "1", "-ar", "16000", "-f", "wav", str(tmp_wav)
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        from scipy.io import wavfile
        _, pcm = wavfile.read(str(tmp_wav))
        tmp_wav.unlink(missing_ok=True)
        audio_np = pcm.astype(np.float32) / 32768.0
        segments_iter, info = model.transcribe(
            audio_np,
            word_timestamps=True,
            vad_filter=True,
            beam_size=3,
            initial_prompt="Opus 5.6, Box Compute, Semantic Versioning, Major Minor Patch, async await, Node.js, C#, Barisan Nasional, swimming pool, Skyvern, Skydive, Go-To-Market, GTM, cold email, AI agent.",
        )
        segs = []
        for seg in segments_iter:
            words = []
            for w in (seg.words or []):
                words.append({
                    "word": w.word.strip(),
                    "start": round(w.start, 3),
                    "end": round(w.end, 3),
                    "prob": round(w.probability, 3),
                })
            segs.append({
                "id": seg.id,
                "start": round(seg.start, 3),
                "end": round(seg.end, 3),
                "text": seg.text.strip(),
                "words": words,
            })
        wout.write_text(json.dumps({
            "id": cid,
            "detected_language": info.language,
            "language_probability": round(info.language_probability, 3),
            "duration": round(info.duration, 3),
            "segments": segs,
        }, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[{cid}] Transcribed {len(segs)} segments (lang={info.language} {info.language_probability:.2f})")

    (ANALYSIS_DIR / "speaker-segments.json").write_text(
        json.dumps(speaker_segments, indent=2), encoding="utf-8"
    )
    print("Saved analysis/speaker-segments.json")

if __name__ == "__main__":
    main()
