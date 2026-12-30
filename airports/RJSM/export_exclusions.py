# SPDX-License-Identifier: GPL-3.0-or-later
"""Local overlap diagnostics for the f01 slice. Never deploy or replace airport data."""

import argparse
import csv
import json
import math
import re
from pathlib import Path

from targets.msfs2024.bundle import scene_xml
from targets.msfs2024.scaffold import write_xml
from targets.xplane12.bundle import bundle

EXPORT = Path(__file__).resolve().parent / "work/export"
# Counts in the measured XP12 baseline. Treat changes as a new survey.
FACADES = {
    "term_roof_elements_01.fac": 1,
    "term_building_Slab_03.fac": 2,
    "term_building_Levels_02.fac": 1,
    "term_building_Ground_02.fac": 1,
    "term_building_Tall_02.fac": 2,
}


def xp_boxes(path):
    with path.open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    boxes = []
    selected = []
    for name, count in FACADES.items():
        group = [
            r
            for r in rows
            if r["fac"] == name
            and 141.38728 <= float(r["start_lon"]) <= 141.38810
            and 40.69631 <= float(r["start_lat"]) <= 40.69672
        ]
        if len(group) != count:
            raise ValueError(f"Recheck facade starts: {name}")
        selected.extend(group)
    for r in selected:
        x, y = float(r["start_lon"]), float(r["start_lat"])
        # Approximately half a metre each way, leaving all other starts alone.
        boxes.append(
            dict(
                longitudeMinimum=round(x - 0.000006, 9),
                longitudeMaximum=round(x + 0.000006, 9),
                latitudeMinimum=round(y - 0.000005, 9),
                latitudeMaximum=round(y + 0.000005, 9),
                exclude_obj=False,
                exclude_fac=True,
                exclude_for=False,
            )
        )
    for r in rows:
        inside = any(
            b["longitudeMinimum"] <= float(r["start_lon"]) <= b["longitudeMaximum"]
            and b["latitudeMinimum"] <= float(r["start_lat"]) <= b["latitudeMaximum"]
            for b in boxes
        )
        if inside != (r in selected):
            raise ValueError(f"Unintended facade selection: {r}")
    return boxes


def building_ring(p):
    # Inset from f01 foundation x=-9.51..25, y=5.4..15. No link or apron.
    angle = math.radians(p["heading"])
    c, s = math.cos(angle), math.sin(angle)
    return [
        [
            round(p["lat"] + (y * c - x * s) / 111050, 9),
            round(p["lon"] + (x * c + y * s) / 84520, 9),
        ]
        for x, y in [(-9, 6), (24, 6), (24, 14), (-9, 14)]
    ]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run")
    cli.add_argument("--xp-facades", type=Path, metavar="CSV")
    cli.add_argument("--msfs-building", action="store_true")
    cli.add_argument("--dsftool", required=True, type=Path)
    args = cli.parse_args()
    if not re.fullmatch("[A-Za-z0-9_-]+", args.run):
        cli.error("Use an unused run name")
    base = EXPORT / "terminal-f01"
    cfg = json.loads((base / "manifest.json").read_text())
    p = cfg["placement"]
    if (
        p != {"lat": 40.696502, "lon": 141.387777, "heading": 5, "approximate": True}
        or cfg["asset"] != "RJSM_Terminal"
    ):
        raise ValueError("Unexpected f01 placement")
    if args.xp_facades:
        p["xplane12_exclusions"] = xp_boxes(args.xp_facades)
    if args.msfs_building:
        p["msfs_building_exclusion"] = building_ring(p)
    out = EXPORT / args.run
    out.mkdir()
    manifest = out / "manifest.json"
    manifest.write_text(json.dumps(cfg, indent=2) + "\n")
    bundle(
        out / "xp",
        [(base, manifest)],
        args.dsftool.resolve(),
        icao="RJSM",
        package_name="RJSM_Misawa",
    )
    scene = scene_xml([(base, cfg)])
    write_xml(out / "placement.xml", scene)
    if [node.tag for node in scene] != (["Polygon"] if args.msfs_building else []) + [
        "SceneryObject"
    ]:
        raise ValueError("Unexpected scene changes")
    if args.msfs_building:
        attrs = {
            a.get("name")
            for a in scene.findall("Polygon/Attribute")
            if a.get("value") == "1"
        }
        if attrs != {
            "ExcludeDetectedBuildings",
            "ExcludeOSMBuildings",
            "ExcludeMSBuildings",
        }:
            raise ValueError("Unexpected exclusion type")


if __name__ == "__main__":
    main()
