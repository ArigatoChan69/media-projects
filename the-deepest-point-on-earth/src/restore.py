"""Restore the five large recordings from the exact release without overwriting edits."""

from pathlib import Path
import hashlib
import shutil
import sys
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = "Production-Source.zip"
URL = (
    "https://github.com/ArigatoChan69/media-projects/releases/download/challenger-deep-v1.0/"
    + ARCHIVE
)
TRACKS = [f"assets/score{n}.wav" for n in range(1, 5)] + ["output/Narration.wav"]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def restore(source):
    expected = next(
        row.split()[0]
        for row in (ROOT / "SHA256SUMS").read_text().splitlines()
        if row.endswith("  " + ARCHIVE)
    )
    if digest(source) != expected:
        raise SystemExit("Checksum mismatch. No recordings were installed.")
    with zipfile.ZipFile(source) as z:
        for name in TRACKS:
            dest = ROOT / name
            if dest.exists():
                print("Kept", name)
                continue
            dest.parent.mkdir(exist_ok=True)
            with (
                z.open(name) as src,
                tempfile.NamedTemporaryFile(dir=dest.parent) as tmp,
            ):
                shutil.copyfileobj(src, tmp)
                tmp.flush()
                dest.hardlink_to(tmp.name)
            print("Restored", name)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        restore(Path(sys.argv[1]))
    elif all((ROOT / name).is_file() for name in TRACKS):
        print("All recordings already present.")
    else:
        with tempfile.TemporaryDirectory() as temp:
            local = Path(temp) / ARCHIVE
            print("Downloading the original production bundle (65 MB)...")
            with (
                urllib.request.urlopen(URL, timeout=90) as src,
                local.open("wb") as dest,
            ):
                shutil.copyfileobj(src, dest)
            restore(local)
