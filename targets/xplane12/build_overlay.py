# SPDX-License-Identifier: GPL-3.0-or-later
"""Compile a single-tile overlay, then decode and check it with DSFTool."""

import argparse
import json
import math
import subprocess
from pathlib import Path


def build(root, tool):
    p = json.loads((root / "placement.json").read_text(encoding="utf-8"))
    package = root / "Custom Scenery" / Path(p["obj"]).stem
    if not (package / p["obj"]).is_file():
        raise FileNotFoundError(p["obj"])
    lat, lon = math.floor(p["lat"]), math.floor(p["lon"])
    e = p["exclusion"]
    west, south, east, north = (
        e[key]
        for key in (
            "longitudeMinimum",
            "latitudeMinimum",
            "longitudeMaximum",
            "latitudeMaximum",
        )
    )
    # The default object's anchor can lie outside the replacement footprint.
    if not (lon <= west < east <= lon + 1 and lat <= south < north <= lat + 1):
        raise ValueError("Expected an exclusion in the object's tile")
    box = f"{west}/{south}/{east}/{north}"
    exclusions = [f"PROPERTY sim/exclude_obj {box}"]
    if e.get("exclude_fac", True):
        exclusions.append(f"PROPERTY sim/exclude_fac {box}")
    properties = "\n".join(exclusions)
    folder = package / "Earth nav data" / f"{lat // 10 * 10:+03d}{lon // 10 * 10:+04d}"
    folder.mkdir(parents=True, exist_ok=True)
    dsf = folder / f"{lat:+03d}{lon:+04d}.dsf"
    source = root / "overlay.txt"
    result = root / "decoded.txt"
    source.write_text(
        f"""A
800
DSF2TEXT

PROPERTY sim/planet earth
PROPERTY sim/overlay 1
PROPERTY sim/west {lon}
PROPERTY sim/east {lon + 1}
PROPERTY sim/south {lat}
PROPERTY sim/north {lat + 1}
PROPERTY sim/require_object 1/0
{properties}
OBJECT_DEF {p["obj"]}
OBJECT 0 {p["lon"]} {p["lat"]} {p["heading"]}
""",
        encoding="ascii",
    )
    subprocess.run([tool, "--text2dsf", source, dsf], check=True)
    subprocess.run([tool, "--dsf2text", dsf, result], check=True)
    lines = result.read_text(encoding="utf-8").splitlines()
    decoded = [line for line in lines if line.startswith("PROPERTY sim/exclude_")]
    if sorted(decoded) != sorted(exclusions):
        raise ValueError(decoded)
    for line in source.read_text().splitlines():
        if line.startswith(("PROPERTY ", "OBJECT_DEF ")) and line not in lines:
            raise ValueError(line)
    [obj] = [line.split() for line in lines if line.startswith("OBJECT ")]
    if obj[1] != "0" or any(
        abs(float(a) - p[k]) > tol
        for a, k, tol in zip(
            obj[2:], ("lon", "lat", "heading"), (1e-5, 1e-5, 0.01), strict=True
        )
    ):
        raise ValueError(obj)
    print(dsf, obj)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("tool", type=Path)
    args = parser.parse_args()
    build(args.root, args.tool)
