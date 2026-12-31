# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline check of the separate base overlay and all lower dumps."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

PACK = "Custom Scenery/RJSM_B05_Base"
TILE = "Earth nav data/+40+140/+40+141.dsf"


def verify(home, root):
    folder = root / PACK
    if {
        p.name
        for p in folder.parent.iterdir()
        if p.name.lower().startswith("rjsm_b05_")
    } != {folder.name}:
        raise ValueError("missing pack or other base trial")
    files = json.loads((home / "base-files.json").read_bytes())
    if (
        any(p.is_symlink() for p in [folder, *folder.rglob("*")])
        or {
            p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.rglob("*")
            if p.is_file()
        }
        != files
    ):
        raise ValueError("unexpected runtime")
    return len(files)


def fingerprint(text, arc):
    if arc:
        text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    return hashlib.sha256(text.strip().encode()).hexdigest()


def lower(home, paths):
    if len(paths) != 2 or len(set(paths)) != 2:
        raise ValueError("expected unchanged two lower tiles")
    for name in json.loads((home / "placements.json").read_bytes()):
        wd = home / name
        arc = name == "Arc"
        commands = [["limit.py", "selection.json"]]
        if name == "Gable":
            commands.append(["gable_reason.py"])
        if name == "East":
            commands = [["east_query.py"]]
        hashes = (
            (wd / ("survey.sha256" if arc else "reports.sha256"))
            .read_text()
            .splitlines()
        )
        for cmd, expected in zip(commands, hashes, strict=True):
            result = subprocess.check_output(
                [sys.executable, "-B", *cmd, *paths], cwd=wd, text=True
            )
            if fingerprint(result, arc) != expected:
                raise ValueError(f"{name} lower survey changed")


if __name__ == "__main__":
    home = Path(__file__).resolve().parent
    count = verify(home, Path(sys.argv[1]))
    lower(home, [Path(p).resolve() for p in sys.argv[2:]])
    print("PASS", count, "runtime files, both lower surveys")
