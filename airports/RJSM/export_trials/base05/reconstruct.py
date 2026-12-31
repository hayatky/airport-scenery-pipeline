# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the two selected overlays without trial folders, local surveys or simulator data."""

import argparse
import hashlib
import json
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from airports.RJSM.export_terminal import archive
from targets.xplane12.bundle import compile_overlay
from targets.xplane12.scaffold import scaffold
from tools.pack_textures import pack

from ..shared import require_hash
from .build import HERE, RJSM, ROOT, copy
from .check_base import PACK
from .stage import read, stage

SOURCE = HERE / "rebuild"
MODELS = read(SOURCE / "models.json")
XP = ("arc-d", "gable-d", "east-c")
MS = ("arc-b", "west-b")


def prepare(key, src, out, blender):
    lock = MODELS[key]
    cfg = lock["manifest"]
    name = cfg["asset"]
    work = out / name
    work.mkdir()
    blend = work / (name + ".blend")
    copy(src / blend.name, blend)
    for file, h in lock["textures"].items():
        p = src / "textures" / file
        require_hash(p, h)
        copy(p, work / "textures" / file)
    (work / "manifest.json").write_text(json.dumps(cfg, indent=2))

    def run(script, *args):
        subprocess.run(
            [
                blender,
                "-b",
                "--factory-startup",
                "--python-exit-code",
                "1",
                blend,
                "-P",
                script,
                "--",
                *args,
            ],
            cwd=ROOT,
            check=True,
        )

    run(
        ROOT / "tools/inspect_asset.py",
        "--all-lods",
        "--profile-family",
        "building",
        "--strict-warnings",
        "--output",
        work / "qa.json",
    )
    run(RJSM / "export_probe.py")
    for file, h in lock["probe"].items():
        require_hash(work / "probe" / file, h)
    if len(lock["probe"]) != 4:
        raise ValueError("four LODs required")
    pack(
        work / "textures",
        work / "packed",
        cfg["materials"]["Opaque"],
        f0=0.04,
        fill_missing=True,
    )
    if key in MS:
        for file, h in lock["packed"].items():
            require_hash(work / "packed/msfs2024" / file, h)
    else:
        scaffold(work, cfg)
        run(ROOT / "targets/xplane12/export_obj.py")
    return work


def xp(out, tool):
    expected = read(SOURCE / "base-files.json")
    target = out / "runtime"
    for key in XP:
        name = MODELS[key]["manifest"]["asset"]
        objects = out / name / "xplane12/Custom Scenery" / name / "objects"
        for p in objects.iterdir():
            rel = PACK + "/objects/" + p.name
            require_hash(p, expected[rel])
            copy(p, target / rel)
    lines = (SOURCE / "overlay.txt").read_text().splitlines()
    compile_overlay(target, target / PACK, tool, 40, 141, lines)
    files = {
        p.relative_to(target).as_posix(): p
        for p in (target / PACK).rglob("*")
        if p.is_file()
    }
    if set(expected) != set(files) or len(files) != 13:
        raise ValueError("runtime inventory")
    for rel, p in files.items():
        require_hash(p, expected[rel])
    archive(out, "base", files)
    require_hash(
        out / "base.zip",
        "e8eccfd449e89be25402ed80c68db08b82ff412134092de143a1e41d5baa82bb",
    )


def ms_scene(out):
    model_names = [MODELS[key]["manifest"]["asset"] for key in MS]
    for name, key in zip(model_names, MS, strict=True):
        if read(out / name / "manifest.json") != MODELS[key]["manifest"]:
            raise ValueError("manifest")
    plan = dict(
        package="rjsm-b05-pair",
        models=dict(
            zip(
                model_names,
                [[6096, 3048, 1188, 228], [1008, 624, 324, 252]],
                strict=True,
            )
        ),
    )
    (out / "plan.json").write_text(json.dumps(plan, indent=2))
    stage(out)
    placement = out / "project/PackageSources/scene/placement.xml"
    source = SOURCE / "placement.xml"
    # The tested SDK input ends at </FSData>, while repository text ends in LF.
    payload = source.read_bytes().removesuffix(b"\n")
    expected = "dcbc29bc8374a319dcb833cd50990221140da72d38abe7bac0ce963674a62b83"
    if hashlib.sha256(payload).hexdigest() != expected:
        raise ValueError("placement hash mismatch")

    def objects(p):
        return sorted(
            ET.canonicalize(ET.tostring(node), strip_text=True)
            for node in ET.parse(p).findall("SceneryObject")
        )

    if objects(source) != objects(placement):
        raise ValueError("placement mismatch")
    placement.write_bytes(payload)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="sim", required=True)
    for sim, keys in [("xp", XP), ("ms", MS), ("ms-stage", ())]:
        sub = commands.add_parser(sim)
        sub.add_argument("out", type=Path)
        if keys:
            sub.add_argument("--blender", type=Path, required=True)
        if sim == "xp":
            sub.add_argument("--dsftool", type=Path, required=True)
        for key in keys:
            sub.add_argument("--" + key, required=True, type=Path)
    a = cli.parse_args()
    out = a.out.resolve()
    if a.sim == "ms-stage":
        ms_scene(out)
        return
    out.mkdir()
    for key in XP if a.sim == "xp" else MS:
        prepare(key, getattr(a, key.replace("-", "_")), out, a.blender.resolve())
    if a.sim == "xp":
        xp(out, a.dsftool.resolve())


if __name__ == "__main__":
    main()
