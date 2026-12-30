from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os, subprocess as sp, numpy as np, json, sys, shutil, hashlib, re, io, time

movie = "output/The-Deepest-Point-On-Earth.mp4"


def check(args):
    return sp.check_output(args)


def probe(p, entries):
    return json.loads(
        check(["ffprobe", "-v", "error", "-show_entries", entries, "-of", "json", p])
    )


def pcm(p):
    return np.frombuffer(
        check(
            [
                "ffmpeg",
                "-v",
                "error",
                "-xerror",
                "-i",
                p,
                "-vn",
                "-ac",
                "1",
                "-ar",
                "12000",
                "-f",
                "f32le",
                "-",
            ]
        ),
        "f",
    )


def audio(path):
    q = probe(
        path,
        "stream=codec_name,duration,sample_rate,channels,channel_layout,bit_rate,start_time",
    )
    desc = next(d for d in q["streams"] if d["codec_name"] == "aac")
    assert (
        desc["channels"] == 2
        and desc["sample_rate"] == "48000"
        and float(desc["duration"]) == 300
        and float(desc["start_time"]) == 0
    )
    log = sp.run(
        [
            "ffmpeg",
            "-nostats",
            "-hide_banner",
            "-xerror",
            "-i",
            path,
            "-vn",
            "-af",
            "ebur128=peak=true:framelog=verbose",
            "-f",
            "null",
            "-",
        ],
        capture_output=True,
        check=True,
    ).stderr.decode()
    loudness = float(re.findall(r"I:\s*([-\d.]+) LUFS", log)[-1])
    peak = float(re.findall(r"Peak:\s*([-\d.]+) dBFS", log)[-1])
    x = pcm(path)
    y = pcm("output/Narration.wav")
    assert len(x) >= len(y)
    cues = json.load(open("assets/words.json"))
    corrs = []
    rms = []
    prev = 0
    for a, b, words, ts in cues:
        assert (
            0 <= prev <= a < b <= 300
            and len(words) == len(ts)
            and all(a <= t <= b for t in ts)
        )
        prev = b
        i, j = round(a * 12000), round(b * 12000)
        l = x[i:j]
        m = y[i:j]
        rms.append(float(10 * np.log10(np.mean(m * m) + 1e-12)))
        corrs.append(float(np.corrcoef(l, m)[0, 1]))
    print(
        "Speech",
        len(cues),
        min(rms),
        min(corrs),
        "LUFS",
        loudness,
        "dBTP",
        peak,
        flush=True,
    )
    assert min(rms) > -45 and min(corrs) > 0.18
    return {
        **desc,
        "integrated_LUFS": loudness,
        "truePeak_dBTP": peak,
        "subtitleGroups": len(cues),
        "minimumNarrationRMSdBFS": round(min(rms), 2),
        "minimumMixNarrationCorrelationPerCue": round(min(corrs), 3),
        "verified": "Decoded the AAC, checked signal and zero-lag narration correlation for every timed caption.",
    }


def frames():
    q = probe(
        movie,
        "stream=width,height,codec_name,color_space,color_transfer,color_primaries,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration,bit_rate,start_time:format=duration,size",
    )
    d = q["streams"][0]
    assert (
        d["width"] == 1920
        and d["height"] == 1080
        and d["codec_name"] == "h264"
        and d["r_frame_rate"] == d["avg_frame_rate"] == "60/1"
        and d["nb_frames"] == "18000"
        and float(d["duration"]) == float(q["format"]["duration"]) == 300
        and d["pix_fmt"] == "yuv420p"
        and d["color_space"] == d["color_transfer"] == d["color_primaries"] == "bt709"
    )
    stamps = np.sort(
        np.fromstring(
            check(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v",
                    "-show_entries",
                    "packet=pts_time",
                    "-of",
                    "csv=p=0",
                    movie,
                ]
            ),
            sep="\n",
        )
    )
    assert (
        len(stamps) == 18000 and np.max(abs(stamps - np.arange(18000) / 60)) < 0.00001
    )
    with open(movie, "rb") as f:
        head = f.read(2**20)
    assert 0 < head.find(b"moov") < head.find(b"mdat")
    print(d, flush=True)
    with sp.Popen(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-xerror",
            "-threads",
            "4",
            "-i",
            movie,
            "-an",
            "-vf",
            "scale=160:90:flags=fast_bilinear,format=gray",
            "-f",
            "rawvideo",
            "-",
        ],
        stdout=sp.PIPE,
    ) as dec:
        old = None
        dark = []
        same = []
        fr = 0
        while True:
            buf = dec.stdout.read(160 * 90 * 60)
            if not buf:
                break
            arr = np.frombuffer(buf, "u1").reshape(-1, 160 * 90)
            dark.extend((fr + np.where((arr > 18).mean(1) < 0.001)[0]).tolist())
            if old is None:
                old = np.full((1, 14400), 111, "u1")
            same.extend(
                (
                    fr + np.where((np.concatenate([old, arr[:-1]]) == arr).all(1))[0]
                ).tolist()
            )
            old = arr[-1:]
            fr += len(arr)
        assert dec.wait() == 0 and fr == 18000

    def ranges(v):
        if not v:
            return []
        return [
            [round(int(r[0]) / 60, 3), round((int(r[-1]) + 1) / 60, 3)]
            for r in np.split(v, np.where(np.diff(v) > 1)[0] + 1)
            if len(r) > 14
        ]

    print("near-black intervals", ranges(dark), "identical", ranges(same), flush=True)
    return {
        **d,
        "displayTimestampsVerified": len(stamps),
        "decodedFrames": fr,
        "fastStart": True,
        "nearBlackIntervalsOver0.24s": ranges(dark),
        "identicalThumbnailIntervalsOver0.24s": ranges(same),
    }


def sheet():
    ts = [10, 22, 40, 70, 110, 132, 160, 190, 220, 248, 273, 294]
    # four full-width rows of three landscape frames
    out = Image.new("RGB", (1920, 1440))
    i = 0
    for t in ts:
        frame = check(
            [
                "ffmpeg",
                "-v",
                "error",
                "-threads",
                "2",
                "-ss",
                str(t),
                "-i",
                movie,
                "-frames:v",
                "1",
                "-vf",
                "scale=640:360:flags=lanczos",
                "-f",
                "image2pipe",
                "-c:v",
                "png",
                "-",
            ]
        )
        a = Image.open(io.BytesIO(frame))
        out.paste(a, (640 * (i % 3), 360 * (i // 3)))
        i += 1
    out.save("output/Preview-Contact-Sheet.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(audio(sys.argv[1]))
        sys.exit()
    video = frames()
    aud = audio(movie)
    sheet()
    c = json.load(open("checkpoints/index.json"))
    s = json.load(open("assets/audit.json"))
    s.update(
        video=video,
        audio=aud,
        verifiedSegments=len(c["segments"]),
        peakObservedRenderProcessTreeRSSBytes=c["peakRSS"],
        productionStorageBytes=int(check(["du", "-sb", "."]).split()[0]),
        availableBytes=shutil.disk_usage(".").free,
        renderSeconds=round(c["elapsed"], 2),
        finalFileBytes=os.stat(movie).st_size,
    )
    json.dump(s, open("output/Render-Report.json", "w"), indent=2)
