# SPDX-License-Identifier: GPL-3.0-or-later
"""Check all local coordinates, bounds and inputs. Select buildings explicitly."""

import argparse
import itertools
import json
import math
from pathlib import Path
from uuid import UUID

HERE = Path(__file__).resolve().parent
spec = json.loads((HERE / "dimensions.json").read_text())
heights = json.loads((HERE / "elevations.json").read_text())
terminal = json.loads((HERE.parents[1] / "layout.json").read_text())["terminal"]
parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--enable", action="append", choices=sorted(spec), default=[])
args = parser.parse_args()
guids = {
    UUID(json.loads(p.read_text())["guid"]) for p in HERE.parent.glob("*/manifest.json")
}
rows = {}
summary = json.loads((args.output / "summary.json").read_text())
for name, (x, y, *_) in spec.items():
    cfg = json.loads((HERE / name / "manifest.json").read_text())
    guid = UUID(cfg["guid"])
    loc = cfg["placement"]
    if guid.version != 4 or guid in guids or loc["heading"] != terminal["heading_deg"]:
        raise ValueError(name)
    guids.add(guid)
    angle = math.radians(loc["heading"])
    east = (loc["lon"] - terminal["lon"]) * 84512
    north = (loc["lat"] - terminal["lat"]) * 111048
    delta = math.dist(
        (x, y),
        (
            east * math.cos(angle) - north * math.sin(angle),
            east * math.sin(angle) + north * math.cos(angle),
        ),
    )
    folder = args.output / name
    qa = json.loads((folder / "qa.json").read_text())
    if (
        delta > 0.01
        or not qa["passed"]
        or len(qa["lods"]) != 4
        or len(summary[name]) != 4
    ):
        raise ValueError(name)
    corners = heights[name][1:]
    clearance = []
    limits = []
    for result in qa["lods"].values():
        m = result["metrics"]
        if any(
            m[k]
            for k in (
                "boundary_edges",
                "absolute_image_paths",
                "unapplied_modifier_objects",
                "nested_collection_objects",
                "unused_font_count",
            )
        ):
            raise ValueError(name)
        bounds = m["world_bounds"]
        clearance.append(min(corners) - heights[name][0] - bounds["min"][2])
        limits.append(bounds)
    if min(clearance) <= 0:
        raise ValueError(name)
    for prefix in cfg["materials"].values():
        for suffix in ("BaseColor", "Normal", "Metallic", "Roughness", "Emissive"):
            if not (folder / "textures" / f"{prefix}_{suffix}.png").is_file():
                raise FileNotFoundError(prefix)
    rows[name] = dict(
        enabled=name in args.enable,
        manifest=f"{name}/manifest.json",
        guid=str(guid),
        placement=loc,
        coordinate_roundtrip_m=round(delta, 5),
        min_skirt_below_sample_m=round(min(clearance), 3),
        bounds_xy=[
            [
                x + min(a["min"][0] for a in limits),
                y + min(a["min"][1] for a in limits),
            ],
            [
                x + max(a["max"][0] for a in limits),
                y + max(a["max"][1] for a in limits),
            ],
        ],
    )
for a, b in itertools.combinations(rows, 2):
    first, second = rows[a]["bounds_xy"], rows[b]["bounds_xy"]
    if all(first[0][i] < second[1][i] and second[0][i] < first[1][i] for i in range(2)):
        raise ValueError(f"Overlap: {a}, {b}")
print(json.dumps(rows, indent=2))
