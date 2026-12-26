"""Generates Malaysian Malay voiceover (edge-tts ms-MY-OsmanNeural), original procedural 300s soundscape,
ducked -14 LUFS master mix, SRT subtitles, and kinetic ASS subtitles + motion-graphics overlays."""
import argparse
import json
import math
import os
import subprocess
import wave
import numpy as np


VOICE = "ms-MY-OsmanNeural"
SAMPLE_RATE = 48000
DURATION_SEC = 300.0


def fmt_srt_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        s += 1
        ms -= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        s += 1
        cs -= 100
    return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"


def probe_duration(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    ).strip()
    return float(out)


def generate_scene_tts(scene: dict, vo_dir: str) -> tuple[str, float]:
    sid = scene["id"]
    text = scene["narration_ms"]
    mp3_path = os.path.join(vo_dir, f"scene_{sid:02d}.mp3")
    wav_path = os.path.join(vo_dir, f"scene_{sid:02d}.wav")
    max_dur = (scene["end_sec"] - scene["start_sec"]) - 1.2
    if sid == 8:
        # Scene 08 requires ~3 seconds of uninterrupted cinematic landscape breathing room
        max_dur -= 2.5

    if not os.path.exists(wav_path):
        rate = "+0%"
        subprocess.run(
            [
                "uvx",
                "edge-tts",
                "--voice",
                VOICE,
                "--rate",
                rate,
                "--text",
                text,
                "--write-media",
                mp3_path,
            ],
            check=True,
        )
        dur = probe_duration(mp3_path)
        # Gentle speech rate adjustment only if narration exceeds scene budget
        if dur > max_dur and max_dur > 2.0:
            pct = min(18, int(math.ceil((dur / max_dur - 1.0) * 100.0)) + 2)
            subprocess.run(
                [
                    "uvx",
                    "edge-tts",
                    "--voice",
                    VOICE,
                    "--rate",
                    f"+{pct}%",
                    "--text",
                    text,
                    "--write-media",
                    mp3_path,
                ],
                check=True,
            )
            dur = probe_duration(mp3_path)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                mp3_path,
                "-ar",
                str(SAMPLE_RATE),
                "-ac",
                "2",
                wav_path,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    else:
        dur = probe_duration(wav_path)
    return wav_path, dur


def read_wav_stereo(path: str) -> np.ndarray:
    with wave.open(path, "rb") as wf:
        n = wf.getnframes()
        raw = wf.readframes(n)
        arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
        if wf.getnchannels() == 1:
            arr = np.column_stack([arr, arr])
        else:
            arr = arr.reshape(-1, 2)
        return arr


