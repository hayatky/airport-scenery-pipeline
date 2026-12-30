# /// script
# dependencies = ["shapely>=2"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Check selected asset bounds against common civil layout; never read simulator data."""

import itertools
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ground"))
from rjsm_inputs import WORK
from shapely import Point, Polygon, box, union_all

here = Path(__file__).resolve().parent
home = here.parents[1]
root = Path(sys.argv[1])


def read(path):
    return json.loads(path.read_text())


t = read(home / "layout.json")["terminal"]
a = math.radians(t["heading_deg"])


def local(lon, lat):
    e = (lon - t["lon"]) * 84512
    n = (lat - t["lat"]) * 111048
    return e * math.cos(a) - n * math.sin(a), e * math.sin(a) + n * math.cos(a)


def surface(file, layers):
    return union_all(
        [
            Polygon(
                [[*local(*q)] for q in rings[0]],
                [[local(*q) for q in ring] for ring in rings[1:]],
            )
            for f in read(file / "ground.geojson")["features"]
            if f["properties"]["layer"] in layers
            for rings in [f["geometry"]["coordinates"]]
        ]
    )


ground = WORK / "ground/f"
access = WORK / "access/e"
furniture = read(ground / "furniture.json") + read(access / "furniture.json")
checks = {
    "terminal_walk": box(-33, -20.84, 33, -14.94),
    "annexes": union_all(
        [
            box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)
            for x, y, w, d, _ in read(here.parent / "annexes/dimensions.json").values()
        ]
    ),
    "walk_edge": union_all(
        [
            box(r["x"] - 0.498, r["y"] - 0.11, r["x"] + 0.498, r["y"] + 0.11)
            for r in furniture
            if r["asset"] == "KerbBlock"
        ]
    ),
    "street_assets": union_all(
        [
            Point(r["x"], r["y"]).buffer(2)
            for r in furniture
            if r["asset"] != "KerbBlock"
        ]
    ),
    "crossings": surface(ground, {"CrossArrival", "CrossDeparture"}),
    "drive": surface(access, {"CargoYard", "TerminalDrive", "P2Gate"}),
    "vehicle_envelope": box(30, -25.5, 55, -21.2),
    "drains": surface(ground, {"Drains", "Gutter", "Edge"}),
}
results = {}
totals = [0] * 4
for n, (x, y, *_) in read(here / "dimensions.json").items():
    cfg = read(here / n / "manifest.json")
    p = cfg["placement"]
    assert math.dist(local(p["lon"], p["lat"]), (x, y)) < 0.005
    qa = read(root / n / "qa.json")
    assert qa["passed"] and len(qa["lods"]) == 4
    bounds = []
    for i, d in enumerate(qa["lods"].values()):
        m = d["metrics"]
        b = m["world_bounds"]
        totals[i] += m["evaluated_triangles"]
        assert b["min"][2] <= -0.5
        bounds.append(
            box(x + b["min"][0], y + b["min"][1], x + b["max"][0], y + b["max"][1])
        )
    footprint = union_all(bounds)
    distances = {k: round(footprint.distance(v), 4) for k, v in checks.items()}
    assert min(distances.values()) > 0, (n, distances)
    results[n] = dict(
        enabled=False,
        asset=cfg["asset"],
        guid=cfg["guid"],
        placement=p,
        xy_bounds=footprint.bounds,
        clearance_m=distances,
    )
assert all(a > b for a, b in itertools.pairwise(totals))
results = dict(items=results, triangles=totals, verified_in_sim=False)
(root / "selection.json").write_text(json.dumps(results, indent=2))
print(totals)
