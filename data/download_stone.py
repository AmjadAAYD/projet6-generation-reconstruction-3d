"""Download the 90-image subset of one OpsiClear stone scan."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from time import sleep
from urllib.request import urlopen

SCAN = "stones/scan_20250416_093245"
HUB = "https://huggingface.co"
ORIGIN = "OpsiClear/NGS"
REVISION = "6cdf8e69351e7a15f9e78161933cdd98bb60ac16"


def get(url):
    for attempt in range(5):
        try:
            with urlopen(url, timeout=30) as response:
                return response.read()
        except OSError:
            if attempt == 4:
                raise
            sleep(attempt + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = json.loads(get(f"{HUB}/api/datasets/{ORIGIN}/tree/{REVISION}/{SCAN}?recursive=true&limit=1000"))
    by_camera = {}
    for entry in rows:
        path = entry["path"].removeprefix(SCAN + "/")
        if path.startswith("images/") and path.endswith(".png"):
            by_camera.setdefault(path.split("/")[1], []).append(path)
    catalog = [path for paths in by_camera.values() for path in paths]
    assert len(catalog) >= 90 and min(map(len, by_camera.values())) >= 15
    assert len(by_camera) * 15 == 90, list(by_camera)
    chosen = []
    for camera, files in sorted(by_camera.items()):
        ordered = sorted(files)
        chosen.extend({"path": ordered[round(i * (len(ordered) - 1) / 14)],
                       "split": "test" if i in (4, 10) else "train", "camera": camera}
                      for i in range(15))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "selection.json").write_text(json.dumps(
        {"scan": SCAN, "revision": REVISION, "catalog_count": len(catalog), "images": chosen}, indent=2))
    jobs = [row["path"] for row in chosen] + [
        "sparse/0/" + name for name in ("images.bin", "cameras.bin", "points3D.bin")
    ]

    def save(relative):
        path = args.output / relative
        if path.is_file() and path.stat().st_size:
            return
        body = get(f"{HUB}/datasets/{ORIGIN}/resolve/{REVISION}/{SCAN}/{relative}")
        path.parent.mkdir(parents=True, exist_ok=True)
        partial = path.with_suffix(path.suffix + ".part")
        partial.write_bytes(body)
        partial.replace(path)

    with ThreadPoolExecutor(max_workers=10) as pool:
        for index, _ in enumerate(pool.map(save, jobs), 1):
            if index % 10 == 0 or index == len(jobs):
                print(f"{index}/{len(jobs)}", flush=True)


if __name__ == "__main__":
    main()
