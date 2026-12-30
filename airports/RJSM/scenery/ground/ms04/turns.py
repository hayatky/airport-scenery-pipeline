# /// script
# dependencies = ["shapely>=2.1","numpy"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Low-speed rear axle fillets. Coordinates relative to the passenger terminal."""

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from geometry import read

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "access/grade"))
from sample import p2

out = Path(sys.argv[1])
one, two, drive = [out / k / "msfs" for k in ["p1", "p2", "access"]]
public = sh.LineString([(-65, -221), (-28, -212), (-5, -205), (185, -113)]).buffer(
    6, cap_style="flat", join_style="mitre"
)
loop = read(one, "Loop_asphalt")
access = read(drive, "TerminalDrive_asphalt")
# Conservatively exclude the entire shoulder from the driving surface.
gate_face = read(two, "P2Gate_asphalt")
link = read(two, "P2Link")
lot = read(two, "P2Aisles_asphalt")
print(
    "P2Link overlap with nominal A01 public road (not exported)",
    link.intersection(public).area,
)


def rect(left, r, y0, y1):
    return sh.Polygon([p2(x, y) for x, y in [(left, y0), (r, y0), (r, y1), (left, y1)]])


walls = sh.union_all([rect(29.8, 32.99, -6.01, -4.4), rect(39.01, 42.2, -6.01, -4.4)])


def path(points, radius):
    # Arc tangent to the inbound and outbound legs.
    prev = np.array(points[0], dtype=float)

    def straight(a, b):
        d = b - a
        for t in np.arange(0, 1, 0.15 / np.linalg.norm(d)):
            yield a + t * d, d / np.linalg.norm(d)

    for a, b, c in zip(points, points[1:], points[2:], strict=False):
        u, v = np.subtract(b, a), np.subtract(c, b)
        u, v = u / np.linalg.norm(u), v / np.linalg.norm(v)
        angle = math.atan2(u[0] * v[1] - u[1] * v[0], u.dot(v))
        if abs(angle) < 1e-5:
            continue
        cut = radius * math.tan(abs(angle) / 2)
        start = b - u * cut
        assert np.dot(start - prev, u) > 0, (a, b, c)
        yield from straight(prev, start)
        centre = start + math.copysign(radius, angle) * np.array([-u[1], u[0]])
        for t in np.linspace(0, angle, 1 + math.ceil(abs(angle) * radius / 0.1)):
            co, si = math.cos(t), math.sin(t)
            rot = np.array([[co, -si], [si, co]])
            yield centre + rot @ (start - centre), rot @ u
        prev = b + v * cut
    yield from straight(prev, np.array(points[-1]))


def run(points, r):
    coords = []
    for loc, u in path(points, r):
        side = 0.9 * np.array([-u[1], u[0]])
        a, b = loc - u, loc + 3.7 * u
        coords.append([a - side, b - side, b + side, a + side])
    polys = sh.polygons(coords)
    footprints = sh.union_all(
        [
            sh.convex_hull(sh.multipoints(np.concatenate([a, b])))
            for a, b in itertools.pairwise(coords)
        ]
    )
    return footprints, dict(
        hit=[
            list(g.bounds)
            for g in sh.get_parts(footprints.difference(free))
            if not g.is_empty
        ],
        radius=r,
        samples=len(polys),
        outside_m2=round(footprints.difference(free).area, 5),
        edge_clearance_m=round(footprints.distance(surfaces.boundary), 3),
        wall_clearance_m=round(footprints.distance(walls), 3),
    )


def gate(path):
    return [p2(*p) for p in path]


routes = {
    "P2_In": gate([(10, -12.9), (34.95, -12.5), (34.95, 8.55), (15, 8.55)]),
    "P2_Out": gate([(15, 6.6), (36.57, 6.6), (36.57, -16.1), (10, -16.5)]),
    "Loop_In": [
        (-42, -214),
        (-28, -210.2),
        (-7.8, -203.8),
        (-14.5, -163),
        (-20.5, -127),
        (-22.5, -93),
        (-10, -88),
        (26, -74),
    ],
    "Loop_Out": [
        (-68, -93.5),
        (-19.2, -93.1),
        (-17.5, -127),
        (-11.5, -162),
        (-3.8, -206.5),
        (-28, -213.9),
        (-48, -218.7),
    ],
    "P1_Circuit": [
        (-21, -91),
        (51.7, -62.7),
        (59, -55.1),
        (58.9, -31),
        (52.4, -25.5),
        (-138.3, -25.2),
        (-148.8, -32.1),
        (-151.9, -42.4),
        (-147.1, -86.1),
        (-134.5, -92.1),
        (-21, -91.2),
    ],
}

results = {}
for name in ["Loop_In", "Loop_Out", "P1_Circuit"]:
    surfaces = (
        sh.union_all([loop, access, public])
        .buffer(0.001)
        .difference(read(one, "Verge_grass").union(read(one, "Walk_walk")))
    )
    free = surfaces.difference(walls)
    _, results[name] = run(routes[name], 5.3)
a, b = map(
    np.array,
    [
        min(gate_face.exterior.coords, key=lambda p: p[1]),
        max(gate_face.exterior.coords, key=lambda p: p[0]),
    ],
)
u = (b - a) / np.linalg.norm(b - a)
v = np.array([u[1], -u[0]])
for offset in [0, 4.2, 6.2, 10]:
    mid = (a + b) / 2 + v * (offset + 6)
    road = sh.LineString([mid - 40 * u, mid + 40 * u]).buffer(6)
    surfaces = sh.union_all([gate_face, lot, link, road]).buffer(0.001)
    free = surfaces.difference(walls)
    for name in ["P2_In", "P2_Out"]:
        pts = np.array(routes[name])
        idx = [0, 1] if name == "P2_In" else [2, 3]
        pts[idx] += v * offset
        _, results[f"{name}_{offset}"] = run(pts, 5.3)
for k, r in results.items():
    print(k, r["outside_m2"], r["edge_clearance_m"], r["wall_clearance_m"])
(out / "turns.json").write_text(json.dumps(results, indent=2))
