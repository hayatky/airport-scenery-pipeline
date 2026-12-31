# SPDX-License-Identifier: GPL-3.0-or-later
"""Repeat the measured surveys and verify the selected extracted pack."""

import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path


def check(home, mode, root, paths):
    sel = json.loads((home / "selection.json").read_bytes())
    name = sel["rows"][0]["id"].removeprefix("RJSM_B05Main")
    if (
        len(set(p.resolve() for p in paths)) != len(paths)
        or len(paths) < 2
        or mode not in ("A", "B")
    ):
        raise ValueError("tiles/mode")
    if name == "Gable" and mode == "B":
        from gable_reason import diagnose
        from limit import run

        checks = [(run, (sel, paths)), (diagnose, (sel, paths))]
    elif name == "East":
        from east_query import run

        checks = [(run, (paths,))]
    else:
        raise ValueError("trial")
    pack = root / f"Custom Scenery/RJSM_B05_{name}Trial"
    hashes = {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in pack.rglob("*")
        if p.is_file()
    }
    if hashes != json.loads((home / f"{mode}-files.json").read_bytes()) or len(
        hashes
    ) != (1 if mode == "A" else 5):
        raise ValueError("pack mismatch")
    for (fn, args), expected in zip(
        checks, (home / "reports.sha256").read_text().splitlines(), strict=True
    ):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn(*args)
        if hashlib.sha256(buf.getvalue().strip().encode()).hexdigest() != expected:
            raise ValueError("lower tiles changed")
    print("PASS", name, mode, len(hashes), len(paths))


if __name__ == "__main__":
    check(
        Path(__file__).resolve().parent,
        sys.argv[1],
        Path(sys.argv[2]),
        list(map(Path, sys.argv[3:])),
    )
