"""Offline only. Write dumps into a new local directory outside X-Plane."""

import hashlib
import subprocess
import sys
from pathlib import Path

from check_column import ROOT, SHA, check_overlay

PINNED = {
    "A-fac7.dsf": "816fbe7a5d21e58b7dd43bf297e17438c72004d1e2305d6a4a538ba22cc16d7d",
    "B-fac7-str1.dsf": "d423c5ffc75e4145212dec6ea23ce2d170aba3423c12bf612fd3e9cdd3619f26",
    "base.txt": "933057282b3d4d59721b0a8526058c3d0b6784c5913ed00d706abfa859d19159",
}
MESH = "f81f48670f1a7ae62cd1dc41eca8ab7be603f478811ebeaf244428302bb9479e"


def pinned(folder):
    for k, h in PINNED.items():
        if hashlib.sha256((folder / k).read_bytes()).hexdigest() != h:
            raise ValueError(k)


def verify():
    pinned(ROOT)
    sums = ROOT / "SHA256SUMS"
    if (
        hashlib.sha256(sums.read_bytes()).hexdigest()
        != (ROOT / "READY").read_text().strip()
    ):
        raise ValueError("READY mismatch")
    for row in sums.read_text().splitlines():
        sha, name = row.split(maxsplit=1)
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != sha:
            raise ValueError(name)


def decode(tool, source, dest):
    subprocess.run([tool, "--dsf2text", source, dest], check=True)
    if not dest.is_file():
        raise ValueError(source)


def main(tool, output, *tiles):
    verify()
    output.mkdir()
    for name in ("A-fac7", "B-fac7-str1"):
        decode(tool, ROOT / (name + ".dsf"), output / (name + ".txt"))

    overlay = output / "B-fac7-str1.txt"
    check_overlay(output / "A-fac7.txt", overlay)
    print("A=7 facades, B=A+1 string. No simulator installation.", flush=True)
    if not tiles or len(set(tiles)) != len(tiles):
        raise ValueError("Missing or duplicate tile path")
    hashes = [hashlib.sha256(p.read_bytes()).hexdigest() for p in tiles]
    if hashes[0] != SHA or MESH not in hashes or len(set(hashes)) != len(hashes):
        raise ValueError("Expected current Global Airports and base mesh exactly once")
    for i, path in enumerate(tiles):
        if path.name != "+40+141.dsf":
            raise ValueError(path)
        dest = output / f"tile-{i}.txt"
        print(i, path, flush=True)
        decode(tool, path, dest)
        subprocess.run(
            [
                sys.executable,
                "-B",
                ROOT / "check_column.py",
                "other" if i else "global",
                path,
                dest,
                overlay,
            ],
            check=True,
        )
    print(
        "Checked supplied tiles:",
        len(tiles),
        "Verify inventory separately. DO NOT INSTALL.",
    )


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), *(Path(p).resolve() for p in sys.argv[3:]))
