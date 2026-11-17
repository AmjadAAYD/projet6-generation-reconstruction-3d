"""Package the prepared Alexander inputs and experiment scripts for Colab."""
import argparse
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = (
    "configs/experiment.json",
    "src/train_splats.py",
    "src/evaluate_splats.py",
    "src/train_voxels.py",
    "data/download_modelnet.py",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    inputs = [args.prepared / name for name in (
        "transforms_train.json", "transforms_test.json", "init.ply", "split.json",
    )]
    if not all(path.is_file() for path in inputs):
        parser.error("The prepared Alexander folder must contain camera poses, the split, and init.ply.")
    inputs.extend(path for path in (args.prepared / "images").iterdir() if path.is_file())
    args.archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(args.archive, "w", ZIP_DEFLATED) as bundle:
        for path in inputs:
            bundle.write(path, (Path("dataset") / path.relative_to(args.prepared)).as_posix())
        for relative in SCRIPTS:
            bundle.write(ROOT / relative, "projet/" + relative)
        bundle.writestr("DATA_LICENSE.txt", "Alexander portrait photographs: Daniel Pett, British Museum. "
                        "Processed with museum masks and camera calibration. CC BY-NC-SA 4.0. "
                        "https://github.com/BritishMuseumDH/alexanderTheGreat\n")


if __name__ == "__main__":
    main()
