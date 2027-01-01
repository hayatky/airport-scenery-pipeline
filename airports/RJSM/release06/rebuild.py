# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a fresh RJSM facility from its extracted Blender directory."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AIRPORT = HERE.parent
ROOT = AIRPORT.parents[1]
sys.path.insert(0, str(ROOT))

from targets.xplane12.scaffold import scaffold  # noqa: E402
from tools.pack_textures import pack  # noqa: E402


def rebuild(source, output, blender, fixed_link=False):
    if output.exists() or output.is_relative_to(source):
        raise ValueError("Choose a new output outside the source directory")
    asset = {"Terminal": "terminal", "RJSM_B05MainArc": "base05_main/MainArc"}[
        source.name
    ]
    cfg = json.loads(
        (AIRPORT / "scenery" / asset / "manifest.json").read_text(encoding="utf-8")
    )
    model = output / (cfg["asset"] + ".blend")
    xp = source.parent.name == "XPlane"
    native = [str(blender), "-b", "--factory-startup", "--python-exit-code", "1"]
    legacy = [
        "uv",
        "run",
        "--isolated",
        "--no-project",
        "--python",
        "3.11",
        "--with",
        "bpy==4.5.17",
        "--with",
        "numpy<2",
        "python",
    ]

    def run(script, *args, version45=False, load=False):
        if version45:
            command = [*legacy, script, *args]
        else:
            command = [*native, *([model] if load else []), "-P", script, "--", *args]
        subprocess.run(command, cwd=ROOT, check=True)

    options = ["--fixed-link"] if fixed_link else []
    run(
        HERE / "model.py",
        *options,
        source,
        output,
        version45=not xp or asset != "terminal",
    )
    if not xp and asset == "terminal":
        run(AIRPORT / "scenery/terminal/lounge_reload.py", output, version45=True)
    else:
        run(
            ROOT / "tools/inspect_asset.py",
            "--all-lods",
            "--strict-warnings",
            "--profile-family",
            cfg["profile"],
            "--output",
            output / "inspect.json",
            load=True,
        )
        run(AIRPORT / "export_probe.py", load=True)
    for role, prefix in cfg["materials"].items():
        pack(
            output / "textures",
            output / "packed",
            prefix,
            f0=0.06 if role == "Glass" else 0.04,
            fill_missing=True,
        )
    if xp:
        scaffold(output, cfg)
        run(ROOT / "targets/xplane12/export_obj.py", load=True)
    else:
        (output / "manifest.json").write_text(
            json.dumps(cfg, indent=2) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--blender",
        default="blender",
        help="Blender 5.3.1 executable on PATH or absolute path",
    )
    parser.add_argument(
        "--fixed-link",
        action="store_true",
        help="Add the v0.6.1 exterior to a v0.6.0 MSFS/Terminal model",
    )
    args = parser.parse_args()
    rebuild(args.source.resolve(), args.output.resolve(), args.blender, args.fixed_link)
