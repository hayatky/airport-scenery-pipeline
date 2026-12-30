# /// script
# dependencies = ["shapely>=2.1","numpy>=2","pillow>=12"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build permanent landside extensions, independent of F02."""

import json
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image, ImageDraw, ImageFont
from shapely import LineString, Polygon, box, union_all
from shapely.affinity import rotate, translate

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "ground"))
from generate import PALETTE, T, geo, geometry, save, stroke, xplane  # noqa: E402
from rjsm_inputs import WORK, font_path  # noqa: E402

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=False)

f = WORK / "ground/f"
survey = json.loads((here / "survey.json").read_text())
PALETTE["gravel"] = ((125, 115, 99), 9, 0.89, 18)
shapes = []
base = {}


def add(name, mat, shape, order=0):
    for p in sh.get_parts(
        sh.orient_polygons(
            shape.simplify(0.013) if order or name == "P2Aisles" else shape
        )
    ):
        if p.area > 0.0001:
            assert p.is_valid
            shapes.append((name, mat, p, order))


def pave(name, p, mat="asphalt"):
    base[name] = p.difference(union_all(list(base.values())))
    add(name, mat, base[name])


def rounded(p, r):
    return p.buffer(r, quad_segs=5).buffer(-r, quad_segs=5).simplify(0.015)


def p2(p):
    return translate(rotate(p, 25, origin=(0, 0)), 60, -157)


def pt(u, v):
    return tuple(p2(sh.Point(u, v)).coords[0])


fixed = geometry()
base["F"] = union_all(
    [
        p
        for k, _m, p, _i in fixed
        if k in ("Loop", "P1", "Access", "Walk", "Verge", "Service", "Apron")
    ]
)
main = LineString([(-65, -221), (-28, -212), (-5, -205), (185, -113)])
trunk = LineString([(-21, -91), (-19, -127), (-13, -162), (-5, -205)])
mainroad = stroke(main.coords, 12)
pave("PublicRoad", mainroad)
entry = union_all(
    [
        stroke(trunk.coords, 9),
        Polygon([(-36, -91), (-9, -91), (-15, -106), (-25, -106)]),
        Polygon([(-11, -187), (-2, -187), (7, -200), (-17, -209)]),
    ]
)
pave("TerminalDrive", entry)
staff = Polygon([(-9, -108), (23, -92), (37, -122), (0, -139)])
pave("StaffLot", union_all([staff, stroke([(-19, -119), (-3, -119)], 6.5)]))
add(
    "StaffPaint",
    "white",
    union_all(
        [
            stroke([(i, -112 + i * 0.46), (i + 2, -116.4 + i * 0.46)], 0.1)
            for i in range(0, 24, 3)
        ]
        + [
            stroke([(i, -127 + i * 0.46), (i + 2, -131.4 + i * 0.46)], 0.1)
            for i in range(2, 30, 3)
        ]
    ).intersection(staff),
    3,
)
east = union_all(
    [
        box(73, -21, 137, 15),
        box(81, 14, 115, 19),
        box(68, -29, 137, -22),
        box(64, -26, 77, -13),
        box(127, -25, 137, -14),
        stroke([(52, -25.5), (83, -25.5)], 7.5),
        Polygon([(56, -40), (66, -29), (77, -29), (73, -24), (59, -24)]),
    ]
)
pave("CargoYard", rounded(east, 3))
west = union_all(
    [
        box(-202, -13, -96, 31),
        box(-95, -15, -43, 15),
        box(-115, -13, -88, 15),
        box(-203, -26, -199, 14),
        box(-201, -29, -134, -22),
        box(-162, -26, -151, -10),
        box(-112, -24, -103, -10),
        box(-93, -24, -84, -10),
        box(-60, -21, -51, -8),
        box(-152, -24, -146, -10),
    ]
)
pave("WestYard", rounded(west, 3))
# The south gate leads to an internal cross aisle, not directly to the terminal loop.
lot = p2(Polygon([(0, 0), (116, 0), (116, 57), (108, 64), (18, 64), (18, 55), (0, 55)]))
gate = p2(Polygon([(32, 9), (41, 9), (39, -6), (43, -12), (30, -12), (33, -7)]))
pave("P2Gate", gate.difference(lot))
lanes = [box(0, 5, 116, 11), box(5, 49, 111, 55), box(33, 0, 39, 11)]
for u in range(4, 108, 17):
    lanes.append(box(u, 9, u + 6, 51))
pave("P2Aisles", p2(rounded(union_all(lanes), 1.5)).intersection(lot))
pave("P2Shoulders", lot, "gravel")


