# SPDX-License-Identifier: GPL-3.0-or-later
"""XP D. Keep all non-OBJ entries byte identical to trial C."""

import json
import shutil
import sys
import zipfile
from pathlib import Path

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.shared import digest, require_hash, sums


def prepare(c, src, out):
    require_hash(
        c / "SHA256SUMS",
        "be2534149fca085ff13683d1d878d0b99d396ee11b9c6faf3d42aefd23c4fe34",
    )
    for line in (c / "SHA256SUMS").read_text().splitlines():
        h, p = line.split("  ", 1)
        require_hash(c / p, h)
    name = "RJSM_B05MainArc"
    require_hash(
        src / "models" / name / (name + ".blend"),
        "deb77e5ae14f6ada3e921de2a3a3dd52cc70efff8609815bc222b9d47f5c7aef",
    )
    if json.loads((src / "handoff/ms/plan.json").read_bytes())["models"] != {
        name: [6088, 3040, 1180, 228]
    }:
        raise ValueError("LOD")
    out.mkdir()
    with zipfile.ZipFile(c / "C.zip") as z:
        z.extractall(out / "base")
    before = json.loads((c / "C-files.json").read_bytes())
    files = {
        k: out / "base" / k
        if k.endswith(".dsf")
        else src / "xp/Custom Scenery/RJSM_B05_arc04/objects" / Path(k).name
        for k in before
    }
    if [k for k, v in files.items() if digest(v) != before[k]] != [
        "Custom Scenery/RJSM_B05_ArcTrial/objects/RJSM_B05MainArc_Opaque.obj"
    ]:
        raise ValueError("Unexpected change")
    dest = out / "handoff"
    dest.mkdir()
    archive(dest, "D", files)
    for p in ("limit.py", "survey.py", "survey.sha256", "selection.json"):
        shutil.copyfile(c / p, dest / p)
    (dest / "check_arc.py").write_text(
        (c / "check_arc.py").read_text().replace('mode != "C"', 'mode != "D"')
    )
    doc = (
        (c / "windows.md")
        .read_text()
        .replace("C（ready03", "D（ready04")
        .replace("旧A/B", "旧A/B/C")
        .replace("C.zip", "D.zip")
        .replace("check_arc.py C", "check_arc.py D")
        .replace("Bとの差", "Cとの差")
    )
    (dest / "windows.md").write_text(
        doc
        + "\n最優先はwindows-xp-arcCのviews05_extra.pyと同じground-night（12:00 UTC）。左扉下 x782〜878、y745付近の明線を同じ露出で比較。両端edge・edgeL、昼と薄暮の扉の欠け、far1〜4の切替も確認。\n"
    )
    (dest / "READY").write_text(sums(dest) + "\n")


if __name__ == "__main__":
    prepare(*map(Path, sys.argv[1:]))
