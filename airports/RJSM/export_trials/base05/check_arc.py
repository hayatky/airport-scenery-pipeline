# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline full-tile and expanded trial verification."""

import contextlib
import hashlib
import io
import json
import sys
from pathlib import Path

from limit import run


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def normalized(text):
    return hashlib.sha256(
        "\n".join(x.strip() for x in text.splitlines() if x.strip()).encode()
    ).hexdigest()


def check(root, mode, expanded, paths):
    if (
        mode not in ("A", "B")
        or len(set(p.resolve() for p in paths)) != len(paths)
        or len(paths) < 2
    ):
        raise ValueError("tiles")
    expected = json.loads((root / f"{mode}-files.json").read_bytes())
    folder = expanded / "Custom Scenery" / "RJSM_B05_ArcTrial"
    actual = {
        p.relative_to(expanded).as_posix(): sha(p)
        for p in folder.rglob("*")
        if p.is_file()
    }
    if actual != expected or len(actual) != (1 if mode == "A" else 5):
        raise ValueError("wrong trial or extra files")
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        run(json.loads((root / "selection.json").read_bytes()), paths)
    if normalized(buffer.getvalue()) != (root / "survey.sha256").read_text().strip():
        raise ValueError("lower tiles survey differs")
    print("PASS", mode, len(actual), "files", len(paths), "lower tiles")


if __name__ == "__main__":
    check(
        Path(__file__).resolve().parent,
        sys.argv[1],
        Path(sys.argv[2]),
        list(map(Path, sys.argv[3:])),
    )
