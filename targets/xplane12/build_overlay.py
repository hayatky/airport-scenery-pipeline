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
    if "parts" in p:
        asset = p["asset"]
        config = {
            "asset": asset,
            "placement": p,
            "materials": {role: part["prefix"] for role, part in p["parts"].items()},
        }
        files = {f"{asset}_{role}": part["obj"] for role, part in p["parts"].items()}
    else:
        asset = Path(p["obj"]).stem
        config = {"asset": asset, "placement": p, "prefix": asset}
        files = {asset: p["obj"]}
    package = root / "Custom Scenery" / asset
    for stem, obj in files.items():
        if obj != f"objects/{stem}.obj":
            raise ValueError("Unexpected OBJ path")
        if not (package / obj).is_file():
            raise FileNotFoundError(obj)
    compile_overlay(root, package, tool, *overlay([(root, config)]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("tool", type=Path)
    args = parser.parse_args()
    build(args.root, args.tool)
