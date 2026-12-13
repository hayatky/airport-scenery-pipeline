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


def inputs(pairs):
    models = []
    names, prefixes, guids = set(), set(), set()
    for work, manifest in pairs:
        cfg = json.loads(manifest.read_text(encoding="utf-8"))
        for key, seen in (("asset", names), ("prefix", prefixes)):
            name = cfg[key]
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
    instances = cfg.get("instances", [base])
    if not instances:
        raise ValueError("Empty instances")
    for instance in instances:
        p = base | instance | instance.get(target + "_placement", {})
        if not (
            -90 <= p["lat"] < 90 and -180 <= p["lon"] < 180 and 0 <= p["heading"] < 360
        ):
            raise ValueError(f"Invalid placement for {cfg['asset']}")
        yield p
