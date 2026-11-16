"""Download the pinned British Museum dataset outside the project repository."""
import argparse
from pathlib import Path
import subprocess

REPOSITORY = "https://github.com/BritishMuseumDH/alexanderTheGreat.git"
REVISION = "76cf74fef0cd62a8e92a34df7926d3faa47d790f"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    if not args.destination.exists():
        subprocess.run(["git", "clone", "--no-checkout", REPOSITORY, str(args.destination)], check=True)
        subprocess.run(["git", "-C", str(args.destination), "checkout", "--detach", REVISION], check=True)
    revision = subprocess.check_output(
        ["git", "-C", str(args.destination), "rev-parse", "HEAD"], text=True
    ).strip()
    if revision != REVISION:
        raise ValueError(f"Expected {REVISION} in {args.destination}, got {revision}")


if __name__ == "__main__":
    main()
