# SPDX-License-Identifier: GPL-3.0-or-later
"""Copy only checked ground glTFs and their dependencies into a fresh project."""

import hashlib
import json
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def reuse(old, new):
    if not __debug__:
        raise RuntimeError("Checks required")
    prefix = "project/PackageSources/modelLib"
    files = json.loads((new.parent / "files.json").read_text())
    src = old / prefix
    dst = new / prefix
    assert not list(dst.glob("*/*.gltf")) and not (dst / "texture").exists()
    for k, h in files.items():
        assert sha(new / k) == h, k
        if k.startswith(("projected/", "maps/", "project/PackageSources/")) or k in {
            "street.json",
            "projected.json",
            "asobo.py",
            "export_projected.py",
        }:
            assert sha(old / k) == h, k
    assets = {p.parent.name for p in dst.glob("*/*.xml")} - {"RJSM_Terminal"}
    assert len(assets) == 47 and all(
        a.startswith(("RJSM_F02_", "RJSM_A01_")) for a in assets
    )
    copies = set()
    for asset in assets:
        folder = src / asset
        for gltf in folder.glob("*.gltf"):
            copies.add(gltf)
            doc = json.loads(gltf.read_text(encoding="utf-8-sig"))
            for key, suffix, location in (
                ("buffers", ".bin", folder),
                ("images", ".png", src / "texture"),
            ):
                for item in doc[key]:
                    path = (folder / unquote(item["uri"])).resolve()
                    assert (
                        path.parent == location
                        and path.suffix.lower() == suffix
                        and "rjsm_terminal_" not in path.name.lower()
                    )
                    copies.add(path)
                    if key == "images":
                        copies.add(path.with_suffix(".png.xml"))
    counts = [
        sum(p.suffix.lower() == ext for p in copies)
        for ext in (".gltf", ".bin", ".png", ".xml")
    ]
    if counts != [65, 65, 58, 58]:
        raise ValueError(counts)
    for path in sorted(copies):
        target = dst / path.relative_to(src)
        target.parent.mkdir(exist_ok=True)
        with path.open("rb") as s, target.open("xb") as t:
            shutil.copyfileobj(s, t)
        assert sha(path) == sha(target)
    print("Ground only, SHA checked:", counts)


if __name__ == "__main__":
    reuse(*[Path(s).resolve() for s in sys.argv[1:]])
