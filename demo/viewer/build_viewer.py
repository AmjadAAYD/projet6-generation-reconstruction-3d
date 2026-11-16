"""Build a standalone, offline demo from the compact PLY and calibrated poses."""
import argparse
import base64
import json
from pathlib import Path

import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    directory = Path(__file__).parent
    frames = {}
    for split in ("train", "test"):
        for frame in json.loads((args.prepared / f"transforms_{split}.json").read_text())["frames"]:
            frames[Path(frame["file_path"]).name] = frame
    points = np.loadtxt(args.prepared / "init.ply", skiprows=10)
    subject = points[:, :3]
    target = np.median(subject, axis=0)
    views = []
    for filename in ("DSC05083.JPG", "DSC05091.JPG", "DSC05101.JPG", "DSC05135.JPG"):
        transform = np.asarray(frames[filename]["transform_matrix"])
        position = transform[:3, 3]
        up = transform[:3, 1]
        depth = np.linalg.norm(target - position)
        radius = np.quantile(np.linalg.norm(subject - target, axis=1), 0.98)
        fov = float(np.clip(np.degrees(2 * np.arctan(1.65 * radius / depth)), 10, 55))
        views.append({"position": position.tolist(), "up": up.tolist(), "fov": fov})
    model = base64.b64encode(args.checkpoint.read_bytes()).decode("ascii")
    data = json.dumps({"views": views, "target": target.tolist(), "model": model})
    template = (directory / "viewer.html").read_text(encoding="utf-8-sig")
    script = args.bundle.read_text(encoding="utf-8").replace("</script", "<\\/script")
    args.destination.write_text(template.replace("__DATA__", data).replace("__VIEWER__", script),
                                encoding="utf-8")


if __name__ == "__main__":
    main()
