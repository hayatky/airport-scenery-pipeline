"""Check XP closure, retained bridge space, contact and unchanged source meshes."""

import json
import sys
from pathlib import Path

import numpy as np
from lounge_lights_check import metadata
from shapely import box, union_all
from xp_walk_check import read

src, dst = map(Path, sys.argv[1:])
for tex in (src / "textures").glob("*.png"):
    assert tex.read_bytes() == (dst / "textures" / tex.name).read_bytes()
for i in range(4):
    old, _, _ = read(src, i)
    new, t, _ = read(dst, i)
    expected = (
        {"XPSleeve", "XPCollar", "XPStops", "XPDoorFrame", "XPLeaf"} if i < 3 else set()
    )
    if i < 2:
        expected.update(("XPKick", "XPDoorDetail"))
    assert set(new) - set(old) == expected
    assert sum(len(t[k]) for k in expected) == (492, 396, 204, 0)[i]
    assert metadata(src, i)[1] == metadata(dst, i)[1]
    assert all(new[k] == old[k] for k in old)
    g = json.loads((dst / f"probe/RJSM_Terminal_LOD{i}.gltf").read_text())
    prim = [p for m in g["meshes"] for p in m["primitives"]]
    assert all("TANGENT" in p["attributes"] for p in prim)
    assert not any(
        k.startswith(("Link", "Corridor", "Gauge"))
        or k in {"Plinth", "Brace", "Trestle", "Passage", "Headstock"}
        for k in t
    )
    print(
        i,
        len(prim),
        sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for p in prim),
        sum(len(v) for v in t.values()),
        sorted(set(new) - set(old)),
    )
    if i == 3:
        assert new == old
        continue
    c = round(float((t["XPJamb"][:, :, 0].min() + t["XPJamb"][:, :, 0].max()) / 2), 3)
    for m in g["meshes"]:
        if any(k in m["name"] for k in expected):
            assert all(
                g["materials"][p["material"]].get("alphaMode", "OPAQUE") == "OPAQUE"
                for p in m["primitives"]
            )
    for k, v in t.items():
        assert not np.any(
            np.all(
                (v.max(1) > [c - 0.9229, 12.5001, 4.5001])
                & (v.min(1) < [c + 0.8669, 15.2499, 6.6599]),
                1,
            )
        ), k
    for name, region in [
        ("XPSleeve", box(c - 1.252, 4.50, c + 1.252, 6.9035)),
        (
            "XPCollar",
            box(c - 1.252, 4.50, c + 1.252, 6.9035).difference(
                box(c - 0.923, 4.50, c + 0.867, 6.66)
            ),
        ),
    ]:
        blocks = t[name].reshape(-1, 36, 3)
        mask = union_all(
            [
                box(*v.min(0)[[0, 2]], *v.max(0)[[0, 2]])
                for v in blocks
                if name == "XPCollar" or v[:, 1].max() < 12.501
            ]
        )
        assert region.difference(mask.buffer(0.00001)).area < 1e-7
        print(
            name,
            "open projected m2",
            round(region.difference(mask.buffer(0.00001)).area, 8),
        )
    for k in expected:
        for j, v in enumerate(t[k].reshape(-1, 36, 3)):
            lo, hi = v.min(0) + 0.0001, v.max(0) - 0.0001
            for name, tri in t.items():
                others = tri if name != k else tri[: 36 * j]
                assert not np.any(
                    np.all((others.max(1) > lo) & (others.min(1) < hi), 1)
                ), (i, k, j, name)
    print("clear inner test volume, closed on room side, no traversal assumed")
