# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional Staff09 delta on a verified integrated project. No donor changes."""

import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOT = "RJSM_A01_StaffLot_asphalt"
EDGE = "RJSM_A01_StaffEdge_staff09"
LIB = Path("PackageSources/modelLib")
SCENE = Path("PackageSources/scene/placement.xml")
NAME = "rjsm-b48-native-m06-g07"


def placement(original, patch):
    doc = ET.fromstring(original)
    lot, edge = ET.fromstring(patch)
    (old,) = [m for m in doc.findall("ProjectedMesh") if m.get("displayName") == LOT]
    assert ET.tostring(old).strip() == ET.tostring(lot).strip()
    assert (
        edge.get("displayName") == EDGE
        and edge.find("SceneryObject/LibraryObject").get("name")
        == "{46DD919A-6607-56A0-BACC-F4790D7995BC}"
    )
    assert edge.find("SceneryObject").attrib == old.find("SceneryObject").attrib
    doc.insert(list(doc).index(old) + 1, edge)
    assert (
        len(doc.findall("ProjectedMesh")) == 39
        and len(doc.findall("SceneryObject")) == 232
    )
    assert sum(m.get("displayName") == EDGE for m in doc.findall("ProjectedMesh")) == 1
    assert len(doc.findall("Polygon")) == 1
    assert (
        sum(
            m.get("name").upper() == "{2FD15761-AEA0-53A7-BC49-FF03CC503D5C}"
            for m in doc.findall("SceneryObject/LibraryObject")
        )
        == 9
    )
    return ET.tostring(doc, encoding="utf-8", xml_declaration=True)


def build(src, base, out):
    from airports.RJSM.export_trials.shared import sums

    out.mkdir()
    shutil.copytree(
        src,
        out / "delta",
        ignore=shutil.ignore_patterns("probe", "__pycache__", ".DS_Store"),
    )
    for k in ["native08.py", "stage_margin.py", "staff09.py", "staff09.md"]:
        shutil.copyfile(HERE / k, out / k)
    updated = placement(
        (base / SCENE).read_bytes(), (src / "project" / SCENE).read_bytes()
    )
    (out / "staff.xml").write_bytes(updated)
    xml = LIB / LOT / (LOT + ".xml")
    assert ET.canonicalize(from_file=base / xml, strip_text=True) == ET.canonicalize(
        from_file=src / "project" / xml, strip_text=True
    )
    (out / "READY").write_text(sums(out) + "\n")


def stage(base, reference, out):
    from native08 import NEW, read, required, sha
    from stage_margin import deps

    assert sha(HERE / "SHA256SUMS") == (HERE / "READY").read_text().strip()
    for row in (HERE / "SHA256SUMS").read_text().splitlines():
        h, k = row.split(maxsplit=1)
        assert sha(HERE / k) == h
    assert sha(base / SCENE) == NEW
    old = base / LIB
    ref = read(reference)
    files = required(old, ET.parse(base / SCENE))
    assert {p.relative_to(base).as_posix(): sha(p) for p in files} == ref.get(
        "sources", ref
    )
    d = HERE / "delta"
    fresh = d / "project" / LIB
    lot, edge = read(d / "projected.json")
    assert (lot["asset"], edge["asset"]) == (LOT, EDGE)
    shared = deps(old, lot)
    replacements = deps(fresh, lot)
    add = deps(fresh, edge)
    assert len(shared) == len(replacements) == len(add) == 8
    out.mkdir()
    for k in ["Project.xml", f"PackageDefinitions/{NAME}.xml", SCENE]:
        (out / k).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(base / k, out / k)
    for p in files:
        if p.parent.name == LOT and p.suffix in (".gltf", ".bin"):
            continue
        q = out / p.relative_to(base)
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, q)
        assert sha(p) == sha(q)
    remap = {}
    for k in replacements | add | {Path(EDGE) / (EDGE + ".xml")}:
        if k in replacements and k.parent.name == "texture":

            def canon(p):
                return re.sub(r"_comp-\d+\.png", "_comp.png", p.name.lower())

            (target,) = [p for p in shared if canon(p) == canon(k)]
            assert sha(old / target) == sha(fresh / k)
            remap[k.name] = target.name
            continue
        q = out / LIB / k
        assert not q.exists()
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(fresh / k, q)
    gltf = out / LIB / LOT / (LOT + "_LOD0.gltf")
    doc = read(gltf)
    for img in doc["images"]:
        img["uri"] = "../texture/" + remap[Path(img["uri"]).name]
    gltf.write_text(json.dumps(doc, indent=2))
    updated = placement(
        (base / SCENE).read_bytes(), (d / "project" / SCENE).read_bytes()
    )
    assert updated == (HERE / "staff.xml").read_bytes()
    (out / SCENE).write_bytes(updated)
    assert len(required(out / LIB, ET.parse(out / SCENE))) == 324
    assert deps(out / LIB, lot) == shared and deps(out / LIB, edge) == add
    print("PASS 39 projected / 232 objects, unchanged lamps and exclusion")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError
    {"stage": stage, "build": build}[sys.argv[1]](
        *(Path(s).resolve() for s in sys.argv[2:])
    )
