"""Compare Gaussian models on the same images and make a visual summary."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from skimage.metrics import peak_signal_noise_ratio, structural_similarity


def ply_size(path):
    with path.open("rb") as ply:
        for line in ply:
            if line.startswith(b"element vertex "):
                return int(line.split()[-1]), path.stat().st_size
            if line == b"end_header\n":
                break
    raise ValueError(f"No vertex count: {path}")


def compact_gallery(examples, destination):
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.1), layout="constrained")
    for ax, (name, picture) in zip(axes.flat, examples):
        ax.imshow(picture)
        ax.set_title(name)
        ax.set_axis_off()
    fig.savefig(destination, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("--step", default="7000")
    parser.add_argument("--compare", action="store_true", help="Recompute both numeric benchmarks")
    parser.add_argument("--full-dir", type=Path)
    args = parser.parse_args()
    data = json.loads((args.dataset / "transforms_test.json").read_text())
    variants = ("full", "compact") if args.compare else ("compact",)
    directories = {variant: args.results / f"alexander_{variant}" for variant in variants}
    if args.compare and args.full_dir:
        directories["full"] = args.full_dir
    metrics = {variant: [] for variant in variants}
    examples = []
    for i, frame in enumerate(data["frames"]):
        source = args.dataset / frame["file_path"]
        compact_render = None
        stem = source.stem
        for variant in variants:
            render = directories[variant] / f"eval_{args.step}" / (stem + ".png")
            with Image.open(render) as picture:
                prediction = np.asarray(picture.convert("RGB"))
                with Image.open(source) as ref:
                    reference = np.asarray(ref.convert("RGB").resize(picture.size, Image.Resampling.LANCZOS))
            psnr = peak_signal_noise_ratio(reference, prediction, data_range=255)
            ssim = structural_similarity(reference, prediction, data_range=255, channel_axis=-1)
            metrics[variant].append({"image": frame["file_path"], "psnr": float(psnr), "ssim": float(ssim)})
            if variant == "compact":
                compact_render = prediction
        if i in (0, 1, 2, 4, 5, 6):
            examples.append((stem, compact_render))

    summary = {}
    for variant, records in metrics.items():
        ply = directories[variant] / f"export_{args.step}.ply"
        count, bytes_on_disk = ply_size(ply)
        summary[variant] = {"views": len(records), "gaussians": count, "bytes": bytes_on_disk,
                            "psnr": float(np.mean([x["psnr"] for x in records])),
                            "ssim": float(np.mean([x["ssim"] for x in records]))}
    if args.compare:
        summary["reduction_bytes_pct"] = 100 * (1 - summary["compact"]["bytes"] / summary["full"]["bytes"])
    name = "reconstruction_metrics.json" if args.compare else "compact_metrics.json"
    (args.results / name).write_text(json.dumps({"summary": summary, "views": metrics}, indent=2))
    compact_gallery(examples, args.results / "reconstruction.png")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
