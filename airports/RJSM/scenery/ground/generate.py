# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy>=2", "pillow>=12", "shapely>=2.1"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""RJSM civil ground. Produce independent terrain overlay sources, never deploy."""

import argparse
import json
import math
import shutil
import subprocess
import uuid
from pathlib import Path

import numpy as np
import shapely as sh
from materials import PALETTE, bake
from shapely import LineString, Polygon, box
from shapely.ops import split

HERE = Path(__file__).resolve().parent
LAYOUT = json.loads((HERE.parents[1] / "layout.json").read_text())
SITE = json.loads((HERE / "site.json").read_text())
T = LAYOUT["terminal"]
GROUND = LAYOUT["ground"]
ANGLE = math.radians(T["heading_deg"])
C, S = math.cos(ANGLE), math.sin(ANGLE)


def local(x, y):
    a, b, _ = T["origin_enu_m"]
    return (x - a) * C - (y - b) * S, (x - a) * S + (y - b) * C


def geo(x, y):
    return round(T["lon"] + (x * C + y * S) / 84512, 10), round(
        T["lat"] + (y * C - x * S) / 111048, 10
    )


def stroke(points, width):
    return LineString(points).buffer(
        width / 2, cap_style="flat", join_style="mitre", quad_segs=4
    )


def curve(a, b, c, d):
    return [
        tuple(
            (1 - t) ** 3 * i
            + 3 * t * (1 - t) ** 2 * j
            + 3 * t * t * (1 - t) * k
            + t**3 * last
            for i, j, k, last in zip(a, b, c, d, strict=True)
        )
        for t in np.linspace(0, 1, 25)
    ]


