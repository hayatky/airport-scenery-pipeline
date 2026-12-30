# /// script
# dependencies = ["numpy","scipy","pillow","shapely>=2.1"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Build unlevelled QA surfaces and compare source elevations to both interpolants."""

import itertools
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ground"))
import numpy as np
import shapely as sh
from PIL import Image, ImageDraw
from rjsm_inputs import WORK
from sample import geo, here, home, spec
from scipy.spatial import Delaunay

root = Path(sys.argv[1])


def read(p):
    return json.loads(p.read_text())


s = read(here.parent / "survey.json")
c = read(home / "scenery/annexes/elevations.json")
rows = read(here / "samples.json")
assert {v["hsrc"] for v in rows.values()} == {"5m（レーザ）"}
for k, v in rows.items():
    x, y = v["x"], v["y"]
    assert geo(x, y) == (v["lon"], v["lat"])
    if k.startswith("E_"):
        assert s["heights"][s["y"].index(y)][s["x"].index(x)] == v["elevation"]


def coarse(x, y, bilinear=False):
    def cell(v, a):
        i = min(
            len(a) - 2, next((i for i, t in enumerate(a[1:]) if v <= t), len(a) - 2)
        )
        return i, min(1, max(0, (v - a[i]) / (a[i + 1] - a[i])))

    i, u = cell(x, s["x"])
    j, v = cell(y, s["y"])
    a, b = s["heights"][j][i : i + 2]
    d, e = s["heights"][j + 1][i : i + 2]
    return (
        a
        + (b - a) * u
        + (d - a) * v
        + (a + e - b - d) * (u * v if bilinear else min(u, v))
    )


data = {}
im = Image.new("RGB", (1350, 810), "#f5f7fa")
draw = ImageDraw.Draw(im)
for index, name in enumerate(("WestGarage", "WestUtility")):
    origin = c[name][0]
    manifest = read(home / "scenery/annexes" / name / "manifest.json")["placement"]
    assert geo(*spec[name][:2]) == (manifest["lon"], manifest["lat"])
    result = data[name] = {}
    for i, key in enumerate(("C", "SW", "SE", "NE", "NW")):
        v = rows[name + "_" + key]
        assert c[name][i] == v["elevation"]
        result[key] = [
            round(h - origin, 3)
            for h in (
                v["elevation"],
                coarse(v["x"], v["y"]),
                coarse(v["x"], v["y"], True),
            )
        ]
    doors = sorted(
        (v["x"], v["y"], v["elevation"] - origin)
        for k, v in rows.items()
        if k.startswith(name + "_door")
    )
    result["doors"] = doors
    result["min_base_cover"] = round(
        0.8 + min(j[0] for j in result.values() if len(j) == 3), 3
    )
    top = 25 + index * 390
    draw.text(
        (90, top),
        name + "   /   north shutter line (m above building datum)",
        fill="#283e55",
        font_size=22,
    )
    x0 = spec[name][0] - spec[name][2] / 2

    def screen(x, z, start=x0, w=spec[name][2], t=top):
        return 95 + 1150 * (x - start) / w, t + 260 - z * 128

    for z in [-0.8, -0.4, 0, 0.4, 0.8, 1.2, 1.6]:
        h = screen(x0, z)[1]
        draw.line(
            (88, h, 1250, h), fill="#bbc6cf" if z else "#445065", width=1 if z else 3
        )
        draw.text((25, h - 10), str(z), fill="#334455", font_size=16)
    for j in range(0, len(doors), 3):
        left, right = doors[j], doors[j + 2]
        draw.line(
            [screen(left[0], left[2] - 0.06), screen(right[0], right[2] - 0.06)],
            fill="#318344",
            width=5,
        )
    draw.line([screen(x, z) for x, y, z in doors], fill="#156cc0", width=4)
    draw.line(
        [screen(x, coarse(x, y) - origin) for x, y, z in doors], fill="#b35038", width=4
    )
    for point_index, (x, _y, z) in enumerate(doors):
        a, b = screen(x, z)
        draw.ellipse((a - 4, b - 4, a + 4, b + 4), fill="#156cc0")
        if point_index % 3 == 1:
            draw.text((a - 18, top + 364), f"{x:.1f}", fill="#445065", font_size=13)
