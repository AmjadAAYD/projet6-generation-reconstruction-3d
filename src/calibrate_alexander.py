"""Calibrate the British Museum Alexander portrait using the published object masks."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
import pycolmap


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source, out = args.dataset.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    images, masks, models = (out / name for name in ("images", "masks", "models"))
    for directory in (images, masks, models):
        directory.mkdir(exist_ok=True)
    paths = sorted((source / "images").glob("*.JPG"))
    assert len(paths) == 57
    for path in paths:
        destination = images / path.name
        mask_path = masks / (path.name + ".png")
        if destination.exists() and mask_path.exists():
            continue
        with Image.open(path) as raw, Image.open(source / "masks" / (path.stem + "_mask.png")) as raw_mask:
            assert raw.getexif().get(274) == 6 and raw.size == raw_mask.size
            photo = ImageOps.exif_transpose(raw).convert("RGB")
            mask = raw_mask.convert("L").transpose(Image.Transpose.ROTATE_270)
            photo.thumbnail((1700, 1700), Image.Resampling.LANCZOS)
            mask = mask.resize(photo.size, Image.Resampling.NEAREST).point(lambda value: 255 if value >= 128 else 0)
            fraction = (np.asarray(mask) != 0).mean()
            assert 0.02 < fraction < 0.65, (path, fraction)
            flattened = Image.composite(photo, Image.new("RGB", photo.size, (220, 220, 220)), mask)
            flattened.save(destination, quality=95)
            mask.save(mask_path)

    db = out / "database.db"
    if db.is_file():
        db.unlink()
    reader = pycolmap.ImageReaderOptions(camera_model="SIMPLE_RADIAL", mask_path=str(masks))
    extraction = pycolmap.FeatureExtractionOptions(num_threads=6, use_gpu=False)
    pycolmap.extract_features(db, images, camera_mode=pycolmap.CameraMode.SINGLE,
                             reader_options=reader, extraction_options=extraction,
                             device=pycolmap.Device.cpu)
    matching = pycolmap.FeatureMatchingOptions(use_gpu=False, num_threads=6, guided_matching=True)
    pycolmap.match_exhaustive(db, matching_options=matching, device=pycolmap.Device.cpu)
    options = pycolmap.IncrementalPipelineOptions(num_threads=8, random_seed=42, multiple_models=True)
    reconstructions = pycolmap.incremental_mapping(db, images, models, options)
    if not reconstructions:
        raise RuntimeError("COLMAP did not find a connected reconstruction")
    model_index, model = max(reconstructions.items(), key=lambda item: item[1].num_reg_images())
    result = {"registered": model.num_reg_images(), "captured": len(paths),
              "points": model.num_points3D(), "mean_reprojection_px": model.compute_mean_reprojection_error(),
              "model": model_index, "registered_images": sorted(im.name for im in model.images.values())}
    (out / "calibration.json").write_text(json.dumps(result, indent=2))
    print(result, flush=True)


if __name__ == "__main__":
    main()