def geometry():
    features = []

    def add(group, mat, shape, order=0):
        if shape.is_empty:
            raise ValueError(group)
        for poly in sh.get_parts(sh.orient_polygons(shape)):
            if poly.area < 0.00001 or not poly.is_valid:
                raise ValueError((group, poly))
            features.append((group, mat, poly, order))

    apron = GROUND["apron"]
    add("Apron", "slabs", Polygon(apron["pavement_local_m"]))
    add("Service", "asphalt", box(-96, 15, 96, 31))
    a8 = [
        local(*p) for p in next(t for t in GROUND["taxiways"] if t["id"] == "A8")["xy"]
    ]
    add("A8", "asphalt", stroke(a8[-4:], 23).difference(box(-100, 0, 100, 180)))
    for stand, x in apron["stands_local_x_m"].items():
        stop = SITE["stops_y_m"][stand]
        end = stop[0] - 0.6
        start = x - 24
        turn = curve((start, 168), (x - 2, 168), (x + 13, 159), (x + 8, 146))
        lead = [*turn, (x, 134), (x, end)]
        if stand == "3":
            lead = [*curve(a8[-3], (-55, 175), (-55, 170), (x, 157)), (x, end)]
        for mat, w, order in [("black", 0.34, 3), ("yellow", 0.17, 4)]:
            add("Lead" + stand, mat, stroke(lead, w), order)
            for y in stop:
                add(
                    "Stop" + stand,
                    mat,
                    box(x - 1.65 - w / 2, y - w / 2, x + 1.65 + w / 2, y + w / 2),
                    order + 2,
                )
    add("Spine", "yellow", stroke([*a8[-4:], (-18, 168), (42, 168)], 0.18), 4)
    zone = Polygon([(12, 51), (28, 51), (28, 40), (21, 40), (12, 47)])
    add("BridgePaint", "red", stroke(zone.exterior.coords, 0.19), 3)
    for x in range(14, 38, 2):
        stripe = stroke([(x, 40), (x - 10, 51)], 0.115).intersection(zone)
        if stripe.area > 0.02:
            add("BridgePaint", "red", stripe, 3)
    for y in (20, 26):
        add("ServiceLines", "white", box(-96, y, 96, y + 0.12), 2)
    for x in range(-95, 95, 5):
        add("ServiceLines", "white", box(x, 22.95, x + 2.5, 23.05), 2)

    p1 = Polygon([local(*p) for p in GROUND["parking"][0]["xy"]])
    road = LineString([local(*p) for p in GROUND["roads"][0]["xy"]])
    roadbed = road.buffer(5.5, quad_segs=5)
    add("Loop", "asphalt", roadbed.difference(p1))
    add("P1", "asphalt", p1)
    walk = box(-81, -20.87, 50, -15).difference(box(-33, -21, 33, -14))
    add("Walk", "walk", walk, 1)
    islands = box(-128, -35.35, 42, -31)

    crossings = SITE["crossings_x_m"]
    holes = sh.union_all([box(x - 2.1, -36, x + 2.1, -15) for x in crossings.values()])
    add("Verge", "grass", islands.difference(holes), 1)
    add(
        "Access",
        "asphalt",
        sh.union_all([box(-151, -61, -131, -48), box(41, -48, 59, -40)]).difference(
            sh.union_all([p1, roadbed])
        ),
        1,
    )
    for y in (-20.87, -31):
        add(
            "Kerb",
            "curb",
            box(-80, y - 0.11, 42, y + 0.11)
            .difference(holes)
            .difference(box(-33, -21, 33, -20)),
            3,
        )
        add(
            "Edge",
            "white",
            box(
                -80,
                y + (0.24 if y == -31 else -0.36),
                42,
                y + (0.36 if y == -31 else -0.24),
            ).difference(holes),
            2,
        )
    for side, x in crossings.items():
        group = "Cross" + side.title()
        add(group, "walk", box(x - 2, -35.35, x + 2, -31), 2)
        for i in range(10):
            y = -30.73 + i * 0.92
            add(group, "white", box(x - 2, y, x + 2, y + 0.45), 3)
        sign = 1 if x > 0 else -1
        u = x + 0.65 * sign
        add(group, "walk", box(x - 2, -21.95, x + 2, -20.864), 2)
        add(group, "tactile", box(u - 1.2, -20.78, u + 1.2, -20.18), 4)
        add(group, "tactile", box(x - 1.8, -31.85, x + 1.8, -31.25), 4)
        add(group, "guide", box(u - 0.15, -20.18, u + 0.15, -15.08), 4)
        add(group, "guide", box(x - 0.15, -35.35, x + 0.15, -31.85), 4)
    for y in (-21.1, -30.82):
        add("Gutter", "gutter", box(-80, y - 0.16, 42, y + 0.16).difference(holes), 1)
    for x in (-54, -29, -4, 24):
        add("Patch", "patch", box(x, -28.8, x + 2.7, -26.1), 1)
        add("Cover", "black", sh.Point(x + 1.35, -27.45).buffer(0.35, quad_segs=10), 2)
        add("Cover", "curb", sh.Point(x + 1.35, -27.45).buffer(0.295, quad_segs=10), 3)
    for x in range(-76, 45, 6):
        if all(abs(x + 1.5 - k) > 3.5 for k in crossings.values()):
            add("Lanes", "white", box(x, -25.53, x + 3, -25.4), 3)

    def row(x, y, n, w, d, identifier):
        bounds = box(x, y - d / 2, x + n * w, y + d / 2)
        if not p1.covers(bounds):
            raise ValueError((identifier, bounds))
        for i in range(n + 1):
            a = x + w * i
            for dx in (-0.14, 0.14) if identifier == "Bays" else (0,):
                add(
                    identifier,
                    "white",
                    box(a + dx - 0.045, y - d / 2, a + dx + 0.045, y + d / 2),
                    3,
                )
        add(identifier, "white", box(x, y - d / 2, x + w * n, y - d / 2 + 0.1), 3)

    for x, y, n in SITE["parking_rows"]:
        row(x, y, n, 2.5, 5, "Bays")
    add("Accessible", "blue", box(-13, -41.5, 4.5, -35.5), 2)
    row(-13, -38.5, 5, 3.5, 6, "Accessible")
    row(-13, -62, 5, 3.25, 13, "Bus")
    add("Path", "walk", box(-17.4, -82, -14.6, -35.35), 1)
    add("CrossArrival", "walk", box(14, -41.5, 18, -35.35), 2)
    for x in range(-74, 45, 8):
        if min(abs(x - k) for k in crossings.values()) < 3:
            continue
        add("Drains", "black", box(x, -21.26, x + 0.58, -20.94), 3)
        for i in range(9):
            add(
                "Drains",
                "curb",
                box(x + 0.06 * i, -21.26, x + 0.06 * i + 0.031, -20.94),
                4,
            )
    return features


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")