def write_wav_stereo(path: str, data: np.ndarray):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    clipped = np.clip(data, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def synthesize_soundscape(timeline: list, out_wav: str):
    """Generates an original 300-second cinematic industrial & electronic soundscape (48kHz stereo)."""
    total_samples = int(DURATION_SEC * SAMPLE_RATE)
    t = np.arange(total_samples, dtype=np.float32) / SAMPLE_RATE
    rng = np.random.default_rng(20261226)

    # 1. Warm cinematic ambient harmonic bed (D minor / A minor modern documentary mood)
    pad = (
        0.10 * np.sin(2.0 * np.pi * 73.42 * t)  # D2
        + 0.07 * np.sin(2.0 * np.pi * 110.0 * t + 0.3 * np.sin(2.0 * np.pi * 0.12 * t))  # A2
        + 0.05 * np.sin(2.0 * np.pi * 146.83 * t + 0.5)  # D3
        + 0.03 * np.sin(2.0 * np.pi * 220.0 * t) * (0.5 + 0.5 * np.sin(2.0 * np.pi * 0.08 * t))
    )

    # 2. Malaysian 50 Hz electrical grid hum (subtle, modulated per scene)
    hum50 = 0.06 * np.sin(2.0 * np.pi * 50.0 * t) + 0.03 * np.sin(2.0 * np.pi * 100.0 * t)
    hum_env = np.zeros_like(t)
    # Strongest during generator, transformer, transmission, substation, factory (110s..255s)
    mask_elec = (t >= 110.0) & (t <= 255.0)
    hum_env[mask_elec] = 1.0
    # Smooth envelope edges
    for edge in (110.0, 255.0):
        m = np.abs(t - edge) < 2.0
        hum_env[m] = np.clip(hum_env[m], 0.0, 1.0)

    # 3. Turbine & steam texture (60s..110s)
    noise = rng.standard_normal(total_samples).astype(np.float32) * 0.04
    # Simple 1-pole lowpass via cumulative moving average approximation
    steam = np.convolve(noise, np.ones(16, dtype=np.float32) / 16.0, mode="same")
    steam_env = np.where((t >= 60.0) & (t <= 110.0), 1.0, 0.15)
    # Turbine rising pitch whine (85s..110s)
    turb_mask = (t >= 85.0) & (t <= 110.0)
    turb_u = np.clip((t - 85.0) / 25.0, 0.0, 1.0)
    turb_freq = 80.0 + 240.0 * turb_u
    turb_sig = np.where(turb_mask, 0.07 * np.sin(2.0 * np.pi * turb_freq * (t - 85.0)), 0.0)

    # 4. Controlled rhythmic electronic pulse (for Tokyo motion-design energy)
    beat_phase = (t * 2.0) % 1.0  # 120 BPM subtle pulse
    pulse = np.exp(-beat_phase * 14.0) * np.sin(2.0 * np.pi * 55.0 * t) * 0.12
    pulse_env = np.where(((t >= 15.0) & (t <= 190.0)) | ((t >= 235.0) & (t <= 270.0)), 1.0, 0.25)

    # 5. Scene transition whoosh/impact accents
    impacts = np.zeros_like(t)
    for sc in timeline:
        s0 = float(sc["start_sec"])
        if s0 > 0.0:
            i0 = int(s0 * SAMPLE_RATE)
            i1 = min(total_samples, i0 + int(0.8 * SAMPLE_RATE))
            dt = np.arange(i1 - i0, dtype=np.float32) / SAMPLE_RATE
            impacts[i0:i1] += 0.22 * np.exp(-dt * 5.5) * np.sin(2.0 * np.pi * (95.0 - 45.0 * dt) * dt)

    # 6. Finale emotional swell (290s..300s) + clean fade-out to silence at 300.00s
    fin_mask = t >= 288.0
    fin_swell = np.where(
        fin_mask,
        0.09 * np.sin(2.0 * np.pi * 293.66 * t) + 0.06 * np.sin(2.0 * np.pi * 440.0 * t),
        0.0,
    )
    fade_out = np.clip((DURATION_SEC - t) / 2.5, 0.0, 1.0)
    fade_in = np.clip(t / 1.2, 0.0, 1.0)

    mono = (pad + hum50 * hum_env + steam * steam_env + turb_sig + pulse * pulse_env + impacts + fin_swell) * fade_in * fade_out
    # Subtle stereo width via gentle phase/pan modulation
    pan = 0.18 * np.sin(2.0 * np.pi * 0.07 * t)
    left = mono * (1.0 - pan)
    right = mono * (1.0 + pan)
    stereo = np.column_stack([left, right])
    write_wav_stereo(out_wav, stereo)


def highlight_keywords(phrase: str, energy_form: str) -> str:
    """Highlights key Malay technical terms in electric cyan (#00D9FF) or amber (#FF941F) in ASS BGR format."""
    # ASS colors are &HBBGGRR&
    cyan = "{\\c&HFFD900&\\b1\\fscx108\\fscy108}"
    amber = "{\\c&H1F94FF&\\b1\\fscx108\\fscy108}"
    reset = "{\\c&HF2F5F5&\\b1\\fscx100\\fscy100}"
    col = amber if "nuclear" in energy_form or "thermal" in energy_form else cyan
    keywords = [
        "elektrik", "uranium", "neutron", "pembelahan nukleus", "nuclear fission",
        "haba", "stim", "turbin", "tenaga mekanikal", "kondenser", "penjana",
        "aruhan elektromagnet", "tiga fasa", "transformer", "voltan", "arus",
        "kilovolt", "grid", "pencawang", "empat ratus volt", "dua ratus tiga puluh volt",
        "arus terus", "bateri", "atom",
    ]
    out = phrase
    for kw in keywords:
        idx = out.lower().find(kw)
        if idx != -1:
            orig = out[idx : idx + len(kw)]
            out = out[:idx] + f"{col}{orig.upper()}{reset}" + out[idx + len(kw) :]
            break
    return out


def split_phrases(text: str) -> list[str]:
    """Splits narration into punchy 4-7 word subtitle phrases for kinetic readability."""
    words = text.split()
    phrases = []
    cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= 6 or w.endswith((".", "?", ",", "...")):
            if len(cur) >= 3 or w.endswith((".", "?")):
                phrases.append(" ".join(cur))
                cur = []
    if cur:
        if phrases and len(cur) <= 2:
            phrases[-1] += " " + " ".join(cur)
        else:
            phrases.append(" ".join(cur))
    return phrases


def write_subtitles(timeline: list, timings: list, srt_path: str, ass_path: str):
    os.makedirs(os.path.dirname(srt_path), exist_ok=True)
    srt_lines = []
    ass_events = []
    srt_idx = 1

    # ASS Header with Inter typography, kinetic subtitle style, Tokyo impact title, callout, and progress bar
    ass_header = """[Script Info]
Title: THE JOURNEY OF ELECTRICITY - Dari Sekecil Atom Hingga Menerangi Dunia
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: KineticSub,Inter,62,&H00F2F5F5,&H00FFD900,&H001F1107,&H9007111F,-1,0,0,0,100,100,1.0,0,1,3.2,1.5,2,160,160,96,1
Style: TokyoImpact,Inter Display,112,&H00F2F5F5,&H001F94FF,&H001F1107,&H8007111F,-1,0,0,0,100,100,4.0,0,1,4.0,2.0,5,120,120,60,1
Style: CalloutBadge,Inter,34,&H00FFD900,&H00F2F5F5,&H001F1107,&HC807111F,-1,0,0,0,100,100,2.0,0,3,10.0,0.0,7,90,90,64,1
Style: ProgressBar,Inter,24,&H60F2F5F5,&H00FFD900,&H001F1107,&HA007111F,-1,0,0,0,100,100,2.5,0,3,8.0,0.0,8,90,90,34,1
Style: CreditTitle,Inter Display,56,&H00F2F5F5,&H00FFD900,&H001F1107,&H00000000,-1,0,0,0,100,100,8.0,0,1,2.0,0.0,5,120,120,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    stages = ["REAKTOR", "TURBIN", "PENJANA", "PENGHANTARAN", "PENGAGIHAN", "PENGGUNA"]

    for sc, tm in zip(timeline, timings):
        s_start = float(sc["start_sec"])
        s_end = float(sc["end_sec"])
        vo_start = float(tm["vo_start_sec"])
        vo_dur = float(tm["vo_duration_sec"])

        # Journey Progress Indicator (subtle top bar during technical scenes 2..13)
        if 2 <= sc["id"] <= 13:
            active = sc["stage_indicator"]
            bar_parts = []
            for st in stages:
                if st == active:
                    bar_parts.append(f"{{\\c&HFFD900&}}{st}{{\\c&H80F2F5F5&}}")
                else:
                    bar_parts.append(st)
            bar_text = "   •   ".join(bar_parts)
            ass_events.append(
                f"Dialogue: 1,{fmt_ass_time(s_start + 0.4)},{fmt_ass_time(s_end - 0.3)},ProgressBar,,0,0,0,,{{\\fad(250,250)}}{bar_text}"
            )

        # Component / Voltage Callout Badge (top-left glass panel)
        if sc.get("voltage_label") or sc["popups"]:
            badge = sc.get("voltage_label") or sc["popups"][0]
            ass_events.append(
                f"Dialogue: 2,{fmt_ass_time(s_start + 1.0)},{fmt_ass_time(min(s_end - 0.6, s_start + 7.5))},CalloutBadge,,0,0,0,,{{\\fad(220,260)}}▸  {badge}"
            )

        # Selected Tokyo Editorial Impacts
        if sc["id"] == 1:
            ass_events.append(
                f"Dialogue: 3,{fmt_ass_time(2.2)},{fmt_ass_time(4.4)},TokyoImpact,,0,0,0,,{{\\fad(120,180)\\fscx92\\fscy92\\t(0,180,\\fscx103\\fscy103)\\t(180,300,\\fscx100\\fscy100)}}PERNAH TERFIKIR?"
            )
        elif sc["id"] == 3:
            ass_events.append(
                f"Dialogue: 3,{fmt_ass_time(43.0)},{fmt_ass_time(46.2)},TokyoImpact,,0,0,0,,{{\\fad(150,250)\\c&H1F94FF&}}PEMBELAHAN NUKLEUS"
            )
        elif sc["id"] == 7:
            ass_events.append(
                f"Dialogue: 3,{fmt_ass_time(145.0)},{fmt_ass_time(150.0)},TokyoImpact,,0,0,0,,{{\\fad(150,250)\\c&HFFD900&}}20 kV  →  275 kV\\N{{\\fs44\\c&HF2F5F5&}}P_loss = I²R"
            )
        elif sc["id"] == 14:
            ass_events.append(
                f"Dialogue: 3,{fmt_ass_time(293.0)},{fmt_ass_time(296.4)},TokyoImpact,,0,0,0,,{{\\fad(300,300)}}DARI SEKECIL ATOM\\N{{\\fs72\\c&HFFD900&}}HINGGA MENERANGI DUNIA."
            )
            ass_events.append(
                f"Dialogue: 3,{fmt_ass_time(296.6)},{fmt_ass_time(299.6)},CreditTitle,,0,0,0,,{{\\fad(400,600)}}A FILM BY MARZUKI"
            )

        # Kinetic Malay Subtitles synchronized to narration
        phrases = split_phrases(sc["narration_ms"])
        total_chars = sum(len(p) for p in phrases) or 1
        cur_t = vo_start
        for ph in phrases:
            p_dur = max(1.1, vo_dur * (len(ph) / total_chars))
            t0 = cur_t
            t1 = min(s_end - 0.15, cur_t + p_dur)
            cur_t = t1 + 0.04

            # SRT entry
            srt_lines.append(f"{srt_idx}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{ph}\n")
            srt_idx += 1

            # Kinetic ASS entry: upward spring entrance (24px below -> final) + highlight
            styled = highlight_keywords(ph, sc["energy_form"])
            anim = "{\\move(960,992,960,968,0,180)\\fad(130,140)\\fscx96\\fscy96\\t(0,140,\\fscx103\\fscy103)\\t(140,210,\\fscx100\\fscy100)}"
            ass_events.append(
                f"Dialogue: 4,{fmt_ass_time(t0)},{fmt_ass_time(t1)},KineticSub,,0,0,0,,{anim}{styled}"
            )

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(ass_header + "\n".join(ass_events) + "\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True)
    args = p.parse_args()
    root = args.root

    bundle_path = os.path.join(root, "renders", "cache", "production_bundle.json")
    with open(bundle_path, "r", encoding="utf-8") as f:
        bundle = json.load(f)
    timeline = bundle["timeline"]

    vo_dir = os.path.join(root, "narration", "voiceover")
    os.makedirs(vo_dir, exist_ok=True)

    # Save clean Malay script
    script_path = os.path.join(root, "narration", "malay_script.txt")
    with open(script_path, "w", encoding="utf-8") as f:
        for sc in timeline:
            f.write(f"=== SCENE {sc['id']:02d}: {sc['title']} ({sc['start_sec']:.0f}s - {sc['end_sec']:.0f}s) ===\n")
            f.write(sc["narration_ms"] + "\n\n")

    # Assemble 300s narration track
    total_samples = int(DURATION_SEC * SAMPLE_RATE)
    vo_master = np.zeros((total_samples, 2), dtype=np.float32)
    timings = []

    for sc in timeline:
        wav_path, dur = generate_scene_tts(sc, vo_dir)
        vo_start = float(sc["start_sec"]) + (0.8 if sc["id"] != 8 else 3.2)
        audio = read_wav_stereo(wav_path)
        s0 = int(vo_start * SAMPLE_RATE)
        s1 = min(total_samples, s0 + len(audio))
        if s1 > s0:
            vo_master[s0:s1] += audio[: s1 - s0]
        timings.append(
            {
                "scene_id": sc["id"],
                "slug": sc["slug"],
                "scene_start_sec": sc["start_sec"],
                "scene_end_sec": sc["end_sec"],
                "vo_start_sec": round(vo_start, 3),
                "vo_duration_sec": round(dur, 3),
                "voice": VOICE,
            }
        )
        print(f"[audio] Scene {sc['id']:02d} VO: {dur:.2f}s placed at {vo_start:.1f}s", flush=True)

    narration_wav = os.path.join(vo_dir, "Nuclear_Electricity_Narration.wav")
    write_wav_stereo(narration_wav, vo_master)

    timing_path = os.path.join(root, "narration", "timing.json")
    with open(timing_path, "w", encoding="utf-8") as f:
        json.dump(timings, f, indent=2)

    # Synthesize 300s soundscape
    soundscape_wav = os.path.join(root, "assets", "audio", "soundscape_300s.wav")
    print("[audio] Synthesizing original 300s cinematic soundscape...", flush=True)
    synthesize_soundscape(timeline, soundscape_wav)

    # Duck soundscape under narration and loudness-normalize to -14 LUFS / -1 dBTP
    master_wav = os.path.join(root, "assets", "audio", "master_mix_300s.wav")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            soundscape_wav,
            "-i",
            narration_wav,
            "-filter_complex",
            "[0:a]volume=0.55[bg];[1:a]asplit=2[vo_sc][vo_mix];[bg][vo_sc]sidechaincompress=threshold=0.04:ratio=5:attack=40:release=350[bg_duck];[bg_duck][vo_mix]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[out]",
            "-map",
            "[out]",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-t",
            "300",
            master_wav,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"[audio] Master 300s mix (-14 LUFS) written to {master_wav}", flush=True)

    # Write SRT & kinetic ASS subtitles
    srt_path = os.path.join(root, "output", "subtitles", "Nuclear_Electricity_MS.srt")
    ass_path = os.path.join(root, "output", "subtitles", "Nuclear_Electricity_MS.ass")
    write_subtitles(timeline, timings, srt_path, ass_path)
    print(f"[subs] Wrote {srt_path} and {ass_path}", flush=True)


if __name__ == "__main__":
    main()
