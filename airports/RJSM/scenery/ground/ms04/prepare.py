# /// script
# dependencies=["numpy","shapely>=2.1","pillow"]
# ///
"""Separate MS04 inputs, sourced only from original scenery and design coordinates."""

import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np
from geometry import read
from PIL import Image
from shapely import (
    Polygon,
    constrained_delaunay_triangles,
    get_parts,
    orient_polygons,
    union_all,
)

ms02, ms03, out = map(Path, sys.argv[1:])
out.mkdir()


def folder(k):
    return (ms03 if k == "p1" else ms02) / k / "msfs"


loop = read(folder("p1"), "Loop_asphalt", 8)
old = read(folder("p1"), "P1Margin", 8)
drive = read(folder("access"), "TerminalDrive_asphalt", 8)
staff = read(folder("access"), "StaffLot_asphalt", 8)
# Preserve the left fan along the driveway. Round the transition to the service row.
zone = Polygon(
    [
        (-16.35, -90),
        (3.2, -84),
        (3.68, -88.4),
        (3.58, -89.75),
        (3.12, -90.55),
        (0.5, -92.85),
        (-2, -94.65),
        (-5.5, -96.15),
        (-8.3, -97.98),
        (-11.1, -99.95),
        (-12.45, -100.15),
        (-13.65, -99.85),
        (-15.1, -97.15),
        (-16.35, -95.4),
    ]
)
patch = zone.difference(loop)
assert patch.geom_type == "Polygon" and patch.intersection(staff).is_empty
# Same A01 approach to the junction. Remove only the sector already covered by P1.
cut = drive.difference(patch.buffer(0.00001, join_style="mitre"))
cut = max(get_parts(cut), key=lambda p: p.area).simplify(0.00005)
assert cut.symmetric_difference(drive.difference(patch)).area < 0.002
gate = read(folder("p2"), "P2Gate_asphalt", 8)
a, b = map(
    np.array,
    [
        min(gate.exterior.coords, key=lambda p: p[1]),
        max(gate.exterior.coords, key=lambda p: p[0]),
    ],
)
u = (b - a) / np.linalg.norm(b - a)
v = np.array([u[1], -u[0]])


def at(t, offset):
    return (a + b) / 2 + t * v + offset * u


link = Polygon(
    [
        a,
        b,
        at(1.2, 3.98),
        at(2.9, 3.41),
        at(4.2, 2.85),
        at(4.2, -4.95),
        at(2.9, -4.78),
        at(1.2, -4.42),
    ]
)
assert link.is_valid and gate.intersection(link).area < 0.001
print(
    "P1 previous, revised, old and new drive overlap",
    old.area,
    patch.area,
    old.intersection(drive).area,
    patch.intersection(cut).area,
)
print("gate endpoint", at(4.2, -1.05), "length,width", 4.2, 7.8)


def atlas(m):
    # 32 m square. Keep phase with the adjacent F02 asphalt. Narrow curb on a worn shoulder.
    res = 1024
    y, x = np.mgrid[:res, :res].astype("f")
    x = (x + 0.5) / 32 - 20
    y = -76 - (y + 0.5) / 32
    dist = (0.50 * x - 90.9 - y) / 1.118
    # Leave the drive mouth clear. Curve the return around its corner.
    side = (x + 12.15 - 0.37 * (y + 100)) * 0.94
    dist = np.minimum(dist, side) - np.maximum(2 - abs(side - dist), 0) ** 2 / 8
    rng = np.random.default_rng(404)
    wear = rng.normal(0, 0.035, x.shape).astype("f")
    verge = np.clip((dist - 0.2) * 4 + wear, 0, 1)[:, :, None]
    joint = np.mod((x + 0.5 * y) / 1.118, 1.05) < 0.035
    edge = (abs(dist - 0.15) < 0.12)[:, :, None]
    for suffix in ["ALBD", "COMP", "NORM"]:

        def tex(k, tile, suffix=suffix):
            im = np.asarray(
                Image.open(m / "maps" / f"RJSM_F02_{k}_{suffix}.png").convert("RGB")
            )
            return im[
                ((-y / tile % 1) * im.shape[0]).astype(int) % im.shape[0],
                ((x / tile % 1) * im.shape[1]).astype(int) % im.shape[1],
            ].astype("f")

        asphalt = tex("asphalt", 8)
        grass = tex("grass", 6)
        curb = tex("curb", 1)
        if suffix == "ALBD":
            curb *= np.where(joint, 0.64, 0.88)[:, :, None]
            grass = grass * [1.02, 0.93, 0.88]
            asphalt *= 1 - 0.15 * np.exp(-abs(dist) * 3)[:, :, None]
        data = np.where(edge, curb, asphalt + (grass - asphalt) * verge * 0.76)
        if suffix == "NORM":
            vec = data - 127.5
            data = 127.5 + 127.5 * vec / np.linalg.norm(vec, axis=2, keepdims=True)
        image = Image.fromarray(np.clip(data, 0, 255).astype("uint8"))
        if suffix == "ALBD":
            image = image.convert("RGBA")
        image.save(m / "maps" / f"RJSM_F02_shoulder_{suffix}.png")


