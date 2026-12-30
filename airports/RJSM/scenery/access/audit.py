# /// script
# dependencies = ["shapely>=2.1"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the exported F02 base meshes to the actual overlay triangulation."""

import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ground"))
import shapely as sh
from rjsm_inputs import F02_PAYLOAD, WORK

r = Path(sys.argv[1]).resolve()
home = Path(__file__).resolve().parents[2]
f = WORK.joinpath("ground/f")
ff = F02_PAYLOAD


def read(p):
    return json.loads(p.read_text())


fixed = read(f / "mesh.json")["batches"]
addon = read(r / "mesh.json")["batches"]


def join(d, keys):
    return sh.union_all([sh.Polygon(t) for k in keys for t in d[k]["triangles"]])


keys = ["Loop_asphalt", "Access_asphalt", "P1_asphalt"]
for k in keys:
    a, b = [
        hashlib.sha256((p / "projected" / (k + ".glb")).read_bytes()).hexdigest()
        for p in [f, ff]
    ]
    assert a == b
new = [k for k, v in addon.items() if v["priority"] == 0]
fixedroad = join(fixed, keys)
plus = join(addon, new)
print(
    "fixed overlap",
    fixedroad.intersection(plus).area,
    "self",
    sum(join(addon, [k]).area for k in new) - plus.area,
)
net = sh.union_all([plus, fixedroad]).buffer(0.0001).buffer(-1.55)
assert fixedroad.intersection(plus).area < 1e-5
assert sum(join(addon, [k]).area for k in new) - plus.area < 1e-5
assert not [
    v
    for v in read(r / "network.json")["points"]
    if not max(sh.get_parts(net), key=lambda p: p.area).covers(sh.Point(v))
]
print("All checks connected")
print("gate", read(r / "switch.json"))
print("public interface")
for key in [
    "P2Gate_asphalt",
    "TerminalDrive_asphalt",
    "CargoYard_asphalt",
    "WestYard_asphalt",
]:
    p = join(addon, [key])
    print(
        key,
        p.intersection(fixedroad.buffer(0.0001)).area,
        p.boundary.intersection(fixedroad.buffer(0.0001)).length,
    )
s = read(home.joinpath("scenery/access/survey.json"))


def height(x, y):
    def axis(v, vs):
        i = next(i for i, t in enumerate(vs[1:]) if t >= v)
        return i, (v - vs[i]) / (vs[i + 1] - vs[i])

    i, u = axis(x, s["x"])
    j, v = axis(y, s["y"])
    a, b = s["heights"][j][i : i + 2]
    c, d = s["heights"][j + 1][i : i + 2]
    return a + (b - a) * u + (c - a) * v + (a + d - b - c) * min(u, v)


for k in new:
    h = [height(*p) for tri in read(r / "qa_mesh.json")[k] for p in tri]
    print(k, round(min(h), 2), round(max(h), 2))
for q in read(r / "furniture.json"):
    if q["asset"] == "P2Portal":
        a = math.radians(25)
        print(
            "gate clearance",
            min(
                height(q["x"] + d * math.cos(a), q["y"] + d * math.sin(a))
                - height(q["x"], q["y"])
                + 0.695
                for d in [-6.2, -3.2, 3.2, 6.2]
            ),
        )
for name, (x, y, w, d, _h) in read(
    home.joinpath("scenery/annexes/dimensions.json")
).items():
    levels = [
        height(x + i * w / 2, y + j * d / 2)
        - read(home.joinpath("scenery/annexes/elevations.json"))[name][0]
        for i in [-1, 1]
        for j in [-1, 1]
    ]
    print(
        name,
        "coarse grade minus building datum",
        round(min(levels), 2),
        round(max(levels), 2),
    )
