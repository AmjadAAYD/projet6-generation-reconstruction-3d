"""Download or unpack the standard Valiant sequence."""
import argparse
import shutil
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

URL = "https://huggingface.co/datasets/nvidia/PhysicalAI-NuRec-PPISP/resolve/main/colmap/valiant_colmap.zip"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    archive = args.archive or args.destination / "valiant_colmap.zip"
    if not archive.exists():
        if args.archive:
            raise FileNotFoundError(archive)
        partial = archive.with_suffix(".partial")
        with urlopen(URL, timeout=60) as response, partial.open("wb") as out:
            shutil.copyfileobj(response, out)
        partial.replace(archive)
    with ZipFile(archive) as dataset:
        files = [entry for entry in dataset.infolist() if entry.filename.startswith("valiant/")]
        assert sum(entry.filename.lower().endswith(".jpg") for entry in files) == 529
        for entry in files:
            assert (args.destination / entry.filename).resolve().is_relative_to(args.destination.resolve())
            dataset.extract(entry, args.destination)


if __name__ == "__main__":
    main()
