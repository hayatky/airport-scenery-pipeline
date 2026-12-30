import sys
from pathlib import Path

import numpy as np
from lounge_lights_check import metadata
from shapely import Polygon, box, union_all
from xp_walk_check import read

src, dst = map(Path, sys.argv[1:])
for i in range(4):
    a, x, u = read(src, i)
    b, y, w = read(dst, i)
    assert a.keys() == b.keys() and [k for k in a if a[k] != b[k]] == ["Walk"]
    assert metadata(src, i)[1] == metadata(dst, i)[1]
    f = x["Walk"]
    t = y["Walk"]
    first = (f[:, :, 2] > 0.08).all(1)
    second = (t[:, :, 2] > 0.08).all(1)
    assert np.array_equal(f[first], t[second]) and np.array_equal(u[first], w[second])
    assert len(t) - len(f) == 6
    assert np.allclose(f[:, :, :2].min((0, 1)), t[:, :, :2].min((0, 1)))
    assert np.allclose(f[:, :, :2].max((0, 1)), t[:, :, :2].max((0, 1)))
    east = t[np.isclose(t[:, :, 0], 33).all(1)]
    n = np.cross(east[:, 1] - east[:, 0], east[:, 2] - east[:, 0])
    assert (n[:, 0] > 0).all()
    coverage = union_all([Polygon(p[:, 1:]) for p in east])
    assert coverage.covers(box(-20.8639, -0.4999, -14.9401, 0.11))
    for sec in (-19.93, -19.18, -18.43):
        assert coverage.covers(box(sec - 0.001, -0.4999, sec + 0.001, 0.12))
    low = t[t[:, :, 2].min(1) < -0.045]
    road = t[np.isclose(t[:, :, 1], -20.864).all(1)]
    nr = np.cross(road[:, 1] - road[:, 0], road[:, 2] - road[:, 0])
    assert (nr[:, 1] < 0).all()
    coverage = union_all([Polygon(p[:, [0, 2]]) for p in road])
    assert coverage.covers(box(-32.9999, -0.4999, 32.9999, 0.1299))
    footprint = union_all(
        [box(-33, -20.864, 33, -20.804), box(32.88, -20.864, 33, -14.94)]
    )
    underside = t[np.isclose(t[:, :, 2], -0.50).all(1)]
    mask = union_all([Polygon(p[:, :2]) for p in underside])
    assert mask.symmetric_difference(footprint).area < 0.0003
    assert all(
        footprint.buffer(0.00001).covers(Polygon(p[:, :2]).convex_hull) for p in low
    )
    print("road 66m, below original base (m2)", mask.area)
    assert np.isclose(low[:, :, 2].min(), -0.50)
    for k, v in y.items():
        if k == "Walk":
            continue
        inside = (
            (v.min(1) < [32.9999, -14.9401, -0.0441])
            & (v.max(1) > [32.8801, -20.8639, -0.4999])
        ).all(1)
        assert not inside.any(), k
        assert (
            not (
                (v.min(1) < [32.9999, -20.8041, -0.0441])
                & (v.max(1) > [-32.9999, -20.8639, -0.4999])
            )
            .all(1)
            .any()
        ), k
    print(
        i,
        len(t),
        sum(map(len, y.values())),
        metadata(dst, i)[0],
        len(t[second]),
        "top unchanged, east 3/3, no other change",
    )
