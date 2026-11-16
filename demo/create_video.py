"""Create a short video featuring held-out Valiant renders."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    frames = json.loads((args.prepared / "transforms_test.json").read_text())["frames"]
    # Follow the original Nikon capture order for a consistent image format.
    names = [Path(frame["file_path"]).stem for frame in frames if "/nikon/" in frame["file_path"]]
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    video = cv2.VideoWriter(str(args.destination), cv2.VideoWriter_fourcc(*"mp4v"), 24, (1280, 550))
    if not video.isOpened():
        raise RuntimeError("Unable to open the MP4 encoder")
    heading = ImageFont.load_default(size=25)
    caption = ImageFont.load_default(size=19)
    try:
        for i, name in enumerate(names):
            canvas = Image.new("RGB", (1280, 550), (17, 24, 39))
            draw = ImageDraw.Draw(canvas)
            draw.text((32, 18), "Valiant | Reconstruction 3D par Gaussian Splatting", font=heading, fill="white")
            for x, variant, title in ((32, "full", "Modèle standard"), (654, "compact", "Modèle compact")):
                with Image.open(args.results / f"valiant_{variant}" / "eval_7000" / f"{name}.png") as image:
                    image.thumbnail((594, 398), Image.Resampling.LANCZOS)
                    canvas.paste(image, (x, 82))
                draw.text((x, 485), title, font=caption, fill="white")
            draw.text((32, 518), f"Vue réservée {i + 1}/{len(names)}  |  NVIDIA PPISP, CC BY 4.0", font=caption, fill="#aabacf")
            rgb = np.asarray(canvas)
            for _ in range(36):
                video.write(cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
    finally:
        video.release()


if __name__ == "__main__":
    main()

