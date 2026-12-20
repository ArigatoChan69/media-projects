import edge_tts, asyncio, pathlib, soundfile as sf, numpy as np, json, re, sys
from pathlib import Path

sc = []
for s in Path("data/voice.txt").read_text().splitlines():
    if s.startswith("#"):
        _, sec, title = s.split(" ", 2)
        sc.append(dict(start=int(sec), title=title, lines=[]))
    elif s:
        ms, en = s.split("|")
        sc[-1]["lines"].append(
            dict(ms=ms, en=en, id=f"{len(sc):02}_{len(sc[-1]['lines']):02}")
        )


async def main():
    for i, c in enumerate(sc):
        d = 0
        for v in c["lines"]:
            fn = "audio/narration/" + v["id"] + ".mp3"
            if not Path(fn).exists() or Path(fn).stat().st_size < 500:
                for attempt in range(5):
                    try:
                        await edge_tts.Communicate(
                            v["ms"].replace("DC", "di si"),
                            "ms-MY-YasminNeural",
                            rate="+3%",
                        ).save(fn)
                        break
                    except Exception as ex:
                        print(ex)
                        await asyncio.sleep(3)
            a, sr = sf.read(fn)
            nz = np.nonzero(abs(a) > 0.006)[0]
            v.update(trim=max(0, int(nz[0]) - 2000), end=int(nz[-1]) + 1200)
            v["end"] = min(v["end"], len(a))
            v["sec"] = (v["end"] - v["trim"]) / sr
            d += v["sec"]
        c["duration"] = (sc[i + 1]["start"] if i + 1 < len(sc) else 300) - c["start"]
        print(
            i + 1,
            round(d, 2),
            round(c["duration"] - d, 2),
            [round(x["sec"], 2) for x in c["lines"]],
            flush=True,
        )
    Path("data/speech.json").write_text(json.dumps(sc, indent=2, ensure_ascii=False))


asyncio.run(main())