# Circulation and wear, with the main road independently switchable.
def dashes(line, a, b, period, size, w):
    return union_all(
        [
            stroke([line.interpolate(i), line.interpolate(min(i + size, b))], w)
            for i in range(a, b, period)
        ]
    )


add(
    "PublicPaint",
    "white",
    union_all(
        [
            dashes(main, 0, 51, 8, 4, 0.15),
            dashes(main, 78, int(main.length), 8, 4, 0.15),
            main.offset_curve(-4.6, join_style="mitre").buffer(
                0.07, cap_style="flat", join_style="mitre"
            ),
            main.offset_curve(4.6, join_style="mitre")
            .buffer(0.07, cap_style="flat", join_style="mitre")
            .difference(union_all([entry, gate]).buffer(1)),
        ]
    ),
    3,
)
add(
    "DrivePaint",
    "white",
    union_all(
        [
            dashes(trunk, 12, 95, 7, 3, 0.13),
            *[
                trunk.offset_curve(d, join_style="mitre")
                .buffer(0.065, cap_style="flat", join_style="mitre")
                .intersection(box(-40, -186, 0, -105))
                for d in (-3.55, 3.55)
            ],
            stroke([(-11, -188), (-7, -187.3)], 0.4),
            *[box(x, -101, x + 0.44, -98) for x in np.arange(-24, -16.6, 0.92)],
        ]
    ).intersection(base["TerminalDrive"]),
    3,
)
add("GateChannel", "gutter", p2(box(32, -8, 41, -7.45)).intersection(base["P2Gate"]), 2)
add(
    "DriveDrain",
    "gutter",
    union_all(
        [
            trunk.offset_curve(d, join_style="mitre")
            .buffer(0.17, cap_style="flat", join_style="mitre")
            .intersection(box(-40, -186, 0, -105))
            for d in (-4.15, 4.15)
        ]
    ),
    1,
)
add(
    "EastPaint",
    "white",
    union_all(
        [
            dashes(LineString([(78, -25.5), (125, -25.5)]), 0, 47, 6, 2, 0.13),
            *[box(85 + 2.5 * i, -20, 85.12 + 2.5 * i, -15) for i in range(12)],
        ]
    ),
    3,
)
add(
    "WestPaint",
    "white",
    union_all(
        [
            *[box(-143 + 2.5 * i, -11, -142.89 + 2.5 * i, -6) for i in range(13)],
            *[box(-89 + 2.5 * i, -12, -88.89 + 2.5 * i, -7) for i in range(6)],
            box(-200, -25.58, -165, -25.42),
        ]
    ),
    3,
)
# Two light wheel paths on the most visible gravel transitions.
add(
    "P2Wear",
    "patch",
    p2(
        union_all(
            [
                box(u, 12, u + 0.42, 48)
                for u in [5, 7, 22, 24, 39, 41, 56, 58, 73, 75, 90, 92, 107, 109]
            ]
        )
    ),
    1,
)
road = union_all(list(base.values()))
test = road.buffer(0.001).buffer(-1.55)
pts = [
    (-60, -219),
    (-10, -180),
    (-21, -110),
    (-40, -91),
    (-146, -55),
    (-97, -52),
    (0, -26),
    (87, -25),
    (110, -14),
    (-130, -3),
    (-170, -7),
    (-65, -11),
    pt(36, -7),
    pt(35, 8),
    pt(108, 35),
]
for part in sh.get_parts(test):
    if all(part.covers(sh.Point(q)) for q in pts):
        break
else:
    raise ValueError(
        [
            q
            for q in pts
            if not max(sh.get_parts(test), key=lambda p: p.area).covers(sh.Point(q))
        ]
    )
for name, g in base.items():
    for other, h in base.items():
        if name != other:
            assert g.intersection(h).area < 1e-5, (name, other)
for k, _m, p, _i in shapes:
    assert p.difference(road).area < 1e-5, (k, p.difference(road).area)
# Geometry is planar in both target inputs. QA tessellation follows the same DEM triangles everywhere.
tiles = []
for x0, x1 in zip(survey["x"], survey["x"][1:], strict=False):
    for y0, y1 in zip(survey["y"], survey["y"][1:], strict=False):
        a, b = (x0, y0), (x1, y1)
        tiles.extend([Polygon([a, (x1, y0), b]), Polygon([a, b, (x0, y1)])])
index = sh.STRtree(tiles)


def tess(p):
    return [
        list(sh.orient_polygons(t).exterior.coords)[:3]
        for t in sh.get_parts(sh.constrained_delaunay_triangles(p))
        if t.area > 1e-6
    ]


def drape(p):
    return [
        tri
        for i in index.query(p, predicate="intersects")
        for tri in tess(p.intersection(tiles[i]))
    ]