for i, (label, col) in enumerate(
    [
        ("E coarse TIN", "#b35038"),
        ("GSI samples", "#156cc0"),
        ("Candidate seal", "#318344"),
        ("C datum", "#445065"),
    ]
):
    draw.text((648 + 170 * i, 6), label, fill=col, font_size=18)
im.save(root / "sections.png")
for key in ["gate", "drive"]:
    line = sorted(
        [v for k, v in rows.items() if k.startswith(key)], key=lambda v: v["y"]
    )
    data[key] = [
        dict(
            x=round(a["x"], 2),
            y=round(a["y"], 2),
            z=a["elevation"],
            distance_m=round(math.hypot(b["x"] - a["x"], b["y"] - a["y"]), 2),
            grade_percent=None
            if math.hypot(b["x"] - a["x"], b["y"] - a["y"]) < 5
            else round(
                100
                * (b["elevation"] - a["elevation"])
                / math.hypot(b["x"] - a["x"], b["y"] - a["y"]),
                2,
            ),
        )
        for a, b in itertools.pairwise(line)
    ]
for key, tags in {
    "gate6m": ["gate-14.35", "gate-8.35"],
    "gate16m": ["gate-8.35", "gate8"],
    "drive7m": ["drive0", "drive1"],
    "drive107m": ["drive1", "drive9"],
}.items():
    a, b = [rows[k] for k in tags]
    dist = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
    data[key] = dict(
        from_m=a["elevation"],
        to_m=b["elevation"],
        run_m=round(dist, 2),
        chord_percent=round(100 * (b["elevation"] - a["elevation"]) / dist, 2),
    )
(root / "comparison.json").write_text(json.dumps(data, indent=2))
# Preserve the original E diagonal and the additional observed values in separate scenes.
extra = [
    (v["x"], v["y"], v["elevation"])
    for k, v in rows.items()
    if k.startswith(("West", "yard"))
]
grid = [
    (x, y, s["heights"][j][i])
    for j, y in enumerate(s["y"])
    for i, x in enumerate(s["x"])
    if x <= -120 and y >= -33
]
grid.extend([(x, 46, coarse(x, 46)) for x in (-208, -155, -120)])
batches = read(WORK / "access/e/mesh.json")["batches"]
yard = sh.union_all([sh.Polygon(t) for t in batches["WestYard_asphalt"]["triangles"]])
region = sh.box(-208, -25, -121, 46)
for variant in ("raw", "dense"):
    pts = np.array(grid + (extra if variant == "dense" else []))
    if variant == "raw":
        inds = [
            tri
            for i in range(0, len(grid) - 3, 3)
            for tri in (
                [i, i + 1, i + 4],
                [i, i + 4, i + 3],
                [i + 1, i + 2, i + 5],
                [i + 1, i + 5, i + 4],
            )
        ]
    else:
        inds = Delaunay(pts[:, :2]).simplices
    meshes = {"grass": [], "asphalt": []}
    for tri in inds:
        a = pts[tri]
        eq = np.linalg.solve(np.column_stack([a[:, :2], np.ones(3)]), a[:, 2])
        patch = sh.Polygon(a[:, :2]).intersection(region)
        for key, g in [
            ("grass", patch.difference(yard)),
            ("asphalt", patch.intersection(yard)),
        ]:
            for poly in sh.get_parts(sh.constrained_delaunay_triangles(g)):
                if poly.area < 1e-7:
                    continue
                meshes[key].append(
                    [
                        (x, y, float(eq @ [x, y, 1]) - 28.5)
                        for x, y in list(sh.orient_polygons(poly).exterior.coords)[:3]
                    ]
                )
    (root / (variant + ".json")).write_text(json.dumps(meshes))
