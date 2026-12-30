# /// script
# dependencies=["shapely>=2.1"]
# ///
"""Replace the MS02 margin only. Input is the P1 directory, not the whole airfield."""

import json
import shutil
import sys
from pathlib import Path

from shapely import (
    Polygon,
    constrained_delaunay_triangles,
    get_parts,
    orient_polygons,
    union_all,
)

src, out = map(Path, sys.argv[1:])
out.mkdir()
m = out / "p1/msfs"
old = "RJSM_MS02_P1Margin_margin"
new = "RJSM_F02_P1Margin_asphalt"
rows = json.loads((src / "msfs/projected.json").read_text())
r = rows[-1]
assert r["asset"] == old and len(rows) == 27 and rows[0]["name"] == "Loop_asphalt"
assert (src / "msfs/export_projected.py").read_bytes() == (
    Path(__file__).resolve().parents[3] / "export_projected.py"
).read_bytes()
shutil.copytree(
    src / "msfs",
    m,
    ignore=shutil.ignore_patterns("probe", "P1Margin.glb", "RJSM_MS02_margin_*.png"),
)


def footprint(tris):
    return union_all([Polygon([a[:2] for a in t]) for t in tris])


before = footprint(json.loads((src / "triangles.json").read_text()))
west, south = sorted(get_parts(before), key=lambda g: g.bounds[0])
# Reuse the two points on the straight outer edge of Loop. Keep west exactly.
a = max(south.exterior.coords, key=lambda p: p[1])
b = min(south.exterior.coords, key=lambda p: abs(p[0] + 9.641))
assert abs(a[0] - 1.784) < 0.01 and abs(b[1] + 92.602) < 0.01
x = -16.35
left = (x, a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0]))
patch = Polygon(
    [
        left,
        a,
        (2, -89),
        (2.5, -90.65),
        (0.7, -91.85),
        (-4.7, -94.4),
        (-8.1, -96.25),
        (-10.75, -98.2),
        (-12.65, -99.85),
        (-13.65, -99.85),
        (-15.1, -97.15),
    ]
)
assert patch.is_valid and patch.area < south.area
assert patch.difference(south.buffer(0.001)).bounds[2] < -9.6
triangles = [
    [[x, y, x / 8, y / 8] for x, y in t.exterior.coords[:-1]]
    for g in [patch, west]
    for t in get_parts(orient_polygons(constrained_delaunay_triangles(g)))
]
assert footprint(triangles).symmetric_difference(union_all([patch, west])).area < 1e-6
print(
    "south old/new/added/removed, west unchanged (m2)",
    south.area,
    patch.area,
    patch.difference(south).area,
    south.difference(patch).area,
    west.area,
)
r.update(
    asset=new,
    material="asphalt",
    triangles=len(triangles),
    vertices=len({tuple(v) for t in triangles for v in t}),
)
(m.parent / "triangles.json").write_text(json.dumps(triangles, indent=2))
(m / "projected.json").write_text(json.dumps(rows, indent=2))
lib = m / "project/PackageSources/modelLib"
(lib / old).rename(lib / new)
(lib / new / (old + ".xml")).rename(lib / new / (new + ".xml"))
for p in [lib / new / (new + ".xml"), lib.parent / "scene/placement.xml"]:
    s = p.read_text()
    assert s.count(old) == 1
    p.write_text(s.replace(old, new))