for k, g, name in [
    ("p1", patch, "P1Margin"),
    ("p2", link, "P2Link"),
    ("access", cut, "TerminalDrive_asphalt"),
]:
    m = out / k / "msfs"
    shutil.copytree(folder(k), m, ignore=shutil.ignore_patterns("probe", name + ".glb"))
    assert (m / "export_projected.py").read_bytes() == (
        Path(__file__).resolve().parents[3] / "export_projected.py"
    ).read_bytes()
    rows = json.loads((m / "projected.json").read_text())
    row = rows[0 if k == "access" else -1]
    assert row["name"] == name
    if k == "p1":
        atlas(m)
        prev = row["asset"]
        new = "RJSM_F02_P1Margin_shoulder"
        row.update(asset=new, material="shoulder", texture_repeat_m=32)
        lib = m / "project/PackageSources/modelLib"
        (lib / prev).rename(lib / new)
        (lib / new / (prev + ".xml")).rename(lib / new / (new + ".xml"))
        for p in [lib / new / (new + ".xml"), lib.parent / "scene/placement.xml"]:
            text = p.read_text()
            assert text.count(prev) == 1
            p.write_text(text.replace(prev, new))

    def vertex(x, y, k=k):
        return (
            [x, y, (x + 20) / 32, (y + 108) / 32] if k == "p1" else [x, y, x / 8, y / 8]
        )

    tris = [
        [vertex(x, y) for x, y in t.exterior.coords[:-1]]
        for t in get_parts(orient_polygons(constrained_delaunay_triangles(g)))
        if t.area > 1e-6
    ]
    assert (
        union_all([Polygon([a[:2] for a in t]) for t in tris])
        .symmetric_difference(g)
        .area
        < 0.001
    )
    row.update(triangles=len(tris), vertices=len({tuple(v) for t in tris for v in t}))
    (m.parent / "triangles.json").write_text(json.dumps(tris, indent=2))
    (m / "projected.json").write_text(json.dumps(rows, indent=2))
    print(k, g.area, g.bounds, len(tris))

# Default P2 control: no polygon across the nominal public-road boundary.
native = out / "p2-native/msfs"
short = out / "p2/msfs"
shutil.copytree(
    short,
    native,
    ignore=shutil.ignore_patterns("RJSM_A01_P2Link_asphalt", "P2Link.glb"),
)
rows = json.loads((native / "projected.json").read_text())
last = rows.pop()
assert last["name"] == "P2Link"
(native / "projected.json").write_text(json.dumps(rows, indent=2))
placement = native / "project/PackageSources/scene/placement.xml"
tree = ET.parse(placement)
scene = tree.getroot()
(item,) = [
    elem
    for elem in scene.findall("ProjectedMesh")
    if elem.get("displayName") == last["asset"]
]
scene.remove(item)
tree.write(placement, encoding="utf-8", xml_declaration=True)