batches = {}
placements = []
geojson = []
qa = {}
for name, mat, p, order in shapes:
    key = f"{name}_{mat}"
    batch = batches.setdefault(
        key,
        dict(
            layer=name,
            material=mat,
            priority=order,
            tile_m=PALETTE[mat][1],
            triangles=[],
        ),
    )
    tris = tess(p)
    assert abs(sum(Polygon(t).area for t in tris) - p.area) < 0.00001
    batch["triangles"].extend(tris)
    geojson.append(
        dict(
            type="Feature",
            properties=dict(layer=name, material=mat, priority=order, enabled=False),
            geometry=dict(
                type="Polygon",
                coordinates=[
                    [geo(x, y) for x, y in ring.coords]
                    for ring in [p.exterior, *p.interiors]
                ],
            ),
        )
    )
    qa.setdefault(key, []).extend(drape(p))
for key, v in batches.items():
    placements.append(
        dict(
            name=key,
            layer=v["layer"],
            enabled=False,
            lat=T["lat"],
            lon=T["lon"],
            local_y_true_deg=5,
            priority=v["priority"],
            guid=str(uuid.uuid5(uuid.NAMESPACE_URL, "RJSM/access/" + key)),
            material=v["material"],
            texture_repeat_m=v["tile_m"],
        )
    )
for k, m, p, _i in fixed:
    if k in (
        "Loop",
        "P1",
        "Access",
        "Walk",
        "Verge",
        "Gutter",
        "Patch",
        "Cover",
        "Edge",
        "CrossArrival",
        "CrossDeparture",
        "Bays",
        "Accessible",
        "Bus",
        "Path",
        "Drains",
        "Lanes",
        "Service",
    ):
        if k.startswith("Cross") and m in ("guide", "tactile") and p.centroid.y > -22:
            continue
        qa.setdefault(k + "_" + m, []).extend(drape(p))
# Exact contacts are more useful than idealized road centre points.
edges = {}
for name in ("TerminalDrive", "P2Gate"):
    section = base[name].boundary.intersection(mainroad.boundary.buffer(0.00001))
    ends = sorted([p for piece in sh.get_parts(section) for p in piece.coords])
    edges[name] = dict(
        endpoints=[geo(*ends[0]), geo(*ends[-1])], width_m=round(section.length, 3)
    )
    assert section.length > 5
assert base["P2Gate"].covers(sh.Point(pt(36, -7.7)))
assert not mainroad.intersects(p2(box(29.7, -6.1, 42.3, -5.6)))
for name in (
    "CargoYard",
    "WestYard",
    "TerminalDrive",
    "P2Gate",
    "StaffLot",
    "P2Aisles",
    "P2Shoulders",
):
    projected = union_all([p for k, _, p, _ in shapes if k == name])
    assert projected.difference(base[name]).area < 0.001, (
        name,
        projected.difference(base[name]).area,
    )
save(out / "switch.json", edges)
save(out / "qa_mesh.json", qa)
save(out / "projected.json", placements)
save(out / "mesh.json", dict(site=dict(survey=survey), batches=batches))
save(out / "ground.geojson", dict(type="FeatureCollection", features=geojson))
save(
    out / "network.json",
    dict(
        clear_radius_m=1.55,
        points=pts,
        area_m2={k: v.area for k, v in base.items()},
        switch_edges={
            k: [geo(*p) for p in r]
            for k, r in {
                "west": [main.coords[0]],
                "east": [main.coords[-1]],
            }.items()
        },
    ),
)
furniture = []


def place(asset, x, y, heading=5):
    lon, lat = geo(x, y)
    furniture.append(
        dict(
            asset=asset,
            x=x,
            y=y,
            lon=lon,
            lat=lat,
            local_y_true_deg=heading,
            enabled=False,
        )
    )


for u in [4, 15, 26, 47, 60, 79, 98, 110]:
    place("Tree", *pt(u, -3), u * 3)
for u in range(5, 113, 10):
    place("Tree", *pt(u, 67), u * 2)
for u in (25, 28, 44, 47):
    place("Hedge", *pt(u, -6), 340)
place("P2Portal", *pt(36, -5.9), 340)
for x, y in [
    (-34, -121),
    (-39, -129),
    (-51, -115),
    (-73, -106),
    (-110, -108),
    (-121, -104),
    (-129, -114),
    (-37, -166),
    (-28, -171),
    (-33, -180),
    (-56, -142),
    (-63, -126),
    (-99, -135),
    (-110, -136),
    (-118, -134),
    (15, -110),
    (22, -116),
    (27, -122),
    (37, -147),
    (46, -156),
    (151, -41),
    (149, -34),
    (151, -23),
    (146, -18),
    (12, -156),
]:
    if not road.buffer(3).covers(sh.Point(x, y)):
        place("Tree", x, y, (x * 13) % 360)
