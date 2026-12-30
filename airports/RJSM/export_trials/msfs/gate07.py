# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract a P2 gate amendment, preserving B47, P1 and access."""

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
NAMES = ["P2Gate_asphalt", "P2Aisles_asphalt"]
MODELS = {"projected/" + n + ".glb" for n in NAMES}
MAPS = {
    "maps/RJSM_A01_edge07_" + suffix + ".png" for suffix in ("ALBD", "COMP", "NORM")
}
KEYS = MODELS | MAPS | {"projected.json"}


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
        hashlib.sha256(json.dumps(a, sort_keys=True).encode()).hexdigest()
        == PINS["p2-native"]
    )
    assert (
        b.keys() - a.keys() == MAPS
        and not a.keys() - b.keys()
        and {k for k in b if b[k] != a.get(k)} == KEYS
    )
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

        for k in MODELS:
            require_hash(get(k), a[k])
        old = json.loads((prior / "projected.json").read_text())
        new = json.loads((current / "projected.json").read_text())
        assert old[:2] == [
            r for r in json.loads(z.read("projected.json")) if r["name"] in NAMES
        ]
        assert new == [
            dict(old[0], material="edge07", triangles=3, vertices=5),
            dict(old[1], triangles=219, vertices=211),
            *old[2:],
        ]
        rows = new[:2]
        gate, aisles = [footprint(current / ("projected/" + n + ".glb")) for n in NAMES]
        p = footprint(prior / ("projected/" + NAMES[0] + ".glb")).union(
            footprint(prior / ("projected/" + NAMES[1] + ".glb"))
        )
        q = gate.union(aisles)
        assert (
            13.37 < gate.area < 13.39
            and gate.intersection(aisles).area < 0.0001
            and p.symmetric_difference(q).area < 0.0001
        )
        for suffix in ("ALBD", "COMP", "NORM"):
            k = f"maps/RJSM_A01_asphalt_{suffix}.png"
            require_hash(get(k), b[k])
        table = Path(tmp) / "projected.json"
        table.write_text(json.dumps(rows, indent=2) + "\n")
        files = {k: current / k for k in KEYS}
        files.update(
            {k: current / k for k in b if k.startswith("maps/RJSM_A01_asphalt_")}
        )
        files.update({k: get(k) for k in ["export_projected.py", "asobo.py"]})
        files["projected.json"] = table
        archive(out, "candidate", files)
    (out / "candidate-files.json").rename(out / "files.json")
    (out / "stage_gate.py").write_text(
        (HERE / "stage_gate.py")
        .read_text()
        .replace("PATCH_PIN", digest(out / "files.json"))
    )
    (out / "changes.json").write_text(
        json.dumps(
            {
                "old_m2": p.area,
                "new_m2": q.area,
                "difference_m2": p.symmetric_difference(q).area,
                "edge_m2": gate.area,
                "extra_png_bytes": sum((current / k).stat().st_size for k in MAPS),
                "changes": {k: [a.get(k), b[k]] for k in sorted(KEYS)},
            },
            indent=2,
        )
        + "\n"
    )
    shutil.copyfile(HERE / "gate07.md", out / "windows.md")
    shutil.copyfile(HERE / "stage_margin.py", out / "stage_margin.py")
    shutil.copyfile(HERE / "gate_size.py", out / "gate_size.py")
    finish(out, digest(out / "candidate.zip"))


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
