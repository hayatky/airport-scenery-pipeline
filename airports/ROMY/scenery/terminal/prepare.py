# SPDX-License-Identifier: GPL-3.0-or-later
"""Build and inspect a fresh terminal package from the repository root."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from maps import CELLS, generate
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
MANIFEST = HERE / "manifest.json"


def invoke(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def inspect(base, work, config):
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
            "showcase_terminal" if not i else f"showcase_terminal_lod{i}",
            "--output",
            report,
        )
        result = json.loads(report.read_text(encoding="utf-8"))
        if (
            not result["passed"]
            or result["warnings"]
            or abs(result["metrics"]["world_bounds"]["min"][2] + 0.8) > 1e-5
        ):
            raise ValueError(f"Review {report}")


def comparison(work):
    names = ["01_Terminal", "02_Airside", "03_PorteCochere", "10_Entrance"]

    def mount(paths, labels, output):
        with Image.open(paths[-1]) as image:
            w, h = image.size
        sheet = Image.new("RGB", (2 * w, (h + 48) * (len(paths) // 2)), "#16242d")
        draw = ImageDraw.Draw(sheet)
        for i, (path, label) in enumerate(zip(paths, labels, strict=True)):
            x, y = (i % 2) * w, (i // 2) * (h + 48)
            draw.text(
                (x + 20, y + 9),
                label,
                font=ImageFont.load_default(size=24),
                fill="#f3f5ef",
            )
            with Image.open(path) as im:
                sheet.paste(im.resize((w, h), Image.Resampling.LANCZOS), (x, y + 48))
        sheet.save(work / f"compare_{output}.png")

    for name in names:
        mount(
            [HERE.parents[1] / "images" / f"{name}.jpg", work / f"{name}.png"],
            [
                f"{name}   /   ROMY v0.1.0",
                "Terminal v3   /   LOD0    +    neutral ground",
            ],
            name.lower(),
        )
    parts = [
        "night",
        "apron_night",
        "lod0",
        "lod1",
        "lod2",
        "lod3",
        "checker",
        "orientation",
    ]
    mount(
        [work / f"{n}.png" for n in parts],
        [
            "Night   /   Porte cochere",
            "Night   /   Apron",
            "LOD0",
            "LOD1",
            "LOD2",
            "LOD3",
            "UV checker",
            "Orientation   /   Wireframe",
        ],
        "night_and_lods",
    )


def edit_test(base, work, config):
    copy = work.with_name(work.name + "_edit_test")
    copy.mkdir()
    path = copy / f"{config['asset']}.blend"
    shutil.copy(work / path.name, path)
    shutil.copytree(work / "source", copy / "source")
    color = copy / "source" / f"{config['materials']['Trim']}_BaseColor.png"
    with Image.open(color) as im:
        x, y, r, b = CELLS["band"]
        ImageDraw.Draw(im).rectangle((x, y, r - 1, b - 1), (87, 115, 139, 255))
        im.save(color)
    invoke(*base, path, "-P", HERE / "edit.py")
    inspect(base, copy, config)
    with Image.open(copy / "gltf" / color.name) as im:
        if im.getpixel((x + 10, y + 10))[:3] != (87, 115, 139):
            raise ValueError("Edited band missing from exported texture")


def prepare(blender, run, review=False):
    if not run or Path(run).name != run or run in {".", ".."}:
        raise ValueError("Use a new directory name under work/")
    work = HERE.parents[1] / "work" / run
    work.mkdir(parents=True, exist_ok=False)
    config = json.loads(MANIFEST.read_text(encoding="utf-8"))

    base = [blender, "-b", "--factory-startup", "--python-exit-code", "1"]
    invoke(*base, "-P", HERE / "bake.py", "--", work / "source")
    generate(work / "source")
    invoke(*base, "-P", HERE / "build.py", "--", work, MANIFEST)
    inspect(base, work, config)
    stage(base, work, config)
    if review:
        edit_test(base, work, config)
        invoke(*base, work / f"{config['asset']}.blend", "-P", HERE / "review.py")
        comparison(work)


def stage(base, work, config):
    for role, prefix in config["materials"].items():
        invoke(
            sys.executable,
            "tools/pack_textures.py",
            work / "source",
            work / "packed",
            prefix,
            "--flip-normal-y",
            "--f0",
            "0.06" if role == "Glass" else "0.04",
            "--ao-strength",
            "0.42" if role in ("Roof", "Wall") else "0.22",
        )
    for target in ("msfs2024", "xplane12"):
        invoke(sys.executable, f"targets/{target}/scaffold.py", work, MANIFEST)
    invoke(
        *base, work / f"{config['asset']}.blend", "-P", "targets/xplane12/export_obj.py"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--blender", default="/Applications/Blender.app/Contents/MacOS/Blender"
    )
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--run", default="terminal_v3")
    prepare(**vars(parser.parse_args()))
