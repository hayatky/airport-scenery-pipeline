# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare D against C and retain only the previously tested XP placement."""

import json
import math
import shutil
import sys
import zipfile
from pathlib import Path

from airports.RJSM.export_terminal import archive

from ..shared import digest, require_hash, sums
from .gable_c import read_obj


def verify(c, d):
    old, new = read_obj(c), read_obj(d)
    if list(map(len, new)) != [1992, 1248, 564, 156]:
        raise ValueError("LOD")
    for lod, (prev, current) in enumerate(zip(old, new, strict=True)):
        for t, u in zip(prev, current, strict=True):
            for a, b in zip(t, u, strict=True):
                dx = a[0] - b[0]
                if not (
                    a[1:3] == b[1:3]
                    and (
                        abs(dx) < 1e-5
                        or (a[0] > 48.7 and min(abs(dx - 2), abs(dx - 2.75)) < 1e-5)
                    )
                    and max(abs(i - j) for i, j in zip(a[3:6], b[3:6], strict=True))
                    < 3e-6
                    and abs(a[6] - b[6]) < 0.00661
                    and a[7] == b[7]
                ):
                    raise ValueError("unexpected corner")
        points = [v for t in current for v in t]
        outer = max(v[0] for v in points)
        if abs(outer - (47.285 if lod < 3 else 47.25)) > 1e-5:
            raise ValueError("rake")
        for x, y in [(47.981, 18.947), (48.416, -20.721)]:
            ends = []
            for tri in current:
                for a, b in zip(tri, tri[1:] + tri[:1], strict=True):
                    if (-a[2] > y) != (-b[2] > y):
                        t = (y + a[2]) / (a[2] - b[2])
                        ends.append(tuple(a[k] + t * (b[k] - a[k]) for k in (0, 1)))
            side = max(u for u, h in ends if h < 1)
            roof = max(u for u, h in ends if h > 12 and u <= 47.25001)
            if abs(max(u for u, h in ends) - outer) > 1e-5 or abs(roof - 47.25) > 1e-5:
                raise ValueError("section")
            print(
                lod,
                x,
                "base / rake-or-roof / roof edge X",
                *[round(x - v, 3) for v in (side, outer, roof)],
            )


def run(src, c, out):
    require_hash(
        src / "models/RJSM_B05MainGable/RJSM_B05MainGable.blend",
        "1f815bfbf68b72b768fb6080600388833548831a7eebc82bd9a23faef2c67a20",
    )
    require_hash(
        c / "SHA256SUMS",
        "c0b3a26349e4d7ef8e9216eb8c5a192a77078521c63cbd1cb4450d9d1f9cf360",
    )
    for line in (c / "SHA256SUMS").read_text().splitlines():
        h, p = line.split("  ", 1)
        require_hash(c / p, h)
    out.mkdir()
    hashes = json.loads((c / "C-files.json").read_bytes())
    with zipfile.ZipFile(c / "C.zip") as z:
        z.extractall(out / "original")
    (obj,) = [k for k in hashes if k.endswith(".obj")]
    files = {
        k: out / "original" / k
        if k.endswith(".dsf")
        else src / "xp/Custom Scenery/RJSM_B05_gabled/objects" / Path(k).name
        for k in hashes
    }
    if [k for k, p in files.items() if digest(p) != hashes[k]] != [obj]:
        raise ValueError("images or DSF")
    verify(out / "original" / obj, files[obj])
    dest = out / "handoff"
    dest.mkdir()
    archive(dest, "D", files)
    for name in (
        "selection.json",
        "reports.sha256",
        "survey.py",
        "limit.py",
        "gable_reason.py",
    ):
        shutil.copyfile(c / name, dest / name)
    (dest / "check_single.py").write_text(
        (c / "check_single.py").read_text().replace('"C"', '"D"')
    )
    views = json.loads((c / "views.json").read_bytes())
    views.update(
        gableLeftAlong=[-574.5, -305.1, 10, 185, 4],
        gableRightAlong=[-686.1, -295.4, 10, 185, 4],
        sideE=[-557, -372, 9, 275, 10],
        sideEhigh=[-558, -372, 40, 275, 45],
        sideW=[-715, -358, 9, 95, 10],
    )
    h = math.radians(5)
    for label, x, y, s in [("Front", 47.981, 18.947, 1), ("Rear", 48.416, -20.721, -1)]:
        for key, z in [("Above", 20), ("Below", 5)]:
            a, b = x + 10, y + s * 10
            views["tip" + label + key] = [
                round(-636 + a * math.cos(h) + b * math.sin(h), 3),
                round(-365 - a * math.sin(h) + b * math.cos(h), 3),
                z,
                230 if s == 1 else 320,
                round(math.degrees(math.atan2(z - 12.2, math.sqrt(200))), 2),
            ]
    (dest / "views.json").write_text(json.dumps(views, indent=2))
    shutil.copyfile(Path(__file__).with_name("gable_d.md"), dest / "windows.md")
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
