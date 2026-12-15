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
    cli.add_argument("--icao")
    cli.add_argument(
        "--airport-config", type=Path, help="Validate against airport.json"
    )
    return cli


def airport_icao(args):
    if args.airport_config is None:
        return args.icao
    code = json.loads(args.airport_config.read_text(encoding="utf-8")).get("icao")
    if not isinstance(code, str) or not re.fullmatch("[A-Z]{4}", code):
        raise ValueError("Invalid ICAO in airport config")
    if args.icao is not None and args.icao != code:
        raise ValueError("ICAO conflicts with airport config")
    return code


def manifest_icao(cfg):
    match = re.match(r"([A-Z]{4})_", cfg["asset"])
    return match[1] if match else None


def validate_manifest(cfg, icao=None):
    """Resolve the airport without treating an arbitrary creator name as an ICAO."""
    asset = cfg["asset"]
    code = manifest_icao(cfg)
    if (icao is not None and code != icao) or ("icao" in cfg and cfg["icao"] != code):
        raise ValueError(
            f"ICAO mismatch for asset {asset}: expected {icao or cfg.get('icao')}"
        )
    for key in ("xplane12_movable_jetway", "msfs_movable_jetway"):
        if key in cfg and (
            cfg.get("replace_airport_jetways") is not True
            or not isinstance(cfg[key], dict)
            or not cfg[key]
        ):
            raise ValueError(
                f"{key} requires settings and replace_airport_jetways=true"
            )
    sizes = cfg.get("min_size")
    if (
        not isinstance(sizes, list)
        or len(sizes) != 4
        or any(type(n) is not int for n in sizes)
        or not (sizes[0] > sizes[1] > sizes[2] > sizes[3] == 0)
    ):
        raise ValueError(
            f"Invalid min_size for {asset}: expected four descending integers ending in 0"
        )
    if code:
        for source in (cfg, cfg["placement"], *placements(cfg, "msfs2024")):
            for key in ("msfs_airport", "msfs_control_tower_airport"):
                airport = source.get(key)
                if airport and (
                    not isinstance(airport, dict) or airport.get("ident") != code
                ):
                    raise ValueError(
                        f"Unsupported airport override: {key} ident must match {code}"
                    )
    return code


def movable_source(work, directory):
    """Resolve an export directory relative to this asset's work directory."""
    if (
        not isinstance(directory, str)
        or not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", directory)
        or {".", ".."}.intersection(directory.split("/"))
    ):
        raise ValueError(f"Invalid movable jetway source: {directory}")
    source = (work / directory).resolve()
    if not source.is_relative_to(work.resolve()):
        raise ValueError("Jetway source outside work directory")
    return source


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


def inputs(pairs, *, icao=None):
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
    if icao is None:
        icao = next((code for _, cfg in models if (code := manifest_icao(cfg))), None)
    for _, cfg in models:
        validate_manifest(cfg, icao)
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
