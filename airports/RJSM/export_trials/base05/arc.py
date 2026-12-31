# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate mutually exclusive diagnostic overlays, without copying any default records."""

import json
import shutil
import subprocess
import sys
from pathlib import Path

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import sums

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_arc import normalized
from limit import f


def make(src, query, report, tool, out):
    text = report.read_text(encoding="utf-8-sig")
    (row,) = [
        d
        for d in (
            json.loads(line) for line in text.splitlines() if line.startswith("{")
        )
        if d["review_only"]
    ]
    if (
        row["type"] != "fac"
        or row["local_bounds_m"] != [-38, -28, 37, 28]
        or row["tile"] != 0
    ):
        raise ValueError("unexpected target")
    rect = row["review_only"]
    x, y, u, v = map(lambda a: f(float(a)), rect.split("/"))
    if not 0 < u - x < 0.00005 or not 0 < v - y < 0.000025:
        raise ValueError("rectangle")
    out.mkdir()
    dest = out / "handoff"
    dest.mkdir()
    for p in (
        query / "selection.json",
        query / "limit.py",
        query / "survey.py",
        Path(__file__).with_name("check_arc.py"),
    ):
        shutil.copyfile(p, dest / p.name)
    (dest / "survey.sha256").write_text(normalized(text) + "\n")
    shutil.copyfile(Path(__file__).with_name("arc.md"), dest / "windows.md")
    lines = (src / "xp/overlay.txt").read_text().splitlines()
    if lines[-2:] != [
        "OBJECT_DEF objects/RJSM_B05MainArc_Opaque.obj",
        "OBJECT 0 141.37096018 40.69898524 5",
    ] or any("exclude_" in s for s in lines):
        raise ValueError("wrong source")
    for mode in ("A", "B"):
        root = out / mode
        pack = root / "Custom Scenery/RJSM_B05_ArcTrial"
        dsf = pack / "Earth nav data/+40+140/+40+141.dsf"
        dsf.parent.mkdir(parents=True)
        props = [
            *lines[: lines.index("PROPERTY sim/require_object 1/0")],
            "PROPERTY sim/exclude_fac " + rect,
        ]
        if mode == "B":
            props += lines[-3:]
            shutil.copytree(
                src / "xp/Custom Scenery/RJSM_B05_arc02/objects", pack / "objects"
            )
        source = root / "overlay.txt"
        source.write_text("\n".join(props) + "\n")
        decoded = root / "decoded.txt"
        subprocess.run([tool, "--text2dsf", source, dsf], check=True)
        subprocess.run([tool, "--dsf2text", dsf, decoded], check=True)
        after = decoded.read_text().splitlines()
        if [s for s in after if s.startswith("PROPERTY ")] != [
            s for s in props if s.startswith("PROPERTY ")
        ] or after[-1] != "# Result code: 0":
            raise ValueError("property")
        expected = (
            (src / "xp/decoded.txt").read_text().splitlines() if mode == "B" else []
        )
        if [s for s in after if s.startswith("OBJECT")] != [
            s for s in expected if s.startswith("OBJECT")
        ]:
            raise ValueError("placements")
        files = {
            p.relative_to(root).as_posix(): p for p in pack.rglob("*") if p.is_file()
        }
        archive(dest, mode, files)
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    make(*map(Path, sys.argv[1:]))
