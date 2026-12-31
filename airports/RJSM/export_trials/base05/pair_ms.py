# SPDX-License-Identifier: GPL-3.0-or-later
"""Select only two already verified SDK project inputs."""

import hashlib
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from airports.RJSM.export_lod_counts import inspect
from airports.RJSM.export_trials.msfs.native08 import required


def merge(root, inputs):
    sources = root / "project/PackageSources"
    dst = sources / "modelLib"
    scene = ET.parse(sources / "scene/placement.xml")
    if len(scene.getroot()) != 4 or any(dst.rglob("*")):
        raise ValueError("fresh pair project required")
    for i, (short, asset, tris) in enumerate(
        [
            ("Arc", "RJSM_B05MainArc", [6096, 3048, 1188, 228]),
            ("West", "RJSM_B05ContextWest", [1008, 624, 324, 252]),
        ]
    ):
        src = inputs[i] / "PackageSources"
        if (src / "scene/placement.xml").read_bytes() != (
            root / f"{short}.xml"
        ).read_bytes():
            raise ValueError("wrong B")
        lib = src / "modelLib"
        names = (
            [f"{asset}/{asset}.xml"]
            + [
                f"{asset}/{asset}_LOD{k}.{ext}"
                for k in range(4)
                for ext in ("gltf", "bin")
            ]
            + [
                f"texture/T_{asset}_Opaque_{slot}.png{ex}"
                for slot in ("ALBD", "COMP", "NORM", "EMIS")
                for ex in ("", ".xml")
            ]
        )
        if {
            p.relative_to(lib).as_posix() for p in lib.rglob("*") if p.is_file()
        } != set(names):
            raise ValueError("unexpected modelLib")
        if [
            inspect(lib / asset / f"{asset}_LOD{k}.gltf")["triangles"] for k in range(4)
        ] != tris:
            raise ValueError("LOD")
        for name in names:
            p = dst / name
            p.parent.mkdir(exist_ok=True, parents=True)
            if p.exists():
                raise ValueError("duplicate")
            shutil.copyfile(lib / name, p)
            if (
                hashlib.sha256(p.read_bytes()).digest()
                != hashlib.sha256((lib / name).read_bytes()).digest()
            ):
                raise ValueError("copy")
    required(dst, scene)
    print("PASS Arc B + West B")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise ValueError("Arc B and West B projects required")
    merge(Path(__file__).resolve().parent, list(map(Path, sys.argv[1:])))
