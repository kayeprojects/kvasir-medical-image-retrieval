"""Load display pixels independently of the stored retrieval descriptors."""
import csv
import io
import json
import os
import zipfile
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import urlopen

from PIL import Image

from .dataset import ROOT
from .previews import SIDE, SIZE

MIRROR = "Nousphera/MaTU-30"
INDEX = ROOT / "results/reference/preview_manifest.csv"


@lru_cache(maxsize=1)
def members():
    with INDEX.open(encoding="utf8", newline="") as source:
        return {row["key"]: row for row in csv.DictReader(source)}


def public_preview(key):
    """Check the identity of the original before loading its display derivative."""
    item = members()[key]
    params = urlencode(dict(dataset=MIRROR, config="kvasir_v2", split=item["split"],
                            offset=item["row"], length=1))
    with urlopen("https://datasets-server.huggingface.co/rows?" + params, timeout=10) as response:
        rows = json.load(response)["rows"]
    if not rows:
        raise OSError("Missing preview record.")
    row = rows[0]["row"]
    if row["source_sha256"] != item["sha256"] or Path(row["source_path"]).name != Path(key).name:
        raise OSError("The preview record no longer matches the study image.")
    url = row["image"]["src"]
    host = urlsplit(url)
    if host.scheme != "https" or host.hostname != "datasets-server.huggingface.co":
        raise OSError("Unexpected preview host.")
    with urlopen(url, timeout=10) as response:
        return response.read()


@lru_cache(maxsize=256)
def picture(index, key):
    """Return a display JPEG, retaining the aspect ratio of original archive members."""
    archive = Path(os.environ.get("KVASIR_ARCHIVE", ROOT / "assets/kvasir-v1.zip"))
    sheet_number, offset = divmod(index, SIDE**2)
    sheet = ROOT / f"assets/sheets/{sheet_number:02d}.webp"
    if archive.is_file():
        with zipfile.ZipFile(archive) as source:
            data = source.read("kvasir-dataset/" + key)
    elif sheet.is_file():
        x, y = (offset % SIDE) * SIZE, (offset // SIDE) * SIZE
        with Image.open(sheet) as source:
            tile = source.crop((x, y, x + SIZE, y + SIZE))
            out = io.BytesIO()
            tile.convert("RGB").save(out, "JPEG", quality=93)
            return out.getvalue()
    else:
        data = public_preview(key)
    with Image.open(io.BytesIO(data)) as image:
        image.thumbnail((660, 500), Image.Resampling.LANCZOS)
        out = io.BytesIO()
        image.convert("RGB").save(out, "JPEG", quality=86)
        return out.getvalue()
