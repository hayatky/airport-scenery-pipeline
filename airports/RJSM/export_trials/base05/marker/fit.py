# /// script
# dependencies = ["numpy"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit per-view ground coordinates, retaining all checks outside the fit."""

import itertools
import json
import sys
from pathlib import Path

import numpy as np


def fit(controls, world):
    def norm(z):
        s = 1 / np.sqrt(np.mean((z - z.mean(0)) ** 2))
        return (z - z.mean(0)) * s, np.array(
            [[s, 0, -s * z.mean(0)[0]], [0, s, -s * z.mean(0)[1]], [0, 0, 1]]
        )

    p, t = norm(controls)
    q, u = norm(world)
    rows = []
    for (x, y), (a, b) in zip(p, q, strict=True):
        rows.extend(
            [
                [x, y, 1, 0, 0, 0, -a * x, -a * y, -a],
                [0, 0, 0, x, y, 1, -b * x, -b * y, -b],
            ]
        )
    _, s, v = np.linalg.svd(rows)
    if s[7] < s[0] * 1e-5:
        raise ValueError("degenerate controls")
    return np.linalg.inv(u) @ v[-1].reshape(3, 3) @ t


def project(h, p):
    q = h @ np.array([*p, 1])
    if abs(q[2]) < 1e-10:
        raise ValueError("horizon")
    return q[:2] / q[2]


def inside(pt, controls):
    for a, b, c in itertools.combinations(controls, 3):
        m = np.column_stack((a - c, b - c))
        if abs(np.linalg.det(m)) < 1e-6:
            continue
        x, y = np.linalg.solve(m, pt - c)
        if min(x, y, 1 - x - y) >= -1e-7:
            return True
    return False


def measure(points, obs):
    f = [k for k in obs if k in points and k.startswith("F")]
    t = [k for k in obs if k in points and k.startswith("T")]
    if len(f) < 5 or len(t) < 2:
        raise ValueError("need >=5 controls and >=2 independent checks")
    a = np.array([obs[k] for k in f], float)
    b = np.array([points[k] for k in f], float)
    if not np.isfinite(a).all() or len(set(map(tuple, a))) != len(a):
        raise ValueError("control pixels")
    h = fit(a, b)
    r = {k: float(np.linalg.norm(project(h, obs[k]) - points[k])) for k in f + t}
    measurements = {}
    for k, p in obs.items():
        if k in points:
            continue
        if not k.startswith("ground_"):
            raise ValueError(k)
        q = project(h, p)
        if not inside(q, b):
            raise ValueError(f"{k} outside controls")
        shift = max(
            float(np.linalg.norm(project(h, np.array(p) + d) - q))
            for d in itertools.product([-1, 1], repeat=2)
        )
        measurements[k] = dict(xy_m=q.tolist(), one_pixel_corner_m=shift)
    return dict(residual_m=r, max_check_m=max(r[k] for k in t), targets=measurements)


def assess(points, views):
    results = {k: measure(points, v) for k, v in views.items()}
    common = {}
    for key in set().union(*(r["targets"] for r in results.values())):
        pts = [
            r["targets"][key]["xy_m"] for r in results.values() if key in r["targets"]
        ]
        if len(pts) > 1:
            common[key] = max(
                float(np.linalg.norm(np.subtract(x, y)))
                for x, y in itertools.combinations(pts, 2)
            )
    return dict(views=results, repeat_difference_m=common)


if __name__ == "__main__":
    result = assess(
        json.loads(Path(__file__).with_name("points.json").read_bytes()),
        json.loads(Path(sys.argv[1]).read_bytes()),
    )
    print(json.dumps(result, indent=2, allow_nan=False))
