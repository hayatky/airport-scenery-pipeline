# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the exclusion-only trial and repeat both lower-tile surveys."""

import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path

from gable_reason import diagnose
from limit import run


def normalized(text):
    return hashlib.sha256(text.strip().encode()).hexdigest()


def main(root, paths):
    home = Path(__file__).resolve().parent
    pack = root / "Custom Scenery/RJSM_B05_GableTrial"
    dsf = pack / "Earth nav data/+40+140/+40+141.dsf"
    if [p for p in pack.rglob("*") if p.is_file()] != [dsf] or hashlib.sha256(
        dsf.read_bytes()
    ).hexdigest() != "d9826d70be3839b04add5ed3506d7da9dc47c9541abd4c2925df36e1fa130d2e":
        raise ValueError("wrong A")
    sel = json.loads((home / "selection.json").read_bytes())
    for fn, digest in zip(
        (run, diagnose), (home / "reports.sha256").read_text().splitlines(), strict=True
    ):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn(sel, paths)
        if normalized(buf.getvalue()) != digest:
            raise ValueError("survey changed")
    print("PASS Gable A only", len(paths), "tiles")


if __name__ == "__main__":
    main(Path(sys.argv[1]), list(map(Path, sys.argv[2:])))
