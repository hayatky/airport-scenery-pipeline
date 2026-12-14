# SPDX-License-Identifier: GPL-3.0-or-later
"""Read repeated --asset WORK MANIFEST pairs in a stable order."""

import argparse
import json
import re
from pathlib import Path
from uuid import UUID


def parser(description):
    cli = argparse.ArgumentParser(description=description)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--asset",
        nargs=2,
        metavar=("WORK", "MANIFEST"),
        type=Path,
        action="append",
        required=True,
    )
    return cli


def texture_sets(cfg):
    """Yield OBJ stem, texture prefix, and optional material role."""
    asset = cfg["asset"]
    if "materials" not in cfg:
        yield asset, cfg["prefix"], None
        return
    if not cfg["materials"] or "prefix" in cfg:
        raise ValueError("Expected nonempty materials or a single prefix")
    for role, prefix in cfg["materials"].items():
        if not re.fullmatch(r"[A-Za-z0-9_-]+", role):
            raise ValueError("Invalid material role")
        yield f"{asset}_{role}", prefix, role


def inputs(pairs):
    models = []
    names, prefixes, guids = set(), set(), set()
    for work, manifest in pairs:
        cfg = json.loads(manifest.read_text(encoding="utf-8"))
        identifiers = [("asset", cfg["asset"], names)]
        for stem, prefix, role in texture_sets(cfg):
            identifiers.append(("prefix", prefix, prefixes))
            if role:
                identifiers.append(("object", stem, names))
        for key, name, seen in identifiers:
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name) or name.casefold() in seen:
                raise ValueError(f"Invalid or duplicate {key}: {name}")
            seen.add(name.casefold())
        guid = UUID(cfg["guid"])
        if guid in guids:
            raise ValueError(f"Duplicate GUID: {guid}")
        guids.add(guid)
        models.append((work, cfg))
    if not models:
        raise ValueError("No assets")
    return sorted(models, key=lambda pair: pair[1]["asset"])


def placements(cfg, target):
    """Instances replace the single placement. Exclusions remain asset-wide."""
    base = cfg.get("placement", {})
    if "instances" in cfg and "instances" in base:
        raise ValueError("Specify instances only once")
    instances = cfg.get("instances", base.get("instances", [{}]))
    if not instances:
        raise ValueError("Empty instances")
    key = target + "_placement"
    for instance in instances:
        # Parent simulator coordinates are absolute defaults, not deltas.
        # Explicit instance coordinates must not collapse onto the same point.
        p = base | base.get(key, {}) | instance | instance.get(key, {})
        if not (
            -90 <= p["lat"] < 90 and -180 <= p["lon"] < 180 and 0 <= p["heading"] < 360
        ):
            raise ValueError(f"Invalid placement for {cfg['asset']}")
        yield p
