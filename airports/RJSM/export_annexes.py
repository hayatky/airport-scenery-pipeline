# SPDX-License-Identifier: GPL-3.0-or-later
"""Select locally converted annexes independently per sim. Default is empty."""

import argparse
import csv
import json
import re
import shutil
import struct
from pathlib import Path

from airports.RJSM.export_candidate import HOME, save
from targets.msfs2024.bundle import scene_xml
from targets.msfs2024.scaffold import write_xml
from targets.xplane12.bundle import bundle

EXPORT = HOME / "work/export"
BASE = EXPORT / "annex-c01"
TARGETS = {
    "Cargo": {"Cargo_Terminal.fac"},
    "Office": {"White_Office.fac", "high_universal_01_flat.fac"},
}


def read(path):
    return json.loads(path.read_text())


def single(value):
    return struct.unpack("f", struct.pack("f", value))[0]


def padded(points, bounds):
    # At RJSM adjacent single-precision values are ~1.29 m E/W and ~0.42 m N/S.
    result = []
    for i, edge in enumerate(bounds):
        step = (2**-16, 2**-18)[i % 2]
        values = [single(pt[i % 2]) for pt in points]
        result.append(
            round(
                min(edge, min(values) - step)
                if i < 2
                else max(edge, max(values) + step),
                10,
            )
        )
    for cast in (float, single):
        w, s, e, n = map(cast, result)
        if not all(w < cast(x) < e and s < cast(y) < n for x, y in points):
            raise ValueError("Collapsed or marginal facade rectangle")
    return result


def rectangles():
    with (EXPORT / "survey01/xp-fac.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    terminal = read(EXPORT / "terminal-n01/manifest.json")["placement"][
        "xplane12_exclusions"
    ]
    boxes = {}
    for name, names in TARGETS.items():
        matches = [r for r in rows if r["fac"] in names]
        if len(matches) != len(names) or {r["fac"] for r in matches} != names:
            raise ValueError("Recheck baseline")
        x = [float(r["start_lon"]) for r in matches]
        y = [float(r["start_lat"]) for r in matches]
        w, e, s, n = [
            round(v, 9)
            for v in (
                min(x) - 0.000004,
                max(x) + 0.000004,
                min(y) - 0.000003,
                max(y) + 0.000003,
            )
        ]
        w, s, e, n = padded(list(zip(x, y, strict=True)), (w, s, e, n))
        # Reject even a bounding-box touch with any other surveyed facade.
        for r in rows:
            if r not in matches and not (
                float(r["east"]) < w
                or float(r["west"]) > e
                or float(r["north"]) < s
                or float(r["south"]) > n
            ):
                raise ValueError(r["fac"])
        for b in terminal:
            if not (
                b["longitudeMaximum"] < w
                or b["longitudeMinimum"] > e
                or b["latitudeMaximum"] < s
                or b["latitudeMinimum"] > n
            ):
                raise ValueError("Terminal conflict")
        boxes[name] = dict(
            longitudeMinimum=w,
            longitudeMaximum=e,
            latitudeMinimum=s,
            latitudeMaximum=n,
            exclude_obj=False,
            exclude_fac=True,
            exclude_for=False,
        )
    return boxes


def main():
    handoff = read(HOME / "work/annexes/c/handoff.json")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run")
    for key, options in (("xp", handoff), ("msfs", handoff), ("exclude", TARGETS)):
        cli.add_argument("--" + key, action="append", choices=list(options), default=[])
    cli.add_argument("--dsftool", type=Path)
    args = cli.parse_args()
    if (
        not re.fullmatch("[A-Za-z0-9_-]+", args.run)
        or not set(args.exclude) <= set(args.xp)
        or (args.xp and not args.dsftool)
    ):
        cli.error(
            "Use a new name, supply DSFTool for XP and select any exclusion's building first"
        )
    out = BASE / args.run
    out.mkdir()
    pairs = []
    models = []
    flags = {}
    boxes = rectangles()
    for name, info in handoff.items():
        src = EXPORT / f"annex-c01-{name}"
        cfg = read(src / "manifest.json")
        if (
            info["enabled"]
            or cfg != read(HOME / "scenery/annexes" / info["manifest"])
            or cfg["placement"] != info["placement"]
            or cfg["guid"] != info["guid"]
        ):
            raise ValueError(name)
        flags[name] = dict(
            xp=name in args.xp, msfs=name in args.msfs, exclude_fac=name in args.exclude
        )
        if name in args.msfs:
            folder = out / "msfs" / name
            folder.mkdir(parents=True)
            for file in ("manifest.json", cfg["asset"] + ".blend"):
                shutil.copyfile(src / file, folder / file)
            for directory in ("textures", "packed/msfs2024"):
                shutil.copytree(src / directory, folder / directory)
            models.append((folder, cfg))
        if name in args.xp:
            manifest = out / f"{name}.json"
            if name in args.exclude:
                cfg = dict(
                    cfg,
                    placement=dict(cfg["placement"], xplane12_exclusions=[boxes[name]]),
                )
            save(manifest, cfg)
            pairs.append((src, manifest))
    if pairs:
        bundle(
            out / "xp",
            pairs,
            args.dsftool.resolve(),
            icao="RJSM",
            package_name="RJSM_Annexes",
        )
    if models:
        scene = scene_xml(models)
        if [e.tag for e in scene] != ["SceneryObject"] * len(models):
            raise ValueError("Unexpected scene change")
        write_xml(out / "msfs/placement.xml", scene)
    save(out / "selection.json", flags)


if __name__ == "__main__":
    main()
