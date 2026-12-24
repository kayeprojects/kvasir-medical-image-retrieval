"""Reconstruct the three visual descriptors using the original resize and weights."""
import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import time
import zipfile

import numpy as np
from PIL import Image
import torch
from torchvision.models import resnet50

from .dataset import partition

WEIGHTS_SHA = "11ad3fa62ca79e40addfd354a8ec4b7c75143b3038b8d2a807fbc68deab379ca"


def hsv_features(image):
    """Measure joint colour frequencies and the three marginal distributions."""
    pixels = np.asarray(image.convert("HSV")).reshape(-1, 3)
    bins = (16, 8, 8)
    joint = np.histogramdd(pixels, bins=bins, range=[(0, 256)] * 3)[0].ravel()
    marginal = np.concatenate([np.histogram(pixels[:, i], n, (0, 256))[0]
                               for i, n in enumerate(bins)])
    def normalize(hist):
        v = hist.astype(np.float32)
        v /= v.sum()
        return v / np.linalg.norm(v)
    return normalize(joint), normalize(marginal)


def extract(archive, weights, output, previews=None):
    keys, query = partition()
    if hashlib.sha256(weights.read_bytes()).hexdigest() != WEIGHTS_SHA:
        raise ValueError("Expected the official ResNet-50 ImageNet-1K V2 checkpoint")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.set_num_threads(min(6, torch.get_num_threads()))
    model = resnet50(weights=None)
    model.load_state_dict(torch.load(weights, map_location="cpu", weights_only=True))
    model.fc = torch.nn.Identity()
    model.eval().requires_grad_(False).to(device)
    mean = torch.tensor([.485, .456, .406], device=device).view(1, 3, 1, 1)
    std = torch.tensor([.229, .224, .225], device=device).view(1, 3, 1, 1)
    joint, marginal, embeddings, hashes = [], [], [], []
    output.mkdir(exist_ok=True, parents=True)
    if previews:
        previews.mkdir(exist_ok=True, parents=True)
    started = time.perf_counter()
    with zipfile.ZipFile(archive) as data, torch.inference_mode():
        members = [p for p in data.namelist() if p.lower().endswith((".jpg", ".jpeg", ".png"))]
        if sorted(members) != sorted("kvasir-dataset/" + k for k in keys):
            raise ValueError("Archive does not match the Kvasir v1 manifest")
        for start in range(0, len(keys), 32):
            batch = []
            for i in range(start, min(start + 32, len(keys))):
                raw = data.read("kvasir-dataset/" + keys[i])
                hashes.append(hashlib.sha256(raw).hexdigest())
                with Image.open(io.BytesIO(raw)) as original:
                    image = original.convert("RGB").resize((224, 224), Image.Resampling.BILINEAR)
                if previews:
                    image.resize((144, 144)).save(previews / f"{i}.jpg", quality=78)
                a, b = hsv_features(image)
                joint.append(a)
                marginal.append(b)
                batch.append(torch.from_numpy(np.asarray(image, dtype=np.float32) / 255).permute(2, 0, 1))
            x = torch.stack(batch).to(device)
            z = model((x - mean) / std).cpu().numpy()
            embeddings.extend(z / np.maximum(np.linalg.norm(z, axis=1, keepdims=True), 1e-12))
            if len(hashes) % 256 == 0 or len(hashes) == 4000:
                print(len(hashes), round(time.perf_counter() - started, 1), flush=True)
    duplicates = [n for n in Counter(hashes).values() if n > 1]
    if duplicates != [2] * 4 or len(set(hashes)) != 3996 or any(
        len({query[i] for i, value in enumerate(hashes) if value == h}) > 1
        for h, count in Counter(hashes).items() if count > 1
    ):
        raise ValueError("Duplicate audit failed")
    audit = dict(device=device, seconds=time.perf_counter() - started, duplicate_groups=4,
                 cross_split_groups=0, checkpoint_sha256=WEIGHTS_SHA, torch=str(torch.__version__),
                 numpy=np.__version__, pillow=Image.__version__)
    (output / "audit.json").write_text(json.dumps(audit, indent=2))
    np.savez_compressed(output / "features.npz", joint=joint, marginal=marginal,
                        cnn=embeddings, keys=keys, query=query, hashes=hashes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "weights", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--previews", type=Path)
    extract(**vars(parser.parse_args()))

