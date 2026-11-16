"""Download a deterministic two-class subset of ModelNet10 from its mesh mirror."""
import argparse
import csv
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
import random
import time

BASE = "https://huggingface.co/datasets/naderalfares/ModelNet10/resolve/main/"
CLASSES = ("chair", "table")
COUNTS = {"train": 250, "test": 50}


def fetch(url):
    for attempt in range(4):
        try:
            with urlopen(url, timeout=25) as response:
                return response.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(attempt + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    manifest = fetch(BASE + "metadata_modelnet10.csv").decode("utf-8")
    rows = list(csv.DictReader(manifest.splitlines()))
    randomizer = random.Random(42)
    selected = [
        row for label in CLASSES for split, count in COUNTS.items()
        for row in randomizer.sample(
            [row for row in rows if row["class"] == label and row["split"] == split], count
        )
    ]

    def download(row):
        path = args.destination / row["object_path"]
        if path.exists():
            return
        payload = fetch(BASE + "ModelNet10/" + row["object_path"])
        if not payload.lstrip().startswith(b"OFF"):
            raise ValueError(f"Invalid OFF mesh: {path.name}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)

    with ThreadPoolExecutor(max_workers=16) as pool:
        for index, _ in enumerate(pool.map(download, selected), 1):
            if index % 50 == 0:
                print(f"{index}/{len(selected)}", flush=True)


if __name__ == "__main__":
    main()
