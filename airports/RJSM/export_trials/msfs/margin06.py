# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract a single P1 amendment, keeping B47, access and native P2 fixed."""

import hashlib
import json
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.msfs.ms04 import PINS
from airports.RJSM.export_trials.msfs.parking import footprint
from airports.RJSM.export_trials.shared import digest, finish, require_hash

HERE = Path(__file__).parent
KEYS = {
    "projected/P1Margin.glb",
    "maps/RJSM_F02_shoulder_ALBD.png",
    "maps/RJSM_F02_shoulder_COMP.png",
    "maps/RJSM_F02_shoulder_NORM.png",
}


def build(base, prior, current, out):
    if not __debug__:
        raise RuntimeError("Checks required")

    def inventory(folder):
        return {
            p.relative_to(folder).as_posix(): digest(p)
            for p in folder.rglob("*")
            if p.is_file() and "probe" not in p.relative_to(folder).parts
        }

    a, b = inventory(prior), inventory(current)
    assert (
        hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest() == PINS["p1"]
    )
    assert a.keys() == b.keys() and {k for k in b if b[k] != a[k]} == KEYS
    require_hash(
        base / "candidate.zip",
        "6390051d04da71abe27f401b3a5d0a338be2e14e8fabbdbbe7566d2b8994d5eb",
    )
    out.mkdir()
    with (
        tempfile.TemporaryDirectory() as tmp,
        zipfile.ZipFile(base / "candidate.zip") as z,
    ):

        def get(k):
            return Path(z.extract(k, tmp))

        for k in KEYS:
            require_hash(get(k), a[k])
        path = "projected/P1Margin.glb"
        p, q = footprint(prior / path), footprint(current / path)
        overlaps = {
            name: q.intersection(footprint(get("projected/" + name + ".glb"))).area
            for name in ("TerminalDrive_asphalt", "Loop_asphalt")
        }
        assert max(overlaps.values()) < 0.001 and 94.33 < q.area < 94.35
        rows = [
            r for r in json.loads(z.read("projected.json")) if r["name"] == "P1Margin"
        ]
        assert len(rows) == 1 and rows[0]["triangles"] == 14
        table = Path(tmp) / "projected.json"
        table.write_text(json.dumps(rows, indent=2) + "\n")
        files = {k: current / k for k in KEYS}
        files.update({k: get(k) for k in ["export_projected.py", "asobo.py"]})
        files["projected.json"] = table
        archive(out, "candidate", files)
    (out / "candidate-files.json").rename(out / "files.json")
    (out / "stage_margin.py").write_text(
        (HERE / "stage_margin.py")
        .read_text()
        .replace("PATCH_PIN", digest(out / "files.json"))
    )
    (out / "changes.json").write_text(
        json.dumps(
            {
                "old_m2": p.area,
                "new_m2": q.area,
                "intersection_m2": overlaps,
                "changes": {k: [a[k], b[k]] for k in sorted(KEYS)},
            },
            indent=2,
        )
        + "\n"
    )
    shutil.copyfile(HERE / "margin06.md", out / "windows.md")
    finish(out, digest(out / "candidate.zip"))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
