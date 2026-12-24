"""Check the Git index for private files before publishing this research app.

This checks staged contents, including notebook attachments and outputs.
It is a file/content policy check, not a general-purpose secret scanner.
"""
import json
from pathlib import PurePosixPath
import re
import subprocess
import sys

ROOT_FILES = {
    ".gitattributes", ".gitignore", "CITATION.cff", "Kvasir_Retrieval.ipynb",
    "README.md", "app.py", "local_gallery.html", "requirements.txt",
    "requirements-rebuild.txt",
}
EXACT_FILES = {
    ".streamlit/config.toml", ".github/workflows/public-files.yml",
    "codeocean/build.py", "codeocean/requirements.txt", "codeocean/run",
    "results/reproduced/comparison.png",
}
EXTENSIONS = {
    "src": {".py"}, "tests": {".py"}, "scripts": {".py"},
    "docs": {".md"}, "results/reference": {".csv", ".json"},
    "results/reproduced": {".csv", ".json"},
}
FORBIDDEN = re.compile(
    r"(?:[A-Za-z]:[\\/](?:Users|Programming)[\\/]|"
    r"(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}|"
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,})", re.I
)


def git(*args):
    return subprocess.check_output(["git", *args])


def inspect():
    errors = []
    files = git("ls-files", "-z").decode().split("\0")
    files = [p for p in files if p]
    for name in files:
        path = PurePosixPath(name)
        allowed = (
            name in ROOT_FILES or name in EXACT_FILES
            or path.suffix in EXTENSIONS.get(path.parent.as_posix(), set())
        )
        if not allowed:
            errors.append(f"{name}: outside the public file list")
            continue
        content = git("show", ":" + name)
        if len(content) > 10 * 1024 * 1024:
            errors.append(f"{name}: exceeds the 10 MiB public file limit")
        if name.endswith(".png"):
            continue
        decoded = content.decode("utf-8-sig")
        if FORBIDDEN.search(decoded):
            errors.append(f"{name}: personal path, email or credential pattern")
        if name.endswith(".ipynb"):
            notebook = json.loads(decoded)
            for i, cell in enumerate(notebook["cells"]):
                if cell.get("attachments"):
                    errors.append(f"{name}: cell {i} has embedded attachments")
                for output in cell.get("outputs", []):
                    media = set(output.get("data", {}))
                    if media - {"text/plain", "text/html", "image/png"}:
                        errors.append(f"{name}: cell {i} has unexpected output media")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Public file check passed for {len(files)} tracked files.")
    return 0


if __name__ == "__main__":
    sys.exit(inspect())
