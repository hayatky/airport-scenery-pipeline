# SPDX-License-Identifier: GPL-3.0-or-later
"""Build and inspect a fresh smoke pack from the repository root."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from maps import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MANIFEST = HERE / "manifest.json"


def prepare(blender, run):
    if not run or Path(run).name != run or run in {".", ".."}:
        raise ValueError("Use a new directory name under work/")
    work = HERE.parents[1] / "work" / run
    work.mkdir(parents=True, exist_ok=False)
    config = json.loads(MANIFEST.read_text(encoding="utf-8"))
    generate(work / "source", config["prefix"])

    def invoke(*args):
        subprocess.run(args, cwd=ROOT, check=True)

    base = [blender, "-b", "--factory-startup", "--python-exit-code", "1"]
    invoke(*base, "-P", "tools/build_smoke_asset.py", "--", work, MANIFEST)
    for i in range(4):
        report = work / f"qa-lod{i}.json"
        invoke(
            *base,
            work / f"{config['asset']}.blend",
            "-P",
            "tools/inspect_asset.py",
            "--",
            "--collection",
            f"{i + 1}0_LOD{i}",
            "--profile",
            "tower" if not i else f"tower_lod{i}",
            "--output",
            report,
        )
        result = json.loads(report.read_text(encoding="utf-8"))
        if not result["passed"] or result["warnings"]:
            raise ValueError(f"Review {report}")
    invoke(
        sys.executable,
        "tools/pack_textures.py",
        work / "source",
        work / "packed",
        config["prefix"],
        "--flip-normal-y",
    )
    for target in ("msfs2024", "xplane12"):
        invoke(sys.executable, f"targets/{target}/scaffold.py", work, MANIFEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blender", default="blender")
    parser.add_argument("--run", default="smoke_test")
    prepare(**vars(parser.parse_args()))
