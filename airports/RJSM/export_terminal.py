# SPDX-License-Identifier: GPL-3.0-or-later
"""Build independent terminal variants. Never install or transfer an archive."""

import argparse
import csv
import hashlib
import json
import math
import shutil
import subprocess
import zipfile
from pathlib import Path

from airports.RJSM.export_annexes import padded, single
from airports.RJSM.export_candidate import HOME, ROOT, digest, save
from airports.RJSM.export_exclusions import xp_boxes
from targets.msfs2024.scaffold import project_xml, stage_model
from targets.xplane12.bundle import bundle
from targets.xplane12.scaffold import scaffold
from tools.pack_textures import pack


def exclusions(path, audit):
    boxes = xp_boxes(path)
    with path.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    keys = [
        "longitudeMinimum",
        "latitudeMinimum",
        "longitudeMaximum",
        "latitudeMaximum",
    ]
    selected = []
    for box in boxes:
        w, s, e, n = [box[k] for k in keys]
        (target,) = [
            r
            for r in rows
            if abs(float(r["start_lon"]) - (w + e) / 2) < 1e-8
            and abs(float(r["start_lat"]) - (s + n) / 2) < 1e-8
        ]
        selected.append(target)
        pt = float(target["start_lon"]), float(target["start_lat"])
        bounds = padded([pt], (w, s, e, n))
        box.update(zip(keys, bounds, strict=True))
    for box in boxes:
        bounds = [box[k] for k in keys]
        for cast in (float, single):
            left, bottom, right, top = map(cast, bounds)
            for row in rows:
                if row in selected:
                    continue
                if not (
                    cast(float(row["east"])) < left
                    or cast(float(row["west"])) > right
                    or cast(float(row["north"])) < bottom
                    or cast(float(row["south"])) > top
                ):
                    raise ValueError("Exclusion touches another facade")
    save(
        audit,
        dict(
            boxes=[[b[k] for k in keys] for b in boxes],
            targets=[
                dict(fac=r["fac"], start=[float(r["start_lon"]), float(r["start_lat"])])
                for r in selected
            ],
        ),
    )
    return boxes


def building(p):
    angle = math.radians(p["heading"])
    c, s = math.cos(angle), math.sin(angle)
    return [
        [
            round(p["lat"] + (y * c - x * s) / 111048, 9),
            round(p["lon"] + (x * c + y * s) / 84512, 9),
        ]
        for x, y in [(-20, -10), (20, -10), (20, 10), (-20, 10)]
    ]


def archive(out, mode, files):
    target = out / (mode + ".zip")
    hashes = {}
    with zipfile.ZipFile(target, "x") as z:
        for name, file in sorted(files.items()):
            z.writestr(
                zipfile.ZipInfo(name),
                file.read_bytes(),
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=1,
            )
            hashes[name] = digest(file)
    with zipfile.ZipFile(target) as z:
        if {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()} != hashes:
            raise ValueError("Archive readback failed")
    save(out / (mode + "-files.json"), hashes)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--sim", choices=["xp", "msfs"], required=True)
    cli.add_argument("--input", type=Path, required=True)
    cli.add_argument("--manifest", type=Path, required=True)
    cli.add_argument("--blender", required=True)
    cli.add_argument("--dsftool", type=Path)
    cli.add_argument("--facades", type=Path)
    cli.add_argument("--with-exclusions", action="store_true")
    cli.add_argument(
        "--closed-join", action="store_true", help="Check the closed XP bridge doorway"
    )
    a = cli.parse_args()
    if a.closed_join and a.sim != "xp":
        cli.error("--closed-join is XP only")
    xp = a.sim == "xp"
    if xp and (not a.dsftool or (a.with_exclusions and not a.facades)):
        cli.error("XP requires DSFTool and facade CSV for exclusions")
    w = a.out.resolve()
    cfg = json.loads(a.manifest.read_text())
    p = cfg["placement"]
    if cfg["asset"] != "RJSM_Terminal" or p != {
        "lat": 40.696502,
        "lon": 141.387777,
        "heading": 5,
        "approximate": True,
    }:
        cli.error("Expected unmodified RJSM terminal placement")
    w.mkdir(parents=True)
    model = w / "RJSM_Terminal.blend"

    def blender(script, *args, source=model):
        with (w / "build.log").open("a") as log:
            subprocess.run(
                [
                    a.blender,
                    "-b",
                    "--factory-startup",
                    source,
                    "--python-exit-code",
                    "1",
                    "-P",
                    ROOT / script,
                    "--",
                    *args,
                ],
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )

    blender(HOME / "export_guard.py", a.sim, source=(a.input / model.name).resolve())
    shutil.copyfile(a.input / model.name, model)
    checks = {
        n: h
        for h, n in (
            line.split(maxsplit=1)
            for line in (a.input / "SHA256SUMS").read_text().splitlines()
        )
    }
    (w / "textures").mkdir()
    for prefix in cfg["materials"].values():
        for suffix in ("BaseColor", "Metallic", "Roughness", "Normal", "Emissive"):
            name = f"textures/{prefix}_{suffix}.png"
            shutil.copyfile(a.input / name, w / name)
    for f in [model, *(w / "textures").glob("*.png")]:
        if digest(f) != checks[f.relative_to(w).as_posix()]:
            raise ValueError(f"Input checksum mismatch: {f}")
    blender(
        "tools/inspect_asset.py",
        "--all-lods",
        "--profile-family",
        cfg["profile"],
        "--strict-warnings",
        "--output",
        w / "qa.json",
    )
    for role, prefix in cfg["materials"].items():
        pack(
            w / "textures",
            w / "packed",
            prefix,
            f0=0.06 if role == "Glass" else 0.04,
            fill_missing=True,
        )
    if xp:
        scaffold(w, cfg)
        blender("targets/xplane12/export_obj.py")
    else:
        blender(HOME / "export_probe.py")
        (w / "gltf").symlink_to("probe", target_is_directory=True)
        project_xml(w / "xml-preview", cfg)
        save(
            w / "preview.json",
            stage_model(w, cfg, w / "xml-preview/PackageSources/modelLib"),
        )
    for mode in ["off", "on"] if a.with_exclusions else ["off"]:
        if mode == "on":
            if xp:
                p["xplane12_exclusions"] = exclusions(a.facades, w / "precision.json")
            else:
                p["msfs_building_exclusion"] = building(p)
        folder = w / mode
        if xp:
            manifest = w / (mode + ".json")
            save(manifest, cfg)
            bundle(
                folder,
                [(w, manifest)],
                a.dsftool.resolve(),
                icao="RJSM",
                package_name="RJSM_Misawa",
            )
            files = {
                f.relative_to(folder).as_posix(): f
                for f in (folder / "Custom Scenery").rglob("*")
                if f.is_file()
            }
        else:
            project_xml(folder, cfg)
            save(folder / "manifest.json", cfg)
            files = {
                f.relative_to(w).as_posix(): f
                for f in [
                    model,
                    *(w / "textures").glob("*.png"),
                    *(w / "packed").glob("*.json"),
                    *(w / "packed/msfs2024").glob("*.png"),
                ]
            }
            files["manifest.json"] = folder / "manifest.json"
        if xp and mode == "off":
            with (w / "portal.log").open("w") as log:
                subprocess.run(
                    [
                        a.blender,
                        "-b",
                        "--factory-startup",
                        "--python-exit-code",
                        "1",
                        "-P",
                        HOME / "export_portal.py",
                        "--",
                        *(["--closed-join"] if a.closed_join else []),
                        folder,
                    ],
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=True,
                )
        archive(w, mode, files)


if __name__ == "__main__":
    main()
