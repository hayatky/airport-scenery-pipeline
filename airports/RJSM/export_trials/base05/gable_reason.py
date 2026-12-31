# SPDX-License-Identifier: GPL-3.0-or-later
"""Read only. Report rejection reasons without returning original vertices."""

import json
import sys
from collections import Counter
from pathlib import Path

from limit import f, features, local, proposal
from survey import bounds, enu, outline, touches


def diagnose(selection, paths):
    (row,) = selection["rows"]
    origin = selection["origin"]
    if (
        row["id"] != "RJSM_B05MainGable"
        or len(set(p.resolve() for p in paths)) != len(paths)
        or len(paths) < 2
    ):
        raise ValueError("Gable, complete tile set required")
    fac = []
    for path in paths:
        for kind, pts in features(path):
            if kind == "fac" and touches(
                outline(row), bounds([enu(origin, *p) for p in pts]), 20
            ):
                fac.append(pts)
    (target,) = [
        pts
        for pts in fac
        if [round(v) for v in bounds([local(p, origin, row) for p in pts])]
        == [-51, -30, 49, 26]
    ]
    others = [pts for pts in fac if pts is not target]
    reasons = Counter()
    free = []
    for point in target:
        a, b = local(point, origin, row)
        if abs(a) > 49 or abs(b) > 25.5:
            reasons["vertex_outside"] += 1
        elif not proposal([point], [], origin, row):
            reasons["box_or_rounding"] += 1
        elif not proposal([point], others, origin, row):
            reasons["other_fac_near"] += 1
        else:
            reasons["original_pass"] += 1
        x, y = point
        box = [f(x - 0.000023), f(y - 0.000010), f(x + 0.000023), f(y + 0.000010)]
        if not all(
            box[i] < v < box[i + 2] and box[i] < f(v) < box[i + 2]
            for i, v in enumerate(point)
        ):
            continue
        if any(touches(box, bounds([p]), 0.00003) for pts in others for p in pts):
            continue
        margin = max(
            max(abs(u) - 49, abs(v) - 25.5, 0)
            for u, v in [
                local((i, j), origin, row) for i in box[::2] for j in box[1::2]
            ]
        )
        if margin <= 8:
            free.append((margin, box))
    print("original", dict(reasons), "isolated within uncertainty", len(free))
    if free:
        gap, box = min(free)
        print(
            "review only, NOT approved",
            round(gap, 2),
            "m outside footprint",
            "/".join(f"{v:.10f}" for v in box),
        )


if __name__ == "__main__":
    diagnose(
        json.loads(Path("selection.json").read_bytes()), list(map(Path, sys.argv[1:]))
    )
