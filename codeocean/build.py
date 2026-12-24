"""Assemble a portable, offline evaluation capsule from the repository."""
import argparse
from pathlib import Path
import shutil
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def build(destination):
    if destination.exists():
        raise FileExistsError("Choose a new output directory to preserve previous builds")
    for folder in ["code/src", "data/reference", "results"]:
        (destination / folder).mkdir(parents=True)
    for filename in ["__init__", "dataset", "retrieval", "evaluation", "visualization"]:
        shutil.copyfile(ROOT / f"src/{filename}.py", destination / f"code/src/{filename}.py")
    for filename in ["retrieval_metrics.csv", "class_metrics_K10.csv", "split_manifest.csv", "results.json"]:
        shutil.copyfile(ROOT / "results/reference" / filename, destination / "data/reference" / filename)
    for filename in ["features.npz", "audit.json"]:
        shutil.copyfile(ROOT / "assets" / filename, destination / "data" / filename)
    for name in ["run", "requirements.txt"]:
        shutil.copyfile(ROOT / "codeocean" / name, destination / "code" / name)
    (destination / "code/run").chmod(0o755)
    shutil.copyfile(ROOT / "docs/CAPSULE.md", destination / "code/README.md")
    shutil.copyfile(ROOT / "docs/METHODS.md", destination / "code/METHODS.md")
    shutil.copyfile(ROOT / "CITATION.cff", destination / "code/CITATION.cff")
    with zipfile.ZipFile(destination.with_suffix(".zip"), "x", compression=zipfile.ZIP_DEFLATED) as z:
        for file in sorted(destination.rglob("*")):
            path = file.relative_to(destination).as_posix()
            if file.is_dir():
                z.writestr(path + "/", b"")
            elif path == "code/run":
                info = zipfile.ZipInfo(path)
                info.create_system = 3
                info.external_attr = 0o100755 << 16
                z.writestr(info, file.read_bytes())
            else:
                z.write(file, path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    build(parser.parse_args().destination)
