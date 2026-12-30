from pathlib import Path
import zipfile

with zipfile.ZipFile(
    "output/Production-Source.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=3
) as z:
    for pattern in (
        "src/*",
        "README.md",
        "production-brief.txt",
        "requirements.txt",
        "package.json",
        "package-lock.json",
        "BUILD.md",
        "preview.webp",
        "SHA256SUMS",
        "assets/*.wav",
        "assets/*.json",
        "assets/*.txt",
        "assets/*.ttf",
        "assets/*.jpg",
        "output/Narration.wav",
        "output/English.srt",
        "output/Scientific-References.md",
        "output/Render-Report.json",
    ):
        for f in Path(".").glob(pattern):
            if f.is_file():
                z.write(f)
with zipfile.ZipFile("output/Production-Source.zip") as z:
    assert z.testzip() == None
    assert all(f"assets/score{i}.wav" in z.namelist() for i in range(1, 5))
