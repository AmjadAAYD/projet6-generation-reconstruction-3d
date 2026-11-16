"""Run the full or compact Gaussian Splatting experiment with Brush v0.3.0."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brush", type=Path)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("variant", choices=["full", "compact"])
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    config = json.loads((ROOT / "configs/experiment.json").read_text(encoding="utf-8-sig"))
    out = (args.output or ROOT / "results" / f"alexander_{args.variant}").resolve()
    out.mkdir(parents=True, exist_ok=True)
    steps = str(config["steps"])
    command = [str(args.brush.resolve()), str(args.dataset.resolve()), "--total-steps", steps,
               "--max-resolution", str(config["max_image_size"]), "--max-splats",
               str(config[f"{args.variant}_max_splats"]), "--sh-degree",
               str(config[f"{args.variant}_sh_degree"]), "--growth-stop-iter",
               str(config["densification_end"]), "--eval-every", steps, "--eval-save-to-disk",
               "--export-every", steps, "--export-path", str(out), "--seed", str(config["seed"])]
    start = time.perf_counter()
    subprocess.run(command, check=True, env={**os.environ, "RUST_LOG": "brush_process=info"})
    assert (out / f"export_{steps}.ply").is_file(), "Brush did not export the model"
    (out / "timing.json").write_text(json.dumps({"elapsed_seconds": time.perf_counter() - start}))


if __name__ == "__main__":
    main()
