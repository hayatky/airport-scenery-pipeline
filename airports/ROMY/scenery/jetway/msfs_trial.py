# SPDX-License-Identifier: GPL-3.0-or-later
"""Build all Miyako jetways in fresh directories. Official export requires Asobo."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from targets.msfs2024.bundle import bundle

from .maps import generate
from .msfs_layout import BRIDGES, HERE, TEE_M
from .msfs_network import network

ROOT = HERE.parents[3]


def inspect(base, work, config):
    result = work / "qa.json"
    subprocess.run(
        [
            *base,
            work / (config["asset"] + ".blend"),
            "-P",
            ROOT / "tools/inspect_asset.py",
            "--",
            "--all-lods",
            "--profile-family",
            "building",
            "--strict-warnings",
            "--output",
            result,
        ],
        check=True,
    )
    if not json.loads(result.read_text(encoding="utf-8"))["passed"]:
        raise ValueError(result)


def create(output, blender, official=False, baseline=None, stock=None, tee_m=TEE_M):
    if baseline and (not official or not stock):
        raise ValueError("Provide --official and --stock for a full SDK build")
    routes = (
        network(json.loads(stock.read_text(encoding="utf-8-sig")), tee_m)
        if stock
        else None
    )
    output = output.resolve()
    output.mkdir(parents=True)
    base = [blender, "-b", "--factory-startup", "--python-exit-code", "1"]
    pairs = []
    for bridge in BRIDGES:
        cfg = bridge.config()
        work = output / cfg["asset"]
        work.mkdir()
        manifest = work / "manifest.json"
        manifest.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        generate(work / "source", cfg["prefix"])
        cmd = [*base, "-P", HERE / "msfs_model.py", "--", work]
        subprocess.run(cmd, check=True)
        inspect(base, work, cfg)
        subprocess.run(
            [
                sys.executable,
                ROOT / "tools/pack_textures.py",
                work / "source",
                work / "packed",
                cfg["prefix"],
                "--flip-normal-y",
            ],
            check=True,
        )
        subprocess.run(
            [*cmd, "--rig", *(["--official"] if official else [])], check=True
        )
        pairs.append((work, manifest))
    if routes:
        work, manifest = pairs[0]
        (work / "taxiways.json").write_text(
            json.dumps(routes, indent=2) + "\n", encoding="utf-8"
        )
        # Attach the network once, to the bundle only. Keep rig inputs reusable.
        config = json.loads(manifest.read_text(encoding="utf-8"))
        config["msfs_taxiway_network_path"] = "taxiways.json"
        combined = work / "bundle.json"
        combined.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        pairs[0] = (work, combined)
    if baseline:
        for facility in (
            "tower",
            "terminal",
            "annex",
            "maintenance",
            "cargo",
            "rescue",
        ):
            pairs.append(
                (baseline / facility, HERE.parent / facility / "manifest.json")
            )
        bundle(output / "SDK", pairs, icao="ROMY", version="0.4.0")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--blender", required=True)
    cli.add_argument("--official", action="store_true")
    cli.add_argument("--baseline", type=Path)
    cli.add_argument("--stock", type=Path, help="Local ROMY SimConnect facility JSON")
    cli.add_argument(
        "--tee-m", type=float, default=TEE_M, help="Gate 1–3 teeOffset1 in metres"
    )
    create(**vars(cli.parse_args()))