for u in (25, 28, 44, 47, 50, 53):
    place("Hedge", *pt(u, -4.8), 340)

for x, y in [
    (-26, -111),
    (-22, -145),
    (-16, -177),
    (74, -30),
    (129, -30),
    (-184, -31),
    (-122, -31),
    (69, -113),
]:
    if not road.buffer(0.6).covers(sh.Point(x, y)):
        place("Lamp", x, y)
save(out / "furniture.json", furniture)
for asset in {p["asset"] for p in furniture} - {"P2Portal"}:
    shutil.copyfile(f / (asset + ".glb"), out / (asset + ".glb"))
tex = out / "textures"
tex.mkdir()
for mat in {p[1] for p in shapes}:
    for path in (f / "textures").glob(mat + "_*.png"):
        shutil.copyfile(path, tex / path.name)
rng = np.random.default_rng(1986)
noise = rng.normal(0, 1, (1024, 1024))
cloud = np.array(
    Image.fromarray(rng.normal(0, 1, (24, 24)).astype("f")).resize(
        (1024, 1024), Image.Resampling.BICUBIC
    )
)


def png(role, pix):
    Image.fromarray(np.clip(pix, 0, 255).astype("uint8")).save(
        tex / f"gravel_{role}.png"
    )


png("BaseColor", np.array([125, 116, 101]) + (noise * 19 + cloud * 9)[:, :, None])
png("Roughness", 227 + noise * 9)
png(
    "Normal",
    np.stack(
        [
            128 + np.gradient(noise, axis=1) * 16,
            128 - np.gradient(noise, axis=0) * 16,
            255 - noise**2 * 1.5,
        ],
        axis=-1,
    ),
)
# The roadside face uses our own typesetting. Do not carry over the P1 text.
atlas = Image.new("RGB", (1024, 1024), (134, 138, 137))
tile = np.array(atlas).astype(float)
tile[:256, :256] = np.clip(
    156
    + noise[:256, :256, None] * 10
    + np.mean(noise[:100, :256], axis=0)[None, :, None] * 45,
    60,
    210,
)
tile[:256, 256:512] = [51, 53, 50]
atlas = Image.fromarray(tile.astype("uint8"))
draw = ImageDraw.Draw(atlas)
font = font_path()
draw.rectangle((0, 512, 125, 1023), fill="#edece4")


def label(y, text, size):
    draw.text(
        (61, y),
        text,
        font=ImageFont.truetype(str(font), size),
        anchor="mm",
        fill="#1656a0",
        stroke_width=1,
    )


label(556, "空港 第2", 24)
for i, ch in enumerate("無料駐車場"):
    label(618 + i * 66, ch, 63)
label(959, "P  ◀", 39)
atlas.save(tex / "Portal_BaseColor.png")
Image.new("RGB", atlas.size, (128, 128, 255)).save(tex / "Portal_Normal.png")
Image.new("L", atlas.size, 198).save(tex / "Portal_Roughness.png")
image = Image.new("RGB", (1260, 800), "#6e8056")
draw = ImageDraw.Draw(image)
for k, p in base.items():
    for g in sh.get_parts(p):
        if g.area < 0.1:
            continue
        for r in [g.exterior, *g.interiors]:
            draw.polygon(
                [(3 * (x + 218), 3 * (36 - y)) for x, y in r.coords],
                fill=(
                    "#a7a7a7"
                    if k == "F"
                    else "#998c79"
                    if k == "P2Shoulders"
                    else "#46484d"
                )
                if r == g.exterior
                else "#6e8056",
            )
for x, y in pts:
    draw.ellipse(
        (3 * (x + 218) - 3, 3 * (36 - y) - 3, 3 * (x + 218) + 3, 3 * (36 - y) + 3),
        fill="orange",
    )
image.save(out / "plan.png")
xplane(out, shapes, None)
tool = Path(sys.argv[2]).resolve()
for source in sorted((out / "xp").glob("*.txt")):
    source.write_text(source.read_text().replace("DIVISIONS 128", "DIVISIONS 256"))
    target = source.with_suffix("") / "Earth nav data/+40+140/+40+141.dsf"
    decoded = source.with_suffix(".decoded")
    for args in [("--text2dsf", source, target), ("--dsf2text", target, decoded)]:
        subprocess.run([tool, *args], check=True, capture_output=True)
    for winding in decoded.read_text().split("BEGIN_WINDING")[1:]:
        coords = [
            tuple(map(float, line.split()[1:3]))
            for line in winding.split("END_WINDING")[0].splitlines()
            if line.startswith("POLYGON_POINT ")
        ]
        if not Polygon(coords).is_valid:
            raise ValueError(source)
