"""Export an isolated Alexander portrait scene with a fixed held-out split."""
import argparse
import json
from pathlib import Path

import numpy as np
import pycolmap

from camera_io import prepare_photo

HOLDOUT = {f"DSC0{index}.JPG" for index in (5087, 5093, 5100, 5107, 5116, 5124, 5132)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calibration", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--original", type=Path)
    args = parser.parse_args()
    root, out = args.calibration, args.output
    (out / "images").mkdir(parents=True, exist_ok=True)
    record = json.loads((root / "calibration.json").read_text())
    model = pycolmap.Reconstruction(str(root / "models" / str(record["model"])))
    images = sorted(model.images.values(), key=lambda image: image.name)
    if len(images) < 50 or not HOLDOUT.issubset({image.name for image in images}):
        raise RuntimeError(f"Inadequate registered views: {len(images)}")
    original = args.original or root
    if args.original:
        model.extract_colors_for_all_images(original / "images")
    train_ids = {image.image_id for image in images if image.name not in HOLDOUT}
    split = {"train": [], "test": []}
    for image in images:
        key = "test" if image.name in HOLDOUT else "train"
        path = Path("images", image.name)
        intrinsics = prepare_photo(original / path, model.cameras[image.camera_id], out / path)
        pose = np.eye(4)
        pose[:3, :] = image.cam_from_world().inverse().matrix()
        pose[:3, 1:3] *= -1
        split[key].append({
            "file_path": path.as_posix(), "transform_matrix": pose.tolist(), **intrinsics,
        })

    points = [
        point for point in model.points3D.values()
        if point.error < 2 and sum(element.image_id in train_ids for element in point.track.elements) >= 2
    ]
    assert len(points) >= 100
    if len(points) > 20000:
        rng = np.random.default_rng(42)
        points = [points[i] for i in rng.choice(len(points), 20000, replace=False)]
    with (out / "init.ply").open("w") as stream:
        stream.write(f"ply\nformat ascii 1.0\nelement vertex {len(points)}\n"
                     "property float x\nproperty float y\nproperty float z\n"
                     "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n")
        for point in points:
            stream.write(" ".join(map(str, [*point.xyz, *point.color])) + "\n")
    for key, frames in split.items():
        payload = {"frames": frames}
        if key == "train":
            payload["ply_file_path"] = "init.ply"
        (out / f"transforms_{key}.json").write_text(json.dumps(payload, indent=2))
    result = {
        "source": "BritishMuseumDH/alexanderTheGreat",
        "revision": "76cf74fef0cd62a8e92a34df7926d3faa47d790f",
        "captured": record["captured"], "registered": record["registered"],
        "calibration_points": record["points"],
        "mean_reprojection_px": record["mean_reprojection_px"],
        "initial_points": len(points), "training": len(split["train"]), "test": len(split["test"]),
        "images": {key: [frame["file_path"] for frame in frames] for key, frames in split.items()},
    }
    (out / "split.json").write_text(json.dumps(result, indent=2))
    print({key: value for key, value in result.items() if key != "images"})


if __name__ == "__main__":
    main()
