"""Create low-resolution contact sheets for the educational retrieval viewer."""
import argparse
from pathlib import Path

from PIL import Image

from .dataset import partition

SIZE = 112
SIDE = 10


def assemble(directory, destination):
    destination.mkdir(exist_ok=True, parents=True)
    keys, _ = partition()
    for start in range(0, len(keys), SIDE**2):
        sheet = Image.new("RGB", (SIDE * SIZE, SIDE * SIZE))
        for offset in range(SIDE**2):
            with Image.open(directory / f"{start + offset}.jpg") as preview:
                tile = preview.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
                sheet.paste(tile, (offset % SIDE * SIZE, offset // SIDE * SIZE))
        sheet.save(destination / f"{start // SIDE**2:02d}.webp", quality=72)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("destination", type=Path)
    assemble(**vars(parser.parse_args()))
