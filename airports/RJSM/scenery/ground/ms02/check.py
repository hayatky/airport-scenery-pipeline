# /// script
# dependencies=["shapely>=2.1","numpy","pillow"]
# ///
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from shapely import Polygon, union_all

src, out = map(Path, sys.argv[1:])


def read(p):
    return json.loads(p.read_text())


def nodes(path):
    return [
        ET.tostring(el).strip()
        for el in ET.parse(
            path / "project/PackageSources/scene/placement.xml"
        ).getroot()
    ]


seen = set()
orig = nodes(src)
objects = []
for key in ["p1", "p2", "access"]:
    dest = out / key / "msfs"
    rows = read(dest / "projected.json")
    street = read(dest / "street.json")
    items = read(dest / "furniture.json")
    tris = read(dest.parent / "triangles.json") if key != "access" else []
    new = rows[-1] if tris else None
    assert not tris or new["name"] == ("P1Margin" if key == "p1" else "P2Link")
    assert (len(rows), len(items)) == {"p1": (27, 227), "p2": (6, 1), "access": (9, 6)}[
        key
    ]
    for r in (rows[:-1] if tris else rows) + street:
        p = Path("projected") / (r["name"] + ".glb")
        assert (src / p).read_bytes() == (dest / p).read_bytes()
        seen.add(r["name"])
    for p in (dest / "maps").glob("*.png"):
        if not p.name.startswith("RJSM_MS02_"):
            assert p.read_bytes() == (src / "maps" / p.name).read_bytes()
    for r in rows + street:
        path = (
            dest
            / "probe"
            / r["asset"]
            / (r["asset"] + "_LOD" + str(r.get("lod", 0)) + ".gltf")
        )
        assert path.exists()
        if r != new:
            assert (
                path.with_suffix(".bin").read_bytes()
                == (src / path.relative_to(dest)).with_suffix(".bin").read_bytes()
            )
        for k in ["ALBD", "COMP", "NORM"]:
            assert (
                dest
                / "maps"
                / (
                    "_".join(r["asset"].split("_")[:2])
                    + "_"
                    + r["material"]
                    + "_"
                    + k
                    + ".png"
                )
            ).exists()
    data = nodes(dest)
    if not tris:
        objects.extend(data)
        print("access unchanged")
        continue
    objects.extend(data[:-1])
    assert (
        new["asset"].encode() in data[-1]
        and b'heading="185"' in data[-1]
        and b'alt="0"' in data[-1]
    )
    shapes = [Polygon([a[:2] for a in t]) for t in tris]
    assert abs(sum(s.area for s in shapes) - union_all(shapes).area) < 0.0001
    print(
        key,
        "projected, street LOD, placements",
        len(rows),
        len(street),
        len(items),
        "added m2",
        union_all(shapes).area,
        "min tri",
        min(t.area for t in shapes),
    )
assert sorted(objects) == sorted(orig)
assert seen == {f.stem for f in (src / "projected").glob("*.glb")}
print("unchanged", len(orig), "XML nodes and", len(seen), "GLB + probe binaries")