def export(out, features):
    records = []
    meshes = {}
    for name, mat, poly, order in features:
        rings = [
            [geo(x, y) for x, y in ring.coords]
            for ring in [poly.exterior, *poly.interiors]
        ]
        records.append(
            dict(
                type="Feature",
                properties=dict(
                    layer=name, material=mat, priority=order, enabled=False
                ),
                geometry=dict(type="Polygon", coordinates=rings),
            )
        )
        batch = meshes.setdefault(
            f"{name}_{mat}",
            dict(
                layer=name,
                material=mat,
                priority=order,
                tile_m=PALETTE[mat][1],
                triangles=[],
            ),
        )
        parts = [poly]
        if poly.bounds[1] < 0 and poly.bounds[3] > -100:
            xs = SITE["survey"]["x"].copy()
            if name in ("Kerb", "Verge", "Walk"):
                xs.extend(
                    x + d
                    for x in SITE["crossings_x_m"].values()
                    for d in (-3.25, -2, 2, 3.25)
                )
            for axis, values in [(0, sorted(xs)), (1, SITE["survey"]["y"])]:
                for value in values:
                    section = (
                        box(-400, -400, value, 400)
                        if axis == 0
                        else box(-400, -400, 400, value)
                    )
                    parts = [
                        p
                        for item in parts
                        for p in (
                            [item]
                            if not item.bounds[axis] < value < item.bounds[axis + 2]
                            else [item.intersection(section), item.difference(section)]
                        )
                    ]
            grid = SITE["survey"]
            for x0, x1 in zip(grid["x"][:-1], grid["x"][1:], strict=True):
                for y0, y1 in zip(grid["y"][:-1], grid["y"][1:], strict=True):
                    if (
                        x0 >= poly.bounds[2]
                        or x1 <= poly.bounds[0]
                        or y0 >= poly.bounds[3]
                        or y1 <= poly.bounds[1]
                    ):
                        continue
                    diag = LineString([(x0, y0), (x1, y1)])
                    parts = [
                        piece
                        for item in parts
                        for piece in (
                            split(item, diag).geoms if item.intersects(diag) else [item]
                        )
                    ]
        area = 0
        for part in parts:
            for face in sh.get_parts(sh.constrained_delaunay_triangles(part)):
                if face.area < 1e-7:
                    continue
                area += face.area
                batch["triangles"].append(
                    list(sh.orient_polygons(face).exterior.coords)[:3]
                )
        if abs(poly.area - area) > 1e-5:
            raise ValueError((name, area, poly.area))
    save(out / "ground.geojson", dict(type="FeatureCollection", features=records))
    save(out / "mesh.json", dict(site=SITE, batches=meshes))
    placement = []
    for key, batch in meshes.items():
        placement.append(
            dict(
                name=key,
                layer=batch["layer"],
                enabled=False,
                lat=T["lat"],
                lon=T["lon"],
                local_y_true_deg=T["heading_deg"],
                priority=batch["priority"],
                guid=str(uuid.uuid5(uuid.NAMESPACE_URL, "RJSM/ground/" + key)),
                material=batch["material"],
                texture_repeat_m=batch["tile_m"],
            )
        )
    save(out / "projected.json", placement)
    furniture = []
    for start, end in [(-79, -19), (-13, 13), (19, 41)]:
        for x in range(start, end, 2):
            lon, lat = geo(x + 1, -35.05)
            furniture.append(
                dict(
                    asset="WaveRail",
                    lon=lon,
                    lat=lat,
                    x=x + 1,
                    y=-35.05,
                    local_y_true_deg=T["heading_deg"],
                    enabled=False,
                )
            )
    for y in (-20.87, -31):
        for x in range(-80, 42):
            if y > -25 and -33 <= x < 33:
                continue
            if min(abs(x + 0.5 - k) for k in SITE["crossings_x_m"].values()) < 3:
                continue
            lon, lat = geo(x + 0.5, y)
            furniture.append(
                dict(
                    asset="KerbBlock",
                    lon=lon,
                    lat=lat,
                    x=x + 0.5,
                    y=y,
                    local_y_true_deg=T["heading_deg"],
                    enabled=False,
                )
            )

    def instance(name, x, y):
        lon, lat = geo(x, y)
        furniture.append(
            dict(
                asset=name,
                lon=lon,
                lat=lat,
                x=x,
                y=y,
                local_y_true_deg=T["heading_deg"],
                enabled=False,
            )
        )

    lamps = (-116, -84, -52, -20, 12, 36)
    for x in range(-124, 40, 8):
        if (
            x not in lamps
            and min(abs(x - k) for k in SITE["crossings_x_m"].values()) > 3
        ):
            instance("Tree", x, -32.9)
        for offset in (2, 5.3):
            if min(abs(x + offset - k) for k in SITE["crossings_x_m"].values()) > 3.6:
                instance("Hedge", x + offset, -31.95)
    for x in lamps:
        instance("Lamp", x, -33.98)
    instance("ParkingSign", -131, -47)
    furniture[-1]["local_y_true_deg"] = (T["heading_deg"] + 90) % 360
    for x in SITE["crossings_x_m"].values():
        instance("Ramp", x, -21.407)
    save(out / "furniture.json", furniture)


