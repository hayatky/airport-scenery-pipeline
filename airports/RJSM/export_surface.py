# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare fresh upstream handoffs without writing to the artists' input folders."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--access", type=Path, required=True)
    cli.add_argument("--apron", type=Path, required=True)
    cli.add_argument("--ground", type=Path, required=True, help="F02 with trees")
    cli.add_argument("--blender", required=True)
    cli.add_argument("--dsftool", required=True, type=Path)
    args = cli.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    env = dict(os.environ, RJSM_F02_PAYLOAD=str(args.ground.resolve() / "payload"))
    for kind, src, inputs in [
        (
            "access",
            args.access,
            [
                "verify.json",
                "mesh.json",
                "projected.json",
                "furniture.json",
                "projection.blend",
                "xp",
                "P2Portal*.glb",
            ],
        ),
        ("apron", args.apron, ["layers.json"]),
    ]:
        dest = out / kind
        dest.mkdir()
        for pattern in [*inputs, "textures", "projected"]:
            for f in src.glob(pattern):
                if f.is_dir():
                    shutil.copytree(
                        f,
                        dest / f.name,
                        ignore=shutil.ignore_patterns("Earth nav data", "*.decoded"),
                    )
                else:
                    shutil.copyfile(f, dest / f.name)
        options = ["--dsftool", args.dsftool.resolve(), "--blender", args.blender]
        script = HOME / "scenery" / kind / "handoff.py"
        cases = (
            [[]]
            if kind == "access"
            else [
                ["first", "--enable", "West", "Service"],
                ["Service", "--enable", "Service"],
            ]
        )
        for case in cases:
            subprocess.run(
                [sys.executable, script, dest, *case, *options], env=env, check=True
            )
            path = (
                dest
                / (case[0] if case else "native-road")
                / "payload/export_projected.py"
            )
            if path.read_bytes() != (HOME / "export_projected.py").read_bytes():
                raise ValueError("Handoff used a stale converter")


if __name__ == "__main__":
    main()
