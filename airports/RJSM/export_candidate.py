# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a local static building overlay and Windows exporter inputs."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from targets.msfs2024.scaffold import project_xml, stage_model
from targets.xplane12.bundle import bundle
from targets.xplane12.scaffold import scaffold
from tools.bundle_inputs import inputs
from tools.pack_textures import pack

HOME = Path(__file__).resolve().parent
ROOT = HOME.parents[1]


def save(path, data):
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )


def smoke(work):
    from airports.ROMY.scenery.smoke_test.maps import generate

    airport = json.loads((HOME / "airport.json").read_text())
    cfg = dict(
        asset="RJSM_Probe",
        guid="2efae8a9-eeb2-4327-9040-c5938e766ac5",
        profile="building",
        package="rjsm-probe",
        min_size=[30, 15, 5, 0],
        materials={"Opaque": "T_RJSM_Probe_Opaque", "Glass": "T_RJSM_Probe_Glass"},
        lod_materials=[["Opaque", "Glass"]] * 3 + [["Opaque"]],
        placement=dict(
            lat=airport["lat"], lon=airport["lon"], heading=237.5, approximate=True
        ),
        verified_in_sim=False,
    )
    for prefix in cfg["materials"].values():
        generate(work / "source", prefix)
    save(work / "manifest.json", cfg)
    return cfg


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def handoff(work, files, notes, dest):
    dest.mkdir()
    archive = dest / "candidate.zip"
    hashes = {}
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(files):
            name = path.relative_to(work).as_posix()
            hashes[name] = digest(path)
            z.write(path, name)
    save(dest / "files.json", hashes)
    (dest / "conditions.txt").write_text(notes, encoding="utf8")
    checksum = digest(archive)
    (dest / "SHA256SUMS").write_text(f"{checksum}  candidate.zip\n", encoding="ascii")
    with zipfile.ZipFile(archive) as z:
        if {n: hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()} != hashes:
            raise ValueError("ZIP contents differ")
    if (
        digest(archive) != checksum
        or json.loads((dest / "files.json").read_text()) != hashes
        or (dest / "conditions.txt").read_text(encoding="utf8") != notes
    ):
        raise ValueError("Readback failed")
    (dest / "READY").write_text(checksum + "\n", encoding="ascii")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("run")
    cli.add_argument("--dsftool", type=Path, required=True)
    cli.add_argument(
        "--blender", default="/Applications/Blender.app/Contents/MacOS/Blender"
    )
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument("--smoke", action="store_true")
    mode.add_argument(
        "--input", type=Path, help="Folder containing blend and textures/ or source/"
    )
    cli.add_argument("--manifest", type=Path)
    cli.add_argument("--notes")
    cli.add_argument("--share", type=Path)
    args = cli.parse_args()
    if not re.fullmatch("[A-Za-z0-9_-]+", args.run):
        cli.error("Use a new simple run name")
    if args.smoke and args.share:
        cli.error("The test fixture is local only")
    if args.input and not (args.manifest and args.notes):
        cli.error("Supply --manifest and --notes")
    work = HOME / "work/export" / args.run
    work.mkdir(parents=True)
    manifest = work / "manifest.json"

    def blender(script, *params, model=None):
        cmd = [args.blender, "-b", "--factory-startup"]
        if model:
            cmd.append(model)
        cmd.extend(
            ["--python-exit-code", "1", "--python", ROOT / script, "--", *params]
        )
        with (work / "commands.log").open("a") as log:
            print(list(map(str, cmd)), file=log, flush=True)
            subprocess.run(
                cmd, check=True, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT
            )

    if args.smoke:
        test = smoke(work)
        blender(
            "tools/build_smoke_asset.py",
            work,
            "--asset",
            test["asset"],
            "--prefix",
            test["materials"]["Opaque"],
        )
    else:
        shutil.copyfile(args.manifest, manifest)
    ((_, cfg),) = inputs([(work, manifest)], icao="RJSM")
    if (
        not cfg.get("materials")
        or cfg.get("replace_airport_jetways")
        or cfg.get("taxiway_network")
        or cfg["placement"].get("msfs_control_tower_airport")
    ):
        raise ValueError("Expected a static multi-material building")
    asset = cfg["asset"]
    model = work / f"{asset}.blend"
    maps = "source"
    if args.input:
        if (args.input / "textures").is_dir():
            maps = "textures"
        if asset == "RJSM_Terminal":
            blender(
                "airports/RJSM/export_guard.py",
                model=(args.input / model.name).resolve(),
            )
        shutil.copyfile(args.input / model.name, model)
        (work / maps).mkdir()
        for prefix in cfg["materials"].values():
            for suffix in (
                "BaseColor",
                "Normal",
                "Roughness",
                "Metallic",
                "Emissive",
                "AO",
            ):
                path = args.input / maps / f"{prefix}_{suffix}.png"
                if path.is_file():
                    shutil.copyfile(path, work / maps / path.name)
    blender(
        "tools/inspect_asset.py",
        "--all-lods",
        "--profile-family",
        cfg["profile"],
        "--strict-warnings",
        "--output",
        work / "qa.json",
        model=model,
    )
    qa = json.loads((work / "qa.json").read_text())
    for lod in qa["lods"].values():
        for key in (
            "nested_collection_objects",
            "unapplied_modifier_objects",
            "absolute_image_paths",
            "unused_font_count",
        ):
            if lod["metrics"][key]:
                raise ValueError(f"Cannot transfer: {key}")
    for role, prefix in cfg["materials"].items():
        pack(
            work / maps,
            work / "packed",
            prefix,
            f0=0.06 if role == "Glass" else 0.04,
            fill_missing=True,
        )
    scaffold(work, cfg)
    blender("targets/xplane12/export_obj.py", model=model)
    bundle(
        work / "xp",
        [(work, manifest)],
        args.dsftool.resolve(),
        icao="RJSM",
        package_name="RJSM_Misawa",
    )
    blender("airports/RJSM/export_probe.py", model=model)
    stats = []
    for lod in range(4):
        doc = json.loads((work / f"probe/{asset}_LOD{lod}.gltf").read_text())
        parts = [p for m in doc["meshes"] for p in m["primitives"]]
        if not parts or any(
            not {"TANGENT", "TEXCOORD_0", "NORMAL"} <= p["attributes"].keys()
            for p in parts
        ):
            raise ValueError(f"Invalid attributes LOD{lod}")
        stats.append(
            dict(
                vertices=sum(
                    doc["accessors"][p["attributes"]["POSITION"]]["count"]
                    for p in parts
                ),
                primitives=len(parts),
            )
        )
    project_xml(work / "xml-preview", cfg)
    if args.smoke:
        # The shared fixture uses a single atlas in the Blender file.
        atlas = dict(cfg, prefix=cfg["materials"]["Opaque"])
        del atlas["materials"]
        save(
            work / "staging.json",
            stage_model(work, atlas, work / "xml-preview/PackageSources/modelLib"),
        )
    scene = ET.parse(work / "xml-preview/PackageSources/scene/placement.xml")
    obj = scene.find("SceneryObject")
    p = cfg["placement"]
    if (
        scene.find(".//DeleteAirport") is not None
        or obj is None
        or any(
            abs(float(obj.get(k)) - v) > 1e-7
            for k, v in dict(
                lat=p["lat"], lon=p["lon"], heading=(p["heading"] + 180) % 360
            ).items()
        )
    ):
        raise ValueError("Unexpected MSFS placement")
    save(
        work / "report.json",
        dict(
            lods=stats,
            placement=obj.attrib,
            official=False,
            sdk_built=False,
            verified_in_sim=False,
        ),
    )
    files = [manifest, model, work / "report.json"]
    for directory in (maps, "packed", "xp/Custom Scenery"):
        files.extend(
            f
            for f in (work / directory).rglob("*")
            if f.is_file() and not f.name.startswith(".")
        )
    dest = work / "transfer"
    handoff(work, files, args.notes or "LOCAL ONLY. Synthetic placement.", dest)
    if args.share:
        if asset == "RJSM_Probe":
            raise ValueError("Synthetic input is local only")
        share = args.share.resolve()
        if (
            not (share / "mac-marker.txt").is_file()
            or not (share / "windows-marker.txt").is_file()
        ):
            raise ValueError("Missing share markers")
        target = share / args.run
        target.mkdir()
        for path in sorted(dest.iterdir()):
            if path.name == "READY":
                continue
            shutil.copyfile(path, target / path.name)
            if digest(path) != digest(target / path.name):
                raise ValueError("Transfer mismatch")
        shutil.copyfile(dest / "READY", target / "READY")


if __name__ == "__main__":
    main()