def xplane(out, features, dsftool):
    xp = out / "xp"
    xp.mkdir()
    for layer in sorted({f[0] for f in features}):
        target = xp / layer
        nav = target / "Earth nav data" / "+40+140"
        nav.mkdir(parents=True)
        lines = [
            "A",
            "800",
            "DSF2TEXT",
            "",
            "DIVISIONS 128",
            "PROPERTY sim/planet earth",
            "PROPERTY sim/overlay 1",
            "PROPERTY sim/west 141",
            "PROPERTY sim/east 142",
            "PROPERTY sim/south 40",
            "PROPERTY sim/north 41",
        ]
        selected = [f for f in features if f[0] == layer]
        defs = sorted({(m, i) for _, m, _, i in selected})
        for mat, priority in defs:
            tile = PALETTE[mat][1]
            tex = mat + "_BaseColor.png"
            shutil.copyfile(out / "textures" / tex, target / tex)
            (target / f"{mat}.pol").write_text(
                f"A\n850\nDRAPED_POLYGON\nTEXTURE {tex}\nSCALE {tile} {tile}\nLAYER_GROUP {'taxiways' if priority < 2 else 'markings'} {priority if priority < 2 else priority - 3}\n"
            )
            lines.append(f"POLYGON_DEF {mat}.pol")
        for _, mat, poly, priority in selected:
            lines.append(
                f"BEGIN_POLYGON {defs.index((mat, priority))} {T['heading_deg']} 2"
            )
            for ring in [poly.exterior, *poly.interiors]:
                lines.append("BEGIN_WINDING")
                for x, y in list(ring.coords)[:-1]:
                    lon, lat = geo(x, y)
                    lines.append(f"POLYGON_POINT {lon:.10f} {lat:.10f}")
                lines.append("END_WINDING")
            lines.append("END_POLYGON")
        src = xp / f"{layer}.txt"
        src.write_text("\n".join(lines) + "\n")
        if dsftool:
            dsf = nav / "+40+141.dsf"
            restore = xp / f"{layer}.decoded"
            for args in [("--text2dsf", src, dsf), ("--dsf2text", dsf, restore)]:
                subprocess.run([dsftool, *args], check=True, capture_output=True)
            recovered = restore.read_text()
            for winding in recovered.split("BEGIN_WINDING")[1:]:
                pts = [
                    tuple(map(float, line.split()[1:3]))
                    for line in winding.split("END_WINDING")[0].splitlines()
                    if line.startswith("POLYGON_POINT ")
                ]
                if len(set(pts)) < 3 or not Polygon(pts).is_valid:
                    raise ValueError((layer, pts))
            if recovered.count("BEGIN_POLYGON ") != len(selected):
                raise ValueError(layer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    parser.add_argument("--dsftool", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    shapes = geometry()
    export(args.out, shapes)
    bake(args.out / "textures")
    from materials import street_atlas

    street_atlas(args.out / "textures")
    xplane(args.out, shapes, args.dsftool)
    print(len(shapes), "polygons")
