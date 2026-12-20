import json, re, numpy as np, soundfile as sf
from pathlib import Path

timeline = json.loads(Path("data/timeline.json").read_text())
voice, sr = sf.read("audio/narration/voice.flac")
power = np.mean(voice.reshape(-1, 800) ** 2, axis=1)


def tc(f):
    m = round(f * 1000 / 60)
    return f"{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}"


def asstime(f):
    m = round(f * 100 / 60)
    return f"{m//360000:01}:{m//6000%60:02}:{m//100%60:02}.{m%100:02}"


def balance(s):
    if len(s) <= 42:
        return s
    words = s.split()

    def penalty(i):
        a, b = len(" ".join(words[:i])), len(" ".join(words[i:]))
        return (
            abs(a - b)
            + 50 * max(0, a - 45, b - 45)
            + 15
            * (
                words[i - 1].lower()
                in "di and that yang dan untuk to the ke a of daripada dari pada".split()
            )
            - 12 * words[i - 1].endswith(",")
        )

    k = min(range(1, len(words)), key=penalty)
    return " ".join(words[:k]) + "\n" + " ".join(words[k:])


splits = {
    "01_00": "datangnya",
    "01_01": "bermula",
    "02_00": "nuklear",
    "02_03": "saat,",
    "03_01": "tapak,",
    "03_05": "solar",
    "04_00": "fotovolta",
    "04_02": "diserap,",
    "05_06": "grid",
    "06_04": "sama,",
    "06_05": "berkurang,",
    "07_00": "solar",
    "07_02": "tinggi,",
    "07_03": "sumber",
    "08_02": "kepada",
    "08_03": "pengagihan",
    "08_04": "neutral,",
    "09_00": "meter",
    "09_03": "risiko",
    "10_00": "ulang-alik,",
    "10_03": "telefon",
    "11_00": "panel,",
}
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Caption,Inter,46,&H00FAFAFA,&H00FFFFFF,&H350A0906,&H70000000,0,0,0,0,100,100,0,0,3,9,0,2,75,75,40,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
for lang, file in [("ms", "malay"), ("en", "english")]:
    out = []
    for c in timeline["scenes"]:
        for l in c["lines"]:
            s = l[lang]
            start = l["frame"]
            end = start + l["length"]
            parts = [(start, end, s)]
            if len(s) > 82:
                w = s.split()
                k = (
                    w.index(splits[l["id"]]) + 1
                    if lang == "ms" and l["id"] in splits
                    else min(
                        range(1, len(w)),
                        key=lambda i: abs(len(" ".join(w[:i])) - len(s) / 2)
                        - 12 * w[i - 1].endswith(","),
                    )
                )
                a, b = " ".join(w[:k]), " ".join(w[k:])
                aim = round(start + (end - start) * len(a) / len(s))
                cut = min(
                    range(max(start + 66, aim - 19), min(end - 66, aim + 20)),
                    key=lambda f: power[f - 1 : f + 2].mean() * 1300
                    + 0.02 * abs(f - aim),
                )
                parts = [(start, cut, a), (cut, end, b)]
            for i, j, s in parts:
                s = balance(s)
                out.append(f"{len(out)+1}\n{tc(i)} --> {tc(j)}\n{s}\n\n")
                if lang == "ms":
                    ass += (
                        f"Dialogue: 0,{asstime(i)},{asstime(j)},Caption,,0,0,0,,"
                        + s.replace("\n", r"\N")
                        + "\n"
                    )
    Path("subtitles/" + file + ".srt").write_text("".join(out))
Path("subtitles/malay.ass").write_text(ass)
