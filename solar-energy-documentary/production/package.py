"""Create a portable archive without dependency caches and test every member."""

from pathlib import Path
import zipfile, hashlib

base = Path.cwd()
out = base.parent / "Solar_Energy_Documentary_Delivery.zip"
with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as z:
    for f in sorted(base.rglob("*")):
        rel = f.relative_to(base)
        if (
            set(rel.parts)
            & {
                "node_modules",
                "target",
                ".git",
                "__pycache__",
                ".hyperframes",
                "development",
            }
            or not f.is_file()
            or f.name == "gsap.min.js"
        ):
            continue
        z.write(
            f,
            base.name + "/" + str(rel),
            compress_type=(
                zipfile.ZIP_STORED
                if f.suffix
                in {".mp4", ".mov", ".flac", ".jpg", ".png", ".mp3", ".blend"}
                else zipfile.ZIP_DEFLATED
            ),
        )
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert all(
        base.name + "/" + name in z.namelist()
        for name in [
            "README.md",
            "blender/Cahaya_Edit.blend",
            "renders/Solar_Energy_Documentary_1080p60_Clean.mp4",
            "renders/Solar_Energy_Documentary_1080p60.mp4",
            "renders/masters/Cahaya_1080p60.mov",
            "subtitles/malay.srt",
            "subtitles/english.srt",
            "motion/intro.mov",
            "audio/mix.flac",
        ]
    )
    print(len(z.namelist()), "members verified", out.stat().st_size, "bytes")
with open(out, "rb") as f:
    print(hashlib.file_digest(f, "sha256").hexdigest())
