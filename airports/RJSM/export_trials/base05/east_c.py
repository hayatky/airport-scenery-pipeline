# SPDX-License-Identifier: GPL-3.0-or-later
"""East C, pinned trial B with only 82 seam strips removed."""

import json
import shutil
import sys
import zipfile
from collections import Counter
from pathlib import Path

from airports.RJSM.export_terminal import archive

from ..shared import digest, require_hash, sums
from .gable_c import read_obj


def verify(old, new):
    a, b = read_obj(old), read_obj(new)
    if a[1:] != b[1:] or list(map(len, b)) != [1740, 1092, 456, 264]:
        raise ValueError("LOD")
    strips = Counter()
    kept = []
    for tri in a[0]:
        center = round(tri[0][0])
        if all(
            abs(abs(x - center) - 0.028) < 0.00001
            and abs(abs(y - 7.755) - 0.025) < 0.00001
            and abs(abs(z) - 13.775) < 0.00001
            for x, y, z, *_ in tri
        ):
            strips[center] += 1
        else:
            kept.append(tri)
    if strips != {s * i: 12 for s in (-1, 1) for i in range(9, 50)} or kept != b[0]:
        raise ValueError("unexpected geometry")

    def settings(p):
        return [
            line
            for line in p.read_text().splitlines()
            if not line.startswith(("VT ", "IDX", "TRIS ", "POINT_COUNTS "))
        ]

    if settings(old) != settings(new):
        raise ValueError("draw settings")


def run(src, b, views, out):
    require_hash(
        src / "models/RJSM_B05MainEast/RJSM_B05MainEast.blend",
        "9e2f867f567dafe5c70c8c8a8caef2b4e02be9bcfc2c8d4e591da52440f02bef",
    )
    require_hash(
        b / "SHA256SUMS",
        "603e9d04b3486043523bbec942deca10ce9c7b8ae2c9abb13cbac88e7b415f58",
    )
    require_hash(
        views, "169946926f692b506288ae81da7c9a26e2df713f064ff3306b3bf132a04fff8d"
    )
    for line in (b / "SHA256SUMS").read_text().splitlines():
        h, p = line.split("  ", 1)
        require_hash(b / p, h)
    if (src / "xp/overlay.txt").read_text().splitlines()[-2:] != [
        "OBJECT_DEF objects/RJSM_B05MainEast_Opaque.obj",
        "OBJECT 0 141.37707769 40.698706092 5",
    ]:
        raise ValueError("placement")
    out.mkdir()
    hashes = json.loads((b / "B-files.json").read_bytes())
    with zipfile.ZipFile(b / "B.zip") as z:
        z.extractall(out / "original")
    (obj,) = [k for k in hashes if k.endswith(".obj")]
    files = {
        k: out / "original" / k
        if k.endswith(".dsf")
        else src / "xp/Custom Scenery/RJSM_B05_east01/objects" / Path(k).name
        for k in hashes
    }
    if [k for k, p in files.items() if digest(p) != hashes[k]] != [obj]:
        raise ValueError("images or DSF")
    verify(out / "original" / obj, files[obj])
    dest = out / "handoff"
    dest.mkdir()
    archive(dest, "C", files)
    for name in (
        "selection.json",
        "reports.sha256",
        "survey.py",
        "limit.py",
        "east_query.py",
    ):
        shutil.copyfile(b / name, dest / name)
    (dest / "check_single.py").write_text(
        (b / "check_single.py")
        .read_text()
        .replace('mode not in ("A", "B")', 'mode != "C"')
    )
    angles = {
        "eastTop": [739, -483, 125, 185, 89],
        "SE": [600, -50, 70, 185, 8],
        **json.loads(views.read_bytes()),
    }
    for d in (450, 480, 490, 500, 510, 520, 550):
        delta = d - 500
        angles[f"SE{d}"] = [
            round(782.5 + delta * 0.086, 3),
            round(12 + delta * 0.98, 3),
            round(85.5 + delta * 0.17, 3),
            185,
            9.6,
        ]
    (dest / "views.json").write_text(json.dumps(angles, indent=2))
    shutil.copyfile(Path(__file__).with_name("east_c.md"), dest / "windows.md")
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
