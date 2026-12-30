"""Compare B47 with B46 and check local envelope, joints and budgets."""

import json
import sys
from pathlib import Path

import numpy as np
from lounge_lights_check import metadata
from xp_walk_check import read

src, dst = map(Path, sys.argv[1:])
assert json.loads((dst / "inspect.json").read_text())["passed"]
for path in (src / "textures").glob("*.png"):
    assert path.read_bytes() == (dst / "textures" / path.name).read_bytes()
for i in range(4):
    a, _, _ = read(src, i)
    b, t, _ = read(dst, i)
    delta = {k for k in a if a[k] != b[k]}
    expected = {"MSBayScreen"} if i < 3 else set()
    if i < 2:
        expected.update(["LobbyGlass", "LobbyRails", "LobbyStiles"])
    assert delta == expected and b.keys() - a.keys() == (
        {"MSBayJacket", "MSBayCorner"} if i < 3 else set()
    )
    cost, m = metadata(dst, i)
    assert sum(map(len, t.values())) == (112006, 32734, 4866, 594)[i]
    assert cost["vertices"] == (227830, 66734, 9726, 1182)[i]
    assert metadata(src, i)[1] == m
    assert m[3] == [{"magFilter": 9729, "minFilter": 9987}]
    g = json.loads((dst / f"probe/RJSM_Terminal_LOD{i}.gltf").read_text())
    for node in g["nodes"]:
        for prim in g["meshes"][node["mesh"]]["primitives"]:
            assert "TANGENT" in prim["attributes"]
            if "MSBay" in node["name"]:
                assert (
                    g["materials"][prim["material"]].get("alphaMode", "OPAQUE")
                    == "OPAQUE"
                )
    print(i, cost, "tris", sum(map(len, t.values())), "changed", sorted(delta))
    if i == 3:
        continue

    def bounds(k, t=t):
        boxes = t[k].reshape(-1, 36, 3)
        return np.stack([boxes.min(1), boxes.max(1)], axis=1).round(5)

    for k in ["MSBayJacket", "MSBayCorner", "MSBayScreen"]:
        for j, (lo, hi) in enumerate(bounds(k)):
            for n, v in t.items():
                if k == n:
                    v = np.delete(v, np.s_[j * 12 : j * 12 + 12], axis=0)
                assert (
                    not ((v.max(1) > lo + 0.0001) & (v.min(1) < hi - 0.0001))
                    .all(1)
                    .any()
                ), (k, n)
    wall = bounds("MSBayScreen")[1]
    jacket = bounds("MSBayJacket")
    assert np.allclose(wall, [[19.86, 5.4, 4.5], [19.98, 10.8, 7.409]])
    assert np.allclose(
        jacket,
        [
            [[19.86, 12.65, 4.5], [19.98, 14.765, 7.409]],
            [[19.56, 10.8, 4.5], [19.68, 12.65, 7.409]],
            [[19.68, 10.8, 4.5], [19.98, 10.92, 7.409]],
            [[19.68, 12.53, 4.5], [19.98, 12.65, 7.409]],
        ],
    )
    corners = bounds("MSBayCorner")
    assert np.allclose(
        corners,
        [
            [[19.86, 15, 3.935], [20.12, 15.12, 4.5]],
            [[23.44, 15, 3.935], [23.70, 15.12, 4.5]],
        ],
    )
    assert np.isclose(bounds("MSBaySeal")[:, 0, 1].min(), 15.12)
    for k in ("Foundation", "FloorSlab"):
        assert np.isclose(t[k][:, :, 1].max(), 15)
    if i < 2:
        assert abs(t["LobbyStiles"][:, :, 1].max() - 10.8) < 1e-5
    if i == 0:
        for key in ("CounterTop", "QueuingPier", "Monitor", "Seat1APad"):
            print(key, "distance X", round(19.56 - t[key][:, :, 0].max(), 4))
        gap = t["CounterTop"][:, :, 0].min() - t["Seat1APad"][:, :, 0].max()
        assert gap > 1.62
        print("seat to desk X", round(gap, 4))
