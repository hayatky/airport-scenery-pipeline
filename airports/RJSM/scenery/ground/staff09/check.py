# /// script
# dependencies = ["numpy","shapely>=2.1","pillow"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the two GLBs against the original footprint; emit delta XML only."""

import copy
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ms04"))
from geometry import read

base, out = map(Path, sys.argv[1:])
d = out / "msfs"
first, edge = json.loads((d / "projected.json").read_text())
s = read(base, first["name"], 8)
a = read(d, first["name"], 8)
b = read(d, edge["name"])
diff = s.symmetric_difference(a.union(b)).area
assert (
    diff < 1e-5
    and a.intersection(b).area < 1e-6
    and b.distance(read(base, "StaffPaint_white")) > 14
)
print("difference m2", diff, "intersection m2", a.intersection(b).area)
assert len(list((d / "probe").glob("*/*.gltf"))) == 2
for row in [first, edge]:
    asset = row["asset"]
    path = d / "probe" / asset / (asset + "_LOD0.gltf")
    doc = json.loads(path.read_text())
    assert len(doc["images"]) == 3
    for image in doc["images"]:
        assert Image.open(path.parent / image["uri"]).size == (
            (256, 1024) if row == edge else (1024, 1024)
        )
scene = Path("project/PackageSources/scene/placement.xml")
n = ET.parse(base / scene).find(f"./ProjectedMesh[@displayName='{first['asset']}']")
assert (
    n.find("SceneryObject/LibraryObject").get("name").strip("{}").lower()
    == first["guid"]
)
delta = ET.Element("FSData", version="9.0")
for row in [first, edge]:
    name = row["asset"]
    obj = copy.deepcopy(n)
    obj.set("displayName", name)
    guid = "{" + row["guid"].upper() + "}"
    obj.find("SceneryObject/LibraryObject").set("name", guid)
    delta.append(obj)
    model = ET.Element("ModelInfo", version="1.1", guid=guid)
    ET.SubElement(
        ET.SubElement(model, "LODS"), "LOD", minSize="0", ModelFile=name + "_LOD0.gltf"
    )
    folder = d / "project/PackageSources/modelLib" / name
    folder.mkdir(parents=True)
    ET.ElementTree(model).write(
        folder / (name + ".xml"), encoding="utf-8", xml_declaration=True
    )
(d / scene).parent.mkdir(parents=True)
ET.indent(delta)
ET.ElementTree(delta).write(d / scene, encoding="utf-8", xml_declaration=True)
y, x = np.mgrid[:1024, :256]
dist = -15.5 + (x + 0.5) / 128 + 15.118061065673828 + (0.75 - (y + 0.5) / 128) / 18
for k in ["ALBD", "NORM", "COMP"]:
    before = np.asarray(Image.open(d / "maps" / f"RJSM_A01_asphalt_{k}.png"))[
        (y + 115 * 128) % 1024, (x - 15 * 128 - 64) % 1024, :3
    ]
    after = np.asarray(Image.open(d / "maps" / f"RJSM_A01_staff09_{k}.png"))[:, :, :3]
    assert np.array_equal(before[dist >= 1], after[dist >= 1])
    if k == "ALBD":
        mask = (dist >= 0) & (dist < 0.12) & (y >= 96) & (y < 928)
        print("edge RGB", before[mask].mean(axis=0), after[mask].mean(axis=0))
print("additional bytes", sum(p.stat().st_size for p in (d / "maps").glob("*staff09*")))
