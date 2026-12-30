# SPDX-License-Identifier: GPL-3.0-or-later
"""Stage an XP-only comparison against native P1 using frozen F02+A01 inputs."""

import argparse
import json
import math
import re
import shutil
from collections import Counter
from pathlib import Path

from targets.xplane12.bundle import compile_overlay

ROOT = Path(__file__).resolve().parent / "work/export"
SOURCE = ROOT / "access-a01-f02"
PARKING = {"P1", "Bays", "Bus", "Accessible", "Path", "Verge"}
OBJECTS = {"WaveRail", "Hedge", "Tree", "ParkingSign"}


def local_y(line):
    x, y = map(float, line.split()[1:3])
    return (x - 141.387777) * 84512 * math.sin(math.radians(5)) + (
        y - 40.696502
    ) * 111048 * math.cos(math.radians(5))


def filter_overlay(lines, restore):
    pol = [
        Path(record.split()[1]).stem
        for record in lines
        if record.startswith("POLYGON_DEF ")
    ]
    obj = [
        Path(record.split()[1]).stem
        for record in lines
        if record.startswith("OBJECT_DEF ")
    ]
    header = lines[
        : next(i for i, record in enumerate(lines) if record.startswith("POLYGON_DEF "))
    ]
    shapes = []
    places = []
    removed = Counter()
    for i, line in enumerate(lines):
        if line.startswith("BEGIN_POLYGON "):
            start = i
        if line == "END_POLYGON":
            shape = lines[start : i + 1]
            name = pol[int(shape[0].split()[1])]
            layer = name.split("_")[0]
            group = layer if layer in PARKING else None
            if (
                layer.startswith("Cross")
                and max(
                    local_y(record)
                    for record in shape
                    if record.startswith("POLYGON_POINT ")
                )
                < -30.9
            ):
                group = layer + "South"
            if group and group not in restore:
                removed[name] += 1
            else:
                shapes.append((name, shape))
        if line.startswith("OBJECT "):
            _, idx, coords = line.split(" ", 2)
            name = obj[int(idx)]
            group = name if name in OBJECTS else None
            if name == "KerbBlock" and local_y("PT " + coords) < -30.9:
                group = "SouthKerb"
            if group and group not in restore:
                removed[group] += 1
            else:
                places.append((name, coords))
    pnames = sorted({n for n, _ in shapes})
    onames = sorted({n for n, _ in places})
    result = header + [f"POLYGON_DEF {n}.pol" for n in pnames]
    for n, shape in shapes:
        result.append(f"BEGIN_POLYGON {pnames.index(n)} " + shape[0].split(" ", 2)[2])
        result.extend(shape[1:])
    result.extend("OBJECT_DEF objects/" + n + ".obj" for n in onames)
    result.extend(f"OBJECT {onames.index(n)} {coords}" for n, coords in places)
    return result, removed


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run")
    cli.add_argument("--dsftool", required=True, type=Path)
    cli.add_argument(
        "--restore",
        choices=sorted(
            PARKING
            | OBJECTS
            | {"SouthKerb", "CrossArrivalSouth", "CrossDepartureSouth"}
        ),
        action="append",
        default=[],
    )
    args = cli.parse_args()
    if not re.fullmatch("[A-Za-z0-9_-]+", args.run):
        cli.error("Use a simple name")
    for mode in ("trees", "bare"):
        src = SOURCE / mode
        dest = ROOT / args.run / mode / "xp"
        dest.mkdir(parents=True)
        pack = dest / "Custom Scenery/RJSM_Landside_F02"
        original = src / "xp/Custom Scenery"
        lines, removed = filter_overlay(
            (src / "entry.in").read_text().splitlines(), args.restore
        )
        assert not any(
            "exclude_" in record or "NETWORK_DEF" in record for record in lines
        )
        for record in lines:
            if not record.startswith(("OBJECT_DEF ", "POLYGON_DEF ")):
                continue
            rel = Path(record.split()[1])
            source = original / pack.name / rel
            (pack / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, pack / rel)
            for directive in source.read_text().splitlines():
                if directive.startswith("TEXTURE"):
                    tex = directive.split()[-1]
                    shutil.copyfile(source.parent / tex, (pack / rel).parent / tex)
        shutil.copytree(
            original / "RJSM_Landside_A01", pack.parent / "RJSM_Landside_A01"
        )
        compile_overlay(dest, pack, args.dsftool.resolve(), 40, 141, lines)
        (dest.parent / "removed.json").write_text(json.dumps(removed, indent=2) + "\n")
        print(mode, removed)


if __name__ == "__main__":
    main()
