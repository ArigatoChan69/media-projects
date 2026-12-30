import os, sys, time, subprocess as sp, json, threading, concurrent.futures, shutil, psutil, pathlib
from pathlib import Path

os.makedirs("checkpoints", exist_ok=True)
checkpoint = Path("checkpoints/index.json")
version = "1.0"
data = (
    json.load(open(checkpoint))
    if checkpoint.exists()
    else dict(
        project="The Deepest Point on Earth",
        version=version,
        config=1,
        timeline=1,
        quality="960x540",
        seed=186,
        segments={},
        peakRSS=0,
    )
)
lock = threading.Lock()
t0 = time.time()


def log(*a):
    print(round(time.time() - t0, 2), *a, flush=True)


def probe(p):
    try:
        q = json.loads(
            sp.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "v",
                    "-show_entries",
                    "stream=nb_frames,width,height,duration,r_frame_rate,codec_name:packet=pts_time",
                    "-of",
                    "json",
                    p,
                ]
            )
        )
        v = q["streams"][0]
        t = sorted(float(x["pts_time"]) for x in q["packets"])
        return (
            v["width"] == 1920
            and v["height"] == 1080
            and v["codec_name"] == "h264"
            and v["r_frame_rate"] == "60/1"
            and int(v["nb_frames"]) == len(t) == 300
            and float(v["duration"]) == 5
            and all(abs(x - i / 60) < 0.00001 for i, x in enumerate(t))
        )
    except Exception:
        return False


def file(n):
    return Path("checkpoints/%02d.mp4" % n)


def job(n):
    p = file(n)
    tmp = p.with_suffix(".part.mp4")
    begin = time.time()
    if p.exists() and probe(p):
        log(n, "verified")
    else:
        for attempt in range(2):
            if shutil.disk_usage(".").free < 440000000:
                raise RuntimeError("disk space")
            enc = "ffmpeg -v error -y -f rawvideo -s 1920x1080 -framerate 60 -pix_fmt yuv420p -i - -an -c:v libx264 -preset superfast -threads 2 -g 120 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -b:v 9600k -maxrate 12M -bufsize 16M -video_track_timescale 60000".split()
            with sp.Popen(["work/master", str(300 * n), "300"], stdout=sp.PIPE) as draw:
                out = sp.run(enc + [tmp], stdin=draw.stdout)
                draw.stdout.close()
                if draw.wait() == 0 and out.returncode == 0 and probe(tmp):
                    os.replace(tmp, p)
                    break
        else:
            raise RuntimeError(n)
        log(n, "encoded", round(time.time() - begin, 2), p.stat().st_size)
    with lock:
        data["segments"][str(n)] = {
            "frames": [n * 300, n * 300 + 299],
            "status": "verified",
            "bytes": p.stat().st_size,
        }
        data["nextFrame"] = next(
            (i * 300 for i in range(60) if str(i) not in data["segments"]), 18000
        )
        data["chapter"] = 1 + sum(
            data["nextFrame"] >= t * 60
            for t in [25, 55, 85, 115, 145, 175, 205, 235, 260, 285]
        )
        data["elapsed"] = history + time.time() - t0
        temp = checkpoint.with_suffix(".tmp")
        temp.write_text(json.dumps(data, indent=1))
        temp.replace(checkpoint)


def monitor():
    parent = psutil.Process()
    while True:
        try:
            mem = sum(
                p.memory_info().rss for p in [parent] + parent.children(recursive=True)
            )
            data["peakRSS"] = max(data["peakRSS"], mem)
        except:
            pass
        time.sleep(0.45)


history = data.get("elapsed", 0)
threading.Thread(target=monitor, daemon=True).start()
jobs = list(map(int, sys.argv[1:])) or list(range(60))
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    list(pool.map(job, jobs))
if all(file(n).exists() for n in range(60)):
    Path("work/concat.txt").write_text(
        "".join("file '../%s'\n" % file(n) for n in range(60))
    )
    sp.run(
        "ffmpeg -v error -y -f concat -safe 0 -i work/concat.txt -i work/mix.m4a -map 0:v -map 1:a -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:sample_aspect_ratio=1/1 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -metadata".split()
        + [
            "title=The Deepest Point on Earth",
            "-metadata",
            "artist=Marzuki",
            "output/The-Deepest-Point-On-Earth.mp4",
        ],
        check=True,
    )
    log("MASTER")
