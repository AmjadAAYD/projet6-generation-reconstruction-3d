"""Time matched checkpoint-reload and held-out view evaluation jobs."""
import argparse
import json
import os
from pathlib import Path
import statistics
import subprocess
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brush", type=Path)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("results", type=Path)
    parser.add_argument("scratch", type=Path)
    parser.add_argument("--full-dir", type=Path)
    args = parser.parse_args()
    config_file = Path(__file__).resolve().parents[1] / "configs/experiment.json"
    config = json.loads(config_file.read_text(encoding="utf-8-sig"))
    source = args.dataset.resolve()
    results = args.results.resolve()
    work = args.scratch.resolve()
    work.mkdir(parents=True, exist_ok=True)
    frames = json.loads((source / "transforms_test.json").read_text())["frames"]
    rig = work / "evaluation"
    rig.mkdir(exist_ok=True)
    for entry in frames:
        relative = Path(entry["file_path"])
        destination = rig / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if not destination.exists():
            os.link(source / relative, destination)
    (rig / "transforms_test.json").write_text(json.dumps({"frames": frames}))
    # Brush 0.3.0 needs a training transform to enter its evaluation loop.
    # Use one dummy optimizer step with negligible learning rates and refinement disabled.
    command = [str(args.brush.resolve()), str(rig), "--total-steps", "1",
               "--growth-stop-iter", "0", "--refine-every", "999999",
               "--max-resolution", "800", "--max-splats", "1000000",
               "--mean-noise-weight", "0", "--lr-mean", "1e-20", "--lr-mean-end", "1e-20",
               "--lr-coeffs-dc", "0", "--lr-opac", "0", "--lr-scale", "1e-20",
               "--lr-scale-end", "1e-20", "--lr-rotation", "0", "--eval-every", "1"]
    samples = {variant: [] for variant in ("full", "compact")}
    for run in range(4):
        for variant in tuple(samples)[::(1 if run % 2 == 0 else -1)]:
            directory = args.full_dir.resolve() if variant == "full" and args.full_dir else results / f"alexander_{variant}"
            checkpoint = directory / "export_7000.ply"
            initial = rig / "init.ply"
            initial.unlink(missing_ok=True)
            os.link(checkpoint, initial)
            (rig / "transforms_train.json").write_text(json.dumps(
                {"frames": frames[:1], "ply_file_path": "init.ply"}
            ))
            out = work / f"{variant}_{run}"
            start = time.perf_counter()
            output = subprocess.run(
                [*command, "--sh-degree", str(config[f"{variant}_sh_degree"]), "--export-path", str(out)], check=True, capture_output=True,
                text=True, env={**os.environ, "RUST_LOG": "brush_process=info"}
            )
            elapsed = time.perf_counter() - start
            log = output.stdout + output.stderr
            (work / f"{variant}_{run}.log").write_text(log, encoding="utf-8")
            assert "Running evaluation for iteration 1" in log and "warn" not in log.lower()
            assert (out / "export_1.ply").is_file()
            if run:
                samples[variant].append(elapsed)
            print(variant, run, round(elapsed, 3), flush=True)
    report = {"views": len(frames), "protocol": "startup, checkpoint load, one negligible-LR step, held-out view eval, export",
              "seconds": samples,
              "median_seconds": {key: statistics.median(values) for key, values in samples.items()}}
    (results / "evaluation_speed.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
