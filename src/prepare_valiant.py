"""Prepare grouped, reproducible Valiant train/test inputs for Brush."""
import argparse
import json
import os
import shutil
from datetime import datetime
from pathlib import Path

import numpy as np
import pycolmap
from PIL import Image


def metadata(root, image):
    with Image.open(root / "images" / image.name) as photo:
        exif = photo.getexif().get_ifd(34665)
    time = datetime.strptime(exif[36867], "%Y:%m:%d %H:%M:%S")
    return time, float(exif[33434]), image.projection_center()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    root = args.source.resolve()
    target = args.target.resolve()
    target.mkdir(parents=True, exist_ok=True)
    model = pycolmap.Reconstruction(str(root / "sparse/0"))
    ordered = sorted(model.images.values(), key=lambda image: image.name.lower())
    groups = []
    for image in ordered:
        time, exposure, center = metadata(root, image)
        camera = image.name.split("/")[0]
        if (
            not groups
            or groups[-1][0][0] != camera
            or (time - groups[-1][0][1]).total_seconds() > 6
            or np.linalg.norm(center - groups[-1][0][3]) > 0.06
        ):
            groups.append([])
        groups[-1].append((camera, time, exposure, center, image))

    train, test, manifest = [], [], []
    per_camera = {}
    for index, group in enumerate(groups):
        camera = group[0][0]
        local_index = per_camera.get(camera, 0)
        per_camera[camera] = local_index + 1
        split = "test" if local_index % 8 == 4 else "train"
        representative = sorted(group, key=lambda row: row[2])[len(group) // 2][4]
        manifest.append({
            "group": index, "split": split, "camera": camera,
            "representative": representative.name, "images": [row[4].name for row in group],
        })
        (test if split == "test" else train).append(representative)

    def frame(image):
        relative_path = Path("images") / image.name
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            try:
                os.link(root / relative_path, destination)
            except OSError:
                shutil.copy2(root / relative_path, destination)
        camera = model.cameras[image.camera_id]
        assert camera.model == pycolmap.CameraModelId.PINHOLE
        fx, fy, cx, cy = camera.params
        pose = np.eye(4)
        pose[:3, :] = image.cam_from_world().inverse().matrix()
        pose[:3, 1:3] *= -1
        return {
            "file_path": relative_path.as_posix(), "transform_matrix": pose.tolist(),
            "fl_x": fx, "fl_y": fy, "cx": cx, "cy": cy,
            "w": camera.width, "h": camera.height,
        }

    for name, images in (("train", train), ("test", test)):
        payload = {"frames": [frame(image) for image in images]}
        if name == "train":
            payload["ply_file_path"] = "init.ply"
        (target / f"transforms_{name}.json").write_text(json.dumps(payload, indent=2))

    train_ids = {image.image_id for image in train}
    points = [
        point for point in model.points3D.values()
        if point.error < 2 and sum(obs.image_id in train_ids for obs in point.track.elements) >= 3
    ]
    assert points and test and len(train) + len(test) == len(manifest)
    rng = np.random.default_rng(42)
    if len(points) > 40000:
        points = [points[i] for i in rng.choice(len(points), 40000, replace=False)]
    with (target / "init.ply").open("w") as output:
        output.write(
            f"ply\nformat ascii 1.0\nelement vertex {len(points)}\n"
            "property float x\nproperty float y\nproperty float z\n"
            "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n"
        )
        for point in points:
            output.write(" ".join(map(str, [*point.xyz, *point.color])) + "\n")
    split = {"source_photos": len(ordered), "training": len(train), "test": len(test),
             "initial_points": len(points), "groups": manifest}
    (target / "split.json").write_text(json.dumps(split, indent=2))
    print({key: value for key, value in split.items() if key != "groups"})


if __name__ == "__main__":
    main()
