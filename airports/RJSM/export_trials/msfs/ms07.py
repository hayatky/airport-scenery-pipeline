# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare and stage a Layer-only experiment from the checked MS06 diagnostic."""

import hashlib
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PRIOR = "76ebec92f198bb4d5b090087f42342da33f3b13acf3a71c99c19c04fff95620f"
NAME = "rjsm-b47-ms06-diagnostic"
SCENE = Path("PackageSources/scene/placement.xml")
LAYER = b'    <Attribute name="Layer" guid="{9E2B4C3E-7D84-453F-9DCC-B6498FF46703}" type="UINT32" value="1" />\n'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def patch(data):
    if sha(data) != PRIOR:
        raise ValueError("Expected the original MS06 diagnostic")
    marker = b'    <Attribute name="VegetationScale"'
    changed = data.replace(marker, LAYER + marker)
    polygons = ET.fromstring(changed).findall("Polygon")
    if [len(p.findall("Attribute[@name='Layer']")) for p in polygons] != [
        0,
        1,
        1,
    ] or changed.replace(LAYER, b"") != data:
        raise ValueError("Unexpected Layer difference")
    return changed


def build(src, out):
    from airports.RJSM.export_trials.shared import require_hash, sums

    require_hash(
        src / "SHA256SUMS",
        "3becc38252abc43e652c76c40cee746155c1de69e9b0fe9b041d37701470d30c",
    )
    for line in (src / "SHA256SUMS").read_text().splitlines():
        h, key = line.split(maxsplit=1)
        require_hash(src / key, h)
    data = patch((src / "placement.xml").read_bytes())
    out.mkdir()
    (out / "placement.xml").write_bytes(data)
    for key in ["target.json", "control.json", "diagnosis.json", "inspection.json"]:
        shutil.copyfile(src / key, out / key)
    shutil.copyfile(__file__, out / "ms07.py")
    (out / "windows.md").write_text(
        Path(__file__).with_suffix(".md").read_text().replace("XML_SHA", sha(data))
    )
    sums(out)
    (out / "READY").write_text(sha(data) + "\n")


def inventory(root):
    files = [root / "Project.xml", root / f"PackageDefinitions/{NAME}.xml"]
    files.extend(p for p in (root / "PackageSources").rglob("*") if p.is_file())
    return {p.relative_to(root): sha(p.read_bytes()) for p in files}


def stage(src, out):
    here = Path(__file__).resolve().parent
    for line in (here / "SHA256SUMS").read_text().splitlines():
        h, key = line.split(maxsplit=1)
        if sha((here / key).read_bytes()) != h:
            raise ValueError(key)
    data = patch((src / SCENE).read_bytes())
    if (
        data != (here / "placement.xml").read_bytes()
        or sha(data) != (here / "READY").read_text().strip()
    ):
        raise ValueError("Wrong patch")
    lib = src / "PackageSources/modelLib"
    files = inventory(src)
    if (
        src.resolve() in out.resolve().parents
        or len(files) != 321
        or ET.parse(src / "Project.xml").getroot().get("Name") != NAME
        or len(list(lib.glob("*/*.gltf"))) != 69
        or len(list((lib / "texture").glob("*.png"))) != 66
    ):
        raise ValueError("Expected complete MS06 and independent output")
    out.mkdir()
    for k in files:
        dest = out / k
        dest.parent.mkdir(parents=True, exist_ok=True)
        if k == SCENE:
            dest.write_bytes(data)
        else:
            shutil.copyfile(src / k, dest)
    if inventory(out) != (files | {SCENE: sha(data)}) or inventory(src) != files:
        raise ValueError("Unexpected project changes")
    print("PASS 320 identical files, 2 Layer additions only", sha(data))


if __name__ == "__main__":
    {"build": build, "stage": stage}[sys.argv[1]](*map(Path, sys.argv[2:]))
