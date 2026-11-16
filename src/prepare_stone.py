"""Convert the selected, posed public specimen photos for Gaussian Splatting."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
import pycolmap
from PIL import Image


def prepare_photo(photo, camera, destination):
    scale = 800 / max(camera.width, camera.height)
    width, height = round(camera.width * scale), round(camera.height * scale)
    fx = camera.focal_length_x * width / camera.width
    fy = camera.focal_length_y * height / camera.height
    cx = camera.principal_point_x * width / camera.width
    cy = camera.principal_point_y * height / camera.height
    px, py = np.meshgrid(np.arange(width), np.arange(height))
    rays = np.column_stack(((px.ravel() - cx) / fx,
                           (py.ravel() - cy) / fy,
                           np.ones(width * height)))
    coords = camera.img_from_cam(rays).reshape(height, width, 2).astype(np.float32)
    with Image.open(photo) as loaded:
        rgb = np.asarray(loaded.convert("RGB"))
    assert rgb.shape[:2] == (camera.height, camera.width), (photo, rgb.shape, camera)
    corrected = cv2.remap(rgb, coords, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    Image.fromarray(corrected).save(destination, quality=95)
    return {"w": width, "h": height, "fl_x": fx, "fl_y": fy, "cx": cx, "cy": cy}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("prepared", type=Path)
    args = parser.parse_args()
    root = args.source
    out = args.prepared
    (out / "images").mkdir(parents=True, exist_ok=True)
    selection = json.loads((root / "selection.json").read_text())
    model = pycolmap.Reconstruction(str(root / "sparse/0"))
    index = {image.name: image for image in model.images.values()}
    train_ids = set()
    subsets = {"train": [], "test": []}
    for item in selection["images"]:
        relative = Path(item["path"])
        name = relative.relative_to("images").as_posix()
        image = index[name]
        if item["split"] == "train":
            train_ids.add(image.image_id)
        basename = name.replace("/", "__").removesuffix(".png") + ".jpg"
        filepath = Path("images", basename)
        intrinsics = prepare_photo(root / relative, model.cameras[image.camera_id], out / filepath)
        pose = np.eye(4)
        pose[:3, :] = image.cam_from_world().inverse().matrix()
        pose[:3, 1:3] *= -1
        subsets[item["split"]].append({
            "file_path": filepath.as_posix(), "transform_matrix": pose.tolist(), **intrinsics,
        })

    points = [
        point for point in model.points3D.values()
        if point.error < 2 and sum(element.image_id in train_ids for element in point.track.elements) >= 2
    ]
    assert len(points) >= 100
    if len(points) > 40000:
        rng = np.random.default_rng(42)
        points = [points[i] for i in rng.choice(len(points), 40000, replace=False)]

    with (out / "init.ply").open("w") as stream:
        stream.write(f"ply\nformat ascii 1.0\nelement vertex {len(points)}\n"
                     "property float x\nproperty float y\nproperty float z\n"
                     "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n")
        for point in points:
            stream.write(" ".join(map(str, [*point.xyz, *point.color])) + "\n")
    for split, frames in subsets.items():
        payload = {"frames": frames}
        if split == "train":
            payload["ply_file_path"] = "init.ply"
        (out / f"transforms_{split}.json").write_text(json.dumps(payload, indent=2))
    selection.update({"training": len(subsets["train"]), "test": len(subsets["test"]),
                      "initial_points": len(points), "camera_models": sorted({
                          camera.model.name for camera in model.cameras.values()
                      })})
    assert selection["training"] == 78 and selection["test"] == 12
    (out / "split.json").write_text(json.dumps(selection, indent=2))
    print({key: val for key, val in selection.items() if key != "images"})


if __name__ == "__main__":
    main()
