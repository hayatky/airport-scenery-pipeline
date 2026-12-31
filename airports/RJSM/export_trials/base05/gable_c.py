# SPDX-License-Identifier: GPL-3.0-or-later
"""Gable C: independently check all OBJ corners and preserve the flown B DSF."""

import json
import math
import shutil
import sys
import zipfile
from pathlib import Path

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, require_hash, sums


def read_obj(path):
    points = []
    indices = []
    lods = []
    for line in path.read_text().splitlines():
        r = line.split()
        if not r:
            continue
        if r[0] == "VT":
            points.append(tuple(map(float, r[1:])))
        if r[0] in ("IDX", "IDX10"):
            indices.extend(map(int, r[1:]))
        if r[0] == "TRIS":
            i, n = map(int, r[1:])
            lods.append(
                [
                    tuple(points[j] for j in indices[k : k + 3])
                    for k in range(i, i + n, 3)
                ]
            )
    return lods


def verify(old, new):
    a, b = read_obj(old), read_obj(new)
    if a[1:] != b[1:] or list(map(len, b)) != [1992, 1248, 564, 156]:
        raise ValueError("LOD")

    def seam(t):
        return all(
            abs(abs(x - round(x)) - 0.0255) < 0.00002 and 12 < y < 18 for x, y, *_ in t
        )

    if sum(map(seam, a[0])) != 2376 or [t for t in a[0] if not seam(t)] != b[0]:
        raise ValueError("non-seam difference")


def run(src, b, out):
    asset = "RJSM_B05MainGable"
    require_hash(
        src / "models" / asset / (asset + ".blend"),
        "62326e104b3afee61a2ca5d164c6cbaaf3e3261dcb6f022f63daf5d5ef7f2ef9",
    )
    require_hash(
        b / "SHA256SUMS",
        "b43cbf2dc4d01103903ea997635f2b5790d3feb52ded23bcf06261b58d8ec5f7",
    )
    for line in (b / "SHA256SUMS").read_text().splitlines():
        h, p = line.split("  ", 1)
        require_hash(b / p, h)
    out.mkdir()
    with zipfile.ZipFile(b / "B.zip") as z:
        z.extractall(out / "original")
    hashes = json.loads((b / "B-files.json").read_bytes())
    (obj,) = [k for k in hashes if k.endswith(".obj")]
    files = {
        k: out / "original" / k
        if k.endswith(".dsf")
        else src / "xp/Custom Scenery/RJSM_B05_gablec/objects" / Path(k).name
        for k in hashes
    }
    if [k for k, p in files.items() if digest(p) != hashes[k]] != [obj]:
        raise ValueError("files")
    verify(out / "original" / obj, files[obj])
    dest = out / "handoff"
    dest.mkdir()
    archive(dest, "C", files)
    for p in (
        "reports.sha256",
        "survey.py",
        "selection.json",
        "limit.py",
        "gable_reason.py",
    ):
        shutil.copyfile(b / p, dest / p)
    code = (
        (b / "check_single.py")
        .read_text()
        .replace('mode not in ("A", "B")', 'mode != "C"')
        .replace('mode == "B"', 'mode == "C"')
    )
    (dest / "check_single.py").write_text(code)
    views = json.loads((b / "views.json").read_bytes())
    for distance in (450, 480, 490, 500, 510, 520, 550):
        r = distance / math.hypot(1, 0.17)
        views[f"angle{distance}"] = [
            round(-636 + r * math.sin(math.radians(47)), 2),
            round(-365 + r * math.cos(math.radians(47)), 2),
            round(8.8 + 0.17 * r, 2),
            227,
            9.65,
        ]
    for s, key in [(1, "poleE"), (-1, "poleW")]:
        h = math.radians(5)
        x, y = s * 64, 35
        views[key] = [
            round(-636 + x * math.cos(h) + y * math.sin(h), 2),
            round(-365 - x * math.sin(h) + y * math.cos(h), 2),
            12,
            round((5 + math.degrees(math.atan2(-s * 20, -7))) % 360, 2),
            1,
        ]
    (dest / "views.json").write_text(json.dumps(views, indent=2))
    doc = (
        (b / "windows.md")
        .read_text()
        .replace("Gable B", "Gable C")
        .replace("Aと同名", "A/Bと同名")
        .replace("B.zip", "C.zip")
        .replace("check_single.py B", "check_single.py C")
        .replace("Bのみ", "Cのみ")
        .replace("A・Arc", "A・B・Arc")
    )
    (dest / "windows.md").write_text(
        doc
        + "\nBと同一のSW・gableTop・gableRearで点列、端部、棟上6か所を比較。日180晴天65°、03:00 UTCと10:30 UTC薄暮。angle450→550を同じ順で撮影（方位005°から右42°、建物中段を向く概算斜距離m）。500m付近は連続移動と静止を区別。poleE・poleWで柱頭と軒の隙間、gableFrontで両脚を確認。遮蔽時は移動量を記録。夜12:00 UTCも柱の照り返しを確認。\n"
    )
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
