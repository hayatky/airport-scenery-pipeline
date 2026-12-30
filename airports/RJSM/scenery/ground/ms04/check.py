# /// script
# dependencies=["numpy","shapely>=2.1","pillow"]
# ///
"""Check the four test folders against the two frozen inputs."""

import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

from geometry import read
from PIL import Image
from shapely import Point, Polygon, union_all

ms02, ms03, out = map(Path, sys.argv[1:])
folders = {}


def load(p):
    return json.loads(p.read_text())


for key, changed, expected in [
    ("p1", "P1Margin", (27, 227, 47, 127)),
    ("p2", "P2Link", (6, 1, 10, 40)),
    ("access", "TerminalDrive_asphalt", (9, 6, 13, 44)),
]:
    base = (ms03 if key == "p1" else ms02) / key / "msfs"
    dest = out / key / "msfs"
    folders[key] = dest
    rows = load(dest / "projected.json")
    orig = load(base / "projected.json")
    idx = 0 if key == "access" else -1
    r = rows[idx]
    assert r["name"] == changed and r["guid"] == orig[idx]["guid"]
    assert [v for v in rows if v != r] == [v for v in orig if v["name"] != changed]
    tris = load(dest.parent / "triangles.json")
    assert r["triangles"] == len(tris)
    geo = read(dest, changed, None if key == "p1" else 8)
    assert (
        geo.is_valid
        and geo.symmetric_difference(
            union_all([Polygon([v[:2] for v in t]) for t in tris])
        ).area
        < 0.001
    )
    bins = list((dest / "probe").glob("*/*.bin"))
    for f in bins:
        if changed not in f.name:
            assert f.read_bytes() == (base / f.relative_to(dest)).read_bytes(), f
    files = [
        p
        for p in dest.rglob("*")
        if p.is_file() and "probe" not in p.relative_to(dest).parts
    ]
    assert (
        len(rows),
        len(load(dest / "furniture.json")),
        len(bins),
        len(files),
    ) == expected
    for p in files:
        if p.name in ["projected.json", changed + ".glb"] or p.name.startswith(
            "RJSM_F02_shoulder_"
        ):
            continue
        old = orig[idx]["asset"]
        before = base / str(p.relative_to(dest)).replace(r["asset"], old)
        assert (
            before.read_bytes().replace(old.encode(), r["asset"].encode())
            == p.read_bytes()
        ), p
    scene = ET.parse(dest / "project/PackageSources/scene/placement.xml").getroot()
    assert len(scene.findall("SceneryObject")) == expected[1]
    assert {e.get("displayName") for e in scene.findall("ProjectedMesh")} == {
        v["asset"] for v in rows
    }
    for suffix in ["ALBD", "NORM", "COMP"]:
        f = (
            dest
            / "maps"
            / (
                "_".join(r["asset"].split("_")[:2])
                + "_"
                + r["material"]
                + "_"
                + suffix
                + ".png"
            )
        )
        with Image.open(f) as im:
            im.verify()
    print(key, expected, "triangles", len(tris), "area", round(geo.area, 4))
p1, p2, access = map(folders.get, ["p1", "p2", "access"])
margin = read(p1, "P1Margin")
loop = read(p1, "Loop_asphalt")
drive = read(access, "TerminalDrive_asphalt")
staff = read(access, "StaffLot_asphalt")
gate = read(p2, "P2Gate_asphalt")
link = read(p2, "P2Link")
for a, b in [
    (margin, loop),
    (margin, drive),
    (margin, staff),
    (loop, drive),
    (link, gate),
    (link, read(p2, "P2Shoulders_gravel")),
]:
    print("overlap", a.intersection(b).area)
    assert a.intersection(b).area < 0.001
for name in ["DrivePaint_white", "DriveDrain_gutter"]:
    assert read(access, name).difference(drive).area < 0.001
assert (
    drive.difference(read(ms02 / "access/msfs", "TerminalDrive_asphalt")).area < 0.001
)
assert margin.bounds[0] > -17
for geom, points in [
    (
        union_all([loop, drive, margin]),
        [(-40, -91), (-21, -91), (-20, -110), (-12, -170), (-6, -194)],
    ),
    (
        union_all([gate, link, read(p2, "P2Aisles_asphalt")]),
        [(97.1, -151.75), (96.46, -149.2), (93, -143)],
    ),
]:
    inside = geom.buffer(0.001).buffer(-1.55)
    assert any(
        all(g.covers(Point(p)) for p in points)
        for g in getattr(inside, "geoms", [inside])
    )
    print("clearance >= 1.55 m at", points)
print("surface geometry PASS")

native = out / "p2-native/msfs"
assert load(native / "projected.json") == load(p2 / "projected.json")[:-1]
scene_path = "project/PackageSources/scene/placement.xml"


def scene_items(folder):
    return [
        ET.tostring(item).strip() for item in ET.parse(folder / scene_path).getroot()
    ]


assert scene_items(native) == scene_items(p2)[:-1]
control_files = [
    p
    for p in native.rglob("*")
    if p.is_file() and "probe" not in p.relative_to(native).parts
]
assert len(control_files) == 38
for p in control_files + list((native / "probe").glob("*/*.bin")):
    if p.name not in ("projected.json", "placement.xml"):
        assert p.read_bytes() == (p2 / p.relative_to(native)).read_bytes()
assert len(list((native / "probe").glob("*/*.bin"))) == 9
print("p2-native PASS: projected 5, placements 1, 9 models/LODs, 38 files")
