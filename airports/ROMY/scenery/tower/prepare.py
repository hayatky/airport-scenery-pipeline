# SPDX-License-Identifier: GPL-3.0-or-later
"""Build and inspect a fresh tower package from the repository root."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from maps import CELLS, clear_msfs_glass, generate, mask_msfs_emission
from PIL import Image, ImageDraw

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
            "tower" if not i else f"tower_lod{i}",
            "--output",
            report,
        )
        result = json.loads(report.read_text(encoding="utf-8"))
        if not result["passed"] or result["warnings"]:
            raise ValueError(f"Review {report}")


def montage(work, names, output):
    with Image.open(work / f"{names[0]}.png") as first:
        sheet = Image.new("RGB", (first.width * len(names), first.height))
    for i, name in enumerate(names):
        with Image.open(work / f"{name}.png") as image:
            sheet.paste(image, (i * image.width, 0))
    sheet.save(work / f"{output}.png")


def edit_test(base, work, config):
    copy = work.with_name(work.name + "_edit_test")
    copy.mkdir()
    path = copy / f"{config['asset']}.blend"
    shutil.copy(work / path.name, path)
    shutil.copytree(work / "source", copy / "source")
    color = copy / "source" / f"{config['prefix']}_BaseColor.png"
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
    generate(work / "source", config["prefix"])

    base = [blender, "-b", "--factory-startup", "--python-exit-code", "1"]
    invoke(*base, "-P", HERE / "build.py", "--", work, MANIFEST)
    inspect(base, work, config)
    invoke(
        sys.executable,
        "tools/pack_textures.py",
        work / "source",
        work / "packed",
        config["prefix"],
        "--flip-normal-y",
    )
    clear_msfs_glass(work / "packed/msfs2024", config["prefix"])
    mask_msfs_emission(work / "packed/msfs2024" / f"{config['prefix']}_EMIS.png")
    for target in ("msfs2024", "xplane12"):
        invoke(sys.executable, f"targets/{target}/scaffold.py", work, MANIFEST)

    if review:
        edit_test(base, work, config)
        invoke(*base, work / f"{config['asset']}.blend", "-P", HERE / "review.py")
        montage(work, ["reference", "day"], "ref_vs_clean")
        montage(work, ["day", "lod1", "lod2", "lod3"], "lod_comparison")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--blender", default="/Applications/Blender.app/Contents/MacOS/Blender"
    )
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--run", default="tower")
    prepare(**vars(parser.parse_args()))
