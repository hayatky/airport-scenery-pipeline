# SPDX-License-Identifier: GPL-3.0-or-later
"""Windows: derive one independent project without touching the MS04 sources."""

import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from clone_ms05 import clone


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(project, out, expected):
    here = Path(__file__).resolve().parent
    for line in (here / "SHA256SUMS").read_text().splitlines():
        h, key = line.split(maxsplit=1)
        if sha(here / key) != h:
            raise ValueError(key)
    patch = here / "placement.xml"
    if (here / "READY").read_text().strip() != expected or sha(patch) != expected:
        raise ValueError("Wrong trial")
    mode = json.loads((here / "inspection.json").read_text())["mode"]
    count = {"diagnostic": 3, "target": 2}[mode]
    scene = ET.parse(patch)
    if [
        len(scene.findall(tag)) for tag in ("Polygon", "ProjectedMesh", "SceneryObject")
    ] != [count, 41, 235]:
        raise ValueError("Unexpected placement")
    for polygon in scene.findall("Polygon")[1:]:
        attrs = polygon.findall("Attribute")
        if len(attrs) != 4 or {
            a.get("name"): a.get("value")
            for a in attrs
            if a.get("name") != "UniqueGUID"
        } != {
            "VegetationScale": "0",
            "VegetationDensity": "0",
            "VegetationFalloff": "0",
        }:
            raise ValueError("Unexpected vegetation properties")
    name = "ms06-" + mode
    clone(project, patch, expected, out)
    for key in ("Project.xml", "PackageDefinitions/rjsm-b47-ms05.xml"):
        p = out / key
        new = out / key.replace("ms05", name)
        data = (
            p.read_bytes()
            .replace(b"ms05", name.encode())
            .replace(b"MS05", name.upper().encode())
        )
        new.write_bytes(data)
        if new != p:
            p.unlink()
    src = project / "PackageSources"
    dst = out / "PackageSources"
    before = {p.relative_to(src): sha(p) for p in src.rglob("*") if p.is_file()}
    after = {p.relative_to(dst): sha(p) for p in dst.rglob("*") if p.is_file()}
    before[Path("scene/placement.xml")] = expected
    if before != after:
        raise ValueError("PackageSources difference")
    print(
        "Checked",
        len(after),
        "source files. Project:",
        ET.parse(out / "Project.xml").getroot().get("Name"),
        "XML:",
        expected,
    )


if __name__ == "__main__":
    stage(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
