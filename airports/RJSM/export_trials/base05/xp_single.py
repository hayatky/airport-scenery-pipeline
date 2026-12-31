# SPDX-License-Identifier: GPL-3.0-or-later
"""Compile isolated comparison overlays only from reviewed lower-tile survey output."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import sums


def prepare(src, query, report, tool, out):
    east = src.name == "east01"
    label = "East" if east else "Gable"
    if not east and src.name != "gable01":
        raise ValueError("trial")
    rows = json.loads((query / "selection.json").read_bytes())["rows"]
    (row,) = rows
    if row["id"] != "RJSM_B05Main" + label or row["enabled"]:
        raise ValueError("placement")
    txt = report.read_text(encoding="utf-8-sig")
    if east:
        (record,) = [json.loads(s) for s in txt.splitlines() if s.startswith("{")]
        left, b, r, t = record["local_bounds_m"]
        if record["tile"] != 0 or not (
            -73 <= left <= -52 and 52 <= r <= 73 and -26 <= b <= -5 and 5 <= t <= 27
        ):
            raise ValueError("review extent")
        rect = record["review_only"]
    else:
        if (
            "original {'vertex_outside': 4} isolated within uncertainty 4" not in txt
            or "2.26 m outside footprint" not in txt
        ):
            raise ValueError("unreviewed")
        rect = txt.split()[-1]
    x, y, u, v = map(float, rect.split("/"))
    if (
        not 0 < u - x < 0.00005
        or not 0 < v - y < 0.000025
        or not (141 < x < u < 142 and 40 < y < v < 41)
    ):
        raise ValueError("invalid box")
    out.mkdir()
    dest = out / "hold"
    dest.mkdir()
    base = (src / "xp/overlay.txt").read_text().splitlines()
    if base[-2] != "OBJECT_DEF objects/" + row["id"] + "_Opaque.obj" or any(
        "exclude_" in s for s in base
    ):
        raise ValueError("unexpected model")
    for mode in "AB" if east else ("B" if query.name == "xp-gable-a02" else "A"):
        root = out / mode
        pack = root / ("Custom Scenery/RJSM_B05_" + label + "Trial")
        dsf = pack / "Earth nav data/+40+140/+40+141.dsf"
        dsf.parent.mkdir(parents=True)
        lines = [
            *base[: base.index("PROPERTY sim/require_object 1/0")],
            "PROPERTY sim/exclude_fac " + rect,
        ]
        if mode == "B":
            lines.extend(base[-3:])
            shutil.copytree(
                src / f"xp/Custom Scenery/RJSM_B05_{src.name}/objects", pack / "objects"
            )
        source = root / "overlay.txt"
        source.write_text("\n".join(lines) + "\n")
        decoded = root / "decoded.txt"
        subprocess.run([tool, "--text2dsf", source, dsf], check=True)
        subprocess.run([tool, "--dsf2text", dsf, decoded], check=True)
        after = decoded.read_text().splitlines()
        expect = (
            (src / "xp/decoded.txt").read_text().splitlines() if mode == "B" else []
        )
        if (
            after[-1] != "# Result code: 0"
            or [s for s in after if s.startswith("PROPERTY ")]
            != [s for s in lines if s.startswith("PROPERTY ")]
            or [s for s in after if s.startswith("OBJECT")]
            != [s for s in expect if s.startswith("OBJECT")]
        ):
            raise ValueError("roundtrip")
        archive(
            dest,
            mode,
            {p.relative_to(root).as_posix(): p for p in pack.rglob("*") if p.is_file()},
        )
    for p in query.glob("*.py"):
        shutil.copyfile(p, dest / p.name)
    shutil.copyfile(query / "selection.json", dest / "selection.json")
    (dest / "HOLD").write_text("Test only. No installation without approval.\n")
    shutil.copyfile(
        Path(__file__).with_name(label.lower() + ".md"), dest / "windows.md"
    )
    sums(dest)


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
