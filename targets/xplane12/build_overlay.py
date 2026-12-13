# SPDX-License-Identifier: GPL-3.0-or-later
"""Compile a single-tile overlay, then decode and check it with DSFTool."""

import argparse
import json
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from targets.xplane12.bundle import compile_overlay, overlay


def build(root, tool):
    p = json.loads((root / "placement.json").read_text(encoding="utf-8"))
    package = root / "Custom Scenery" / Path(p["obj"]).stem
    if not (package / p["obj"]).is_file():
        raise FileNotFoundError(p["obj"])
    asset = Path(p["obj"]).stem
    if p["obj"] != f"objects/{asset}.obj":
        raise ValueError("Unexpected OBJ path")
    compile_overlay(
        root, package, tool, *overlay([(root, {"asset": asset, "placement": p})])
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("tool", type=Path)
    args = parser.parse_args()
    build(args.root, args.tool)
