"""Check direct sight to diagnostic emitters against exported opaque boxes."""

import sys
from pathlib import Path

import numpy as np
from xp_walk_check import read


def points(lo, hi):
    return (
        np.array(
            np.meshgrid(*[np.linspace(a, b, 7) for a, b in zip(lo, hi, strict=True)])
        )
        .reshape(3, -1)
        .T
    )


def blocked(origin, target, geometry):
    d = target - origin
    assert np.all(abs(d) > 1e-9)
    hit = np.zeros(len(target), bool)
    for v in geometry:
        ts = (np.stack((v.min(0), v.max(0)))[:, None, :] - origin) / d
        a = np.maximum(0, ts.min(0).max(1))
        b = np.minimum(1, ts.max(0).min(1))
        hit |= b > a + 0.000001
    return hit.sum()


for i in range(3):
    t = read(Path(sys.argv[1]), i)[1]
    for name, eyes, lo, hi, part in [
        (
            "lounge",
            [
                (13.579, 11.388, 6.297),
                (17.229, 12.388, 6.417),
                (18.68, 13.59, 6.4),
                (19.08, 12.99, 6.4),
                (19.48, 12.79, 6.4),
            ],
            (19.728, 11.465, 4.58),
            (19.868, 12.155, 7.12),
            "MSBayJacket",
        ),
        (
            "W",
            [(18.45, 16.66, 4.85)],
            (20.155, 14.844, 3.945),
            (20.165, 14.974, 4.475),
            "MSBayCorner",
        ),
        (
            "E",
            [(25.04, 16.66, 4.85)],
            (23.395, 14.844, 3.945),
            (23.405, 14.974, 4.475),
            "MSBayCorner",
        ),
    ]:
        pts = points(lo, hi)
        shapes = np.concatenate(
            [t[part], t["MSBaySeal"], t["MSBayScreen"], t["MSBayWest"], t["MSBayEast"]]
        ).reshape(-1, 36, 3)
        hits = [int(blocked(eye, pts, shapes)) for eye in eyes]
        print(i, name, len(pts), hits)
        assert all(n == len(pts) for n in hits)
