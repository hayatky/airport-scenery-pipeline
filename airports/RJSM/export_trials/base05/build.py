# SPDX-License-Identifier: GPL-3.0-or-later
"""Explicit opt-in airport scenery trials. No default airport definitions."""

import argparse
import json
import math
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import UUID

from airports.RJSM.export_terminal import archive
from airports.RJSM.export_trials.base05.stage import inspect, read, validate
from airports.RJSM.export_trials.base05.survey import enu, outline, touches
from airports.RJSM.export_trials.shared import digest, require_hash, sums
from targets.xplane12.bundle import bundle
from targets.xplane12.scaffold import scaffold
from tools.bundle_inputs import placements, texture_sets
from tools.pack_textures import pack

HERE = Path(__file__).resolve().parent
RJSM = HERE.parents[1]
ROOT = RJSM.parents[1]


def copy(p, q):
    q.parent.mkdir(exist_ok=True, parents=True)
    shutil.copyfile(p, q)
    require_hash(q, digest(p))


def tools(dest):
    for k in [
        "tools/bundle_inputs.py",
        "targets/msfs2024/target.json",
        "airports/RJSM/export_lod_counts.py",
        "airports/RJSM/export_trials/msfs/native08.py",
        *[
            "targets/msfs2024/" + m + ".py"
            for m in ("bundle", "scaffold", "asobo", "export_gltf")
        ],
        *[
            "tools/sim_capture/" + m + ".py"
            for m in ("__init__", "environment", "msfs2024", "summarize")
        ],
    ]:
        copy(ROOT / k, dest / k)


def civil(folder):
    docs = [
        ET.parse(p).getroot()
        for p in folder.glob("*/*.xml")
        if p.parent.name != "texture"
    ]
    ids = {UUID(p.get("guid")) for p in docs}
    if len(ids) != 45:
        raise ValueError("Expected 45 civil models")
    return ids


def select(cfg, rows, ids, origin):
    name = cfg["asset"]
    if not re.fullmatch(r"RJSM_B05(Main|Context)[A-Za-z0-9_]+|RJSM_Roofline", name):
        raise ValueError(name)
    keys = {row["id"]: row for row in rows}
    if not ids or len(set(ids)) != len(ids) or len(keys) != len(rows):
        raise ValueError("IDs")
    locations = list(placements(cfg, "msfs2024"))
    if list(placements(cfg, "xplane12")) != locations:
        raise ValueError("Separate placement review required")
    result = []
    for id_ in ids:
        row = keys[id_]
        outline(row)
        if row.get("asset", name) != name:
            raise ValueError(id_)
        matches = [
            p
            for p in locations
            if math.dist(enu(origin, p["lon"], p["lat"]), row["origin_enu_m"][:2]) <= 1
            and abs(row["heading_deg"] - p["heading"]) <= 1e-5
        ]
        if len(matches) != 1:
            raise ValueError(("placement mismatch", id_))
        result.append({k: matches[0][k] for k in ("lat", "lon", "heading")})
    safe = {
        k: cfg[k]
        for k in (
            "asset",
            "guid",
            "profile",
            "materials",
            "min_size",
            "lod_materials",
            "msfs_night_emissive_scale",
            "has_glass",
        )
        if k in cfg
    }
    return dict(safe, placement=result[0], instances=result, verified_in_sim=False)


def run(a):
    if not __debug__:
        raise RuntimeError
    out = a.out.resolve()
    out.mkdir()
    spec = read(a.trial)
    package = spec["package"]
    if not re.fullmatch(r"rjsm-b05-[a-z0-9-]+", package):
        raise ValueError(package)
    tower = package == "rjsm-b05-tower01"
    ms_only = tower or package == "rjsm-b05-light01"
    if not ms_only and a.dsftool is None:
        raise ValueError("DSFTool required")
    origin = read(RJSM / "layout.json")["origin"]
    reserved = civil(a.civil)
    pairs = []
    boxes = []
    holders = []
    for item in spec["models"]:

        def path(k, item=item):
            return (a.trial.parent / item[k]).resolve()

        src = path("source")
        rows = read(path("placements"))
        raw = read(path("manifest"))
        if tower:
            require_hash(
                path("placements"),
                "89fbe9c253ad9e3a364ac0a49ae14a30f0666f3d5d3f79cd5198e24fdb6d0735",
            )
            require_hash(
                src / "RJSM_B05MainTower.blend",
                "6e4a46b3a2b96b84e0a40e072c7379d97a629926b1b52c909e5d5fabffbfddcd",
            )
            if not raw.get("study_only"):
                raise ValueError("tower diagnostic only")
        if raw.get("study_only"):
            (row,) = rows
            if (
                (not tower and (package != "rjsm-b05-east01" or not a.smoke))
                or row["enabled"]
                or row["id"] != ("RJSM_B05MainTower" if tower else "RJSM_B05MainEast")
                or raw["asset"] != row["id"]
                or len(spec["models"]) != 1
                or "placement" in raw
            ):
                raise ValueError("Unexpected study input")
            e, n, _ = row["origin_enu_m"]
            dx, dy = enu(origin, origin["lon"] + 1, origin["lat"] + 1)
            raw["placement"] = dict(
                lat=round(origin["lat"] + n / dy, 9),
                lon=round(origin["lon"] + e / dx, 9),
                heading=row["heading_deg"],
            )
        cfg = select(raw, rows, item["ids"], origin)
        name = cfg["asset"]
        if name == "RJSM_Roofline" and not a.smoke:
            raise ValueError("SR01 is offline only")
        if UUID(cfg["guid"]) in reserved:
            raise ValueError("civil GUID collision")
        for row in rows:
            if row["id"] in item["ids"]:
                box = outline(row)
                if any(touches(box, b) for b in boxes):
                    raise ValueError("Review overlapping footprints separately")
                boxes.append(box)
        work = out / "models" / name
        work.mkdir(parents=True)
        manifest = work / "manifest.json"
        manifest.write_text(json.dumps(cfg, indent=2))
        pairs.append((work, manifest))
        checks = {
            k: h
            for h, k in (
                line.split(maxsplit=1)
                for line in (src / "SHA256SUMS").read_text().splitlines()
            )
        }
        if not a.smoke or raw.get("study_only"):
            require_hash(path("manifest"), checks["manifest.json"])
        keys = [name + ".blend"]
        for _, prefix, _ in texture_sets(cfg):
            keys.extend(
                f"textures/{prefix}_{suffix}.png"
                for suffix in (
                    "BaseColor",
                    "Normal",
                    "Metallic",
                    "Roughness",
                    "Emissive",
                )
            )
        for k in keys:
            require_hash(src / k, checks[k])
            copy(src / k, work / k)
        holders.append((work, cfg))
    scene = validate(pairs)
    ET.ElementTree(scene).write(out / "preview.xml")
    totals = {}
    for work, cfg in holders:
        name = cfg["asset"]

        def blender(script, *args, work=work, name=name):
            with (work / "log.txt").open("a") as stream:
                subprocess.run(
                    [
                        a.blender,
                        "-b",
                        "--factory-startup",
                        "--python-exit-code",
                        "1",
                        work / (name + ".blend"),
                        "-P",
                        script,
                        "--",
                        *args,
                    ],
                    cwd=ROOT,
                    stdout=stream,
                    stderr=subprocess.STDOUT,
                    check=True,
                )

        blender(
            ROOT / "tools/inspect_asset.py",
            "--all-lods",
            "--profile-family",
            cfg["profile"],
            "--strict-warnings",
            "--output",
            work / "qa.json",
        )
        for role, prefix in cfg["materials"].items():
            pack(
                work / "textures",
                work / "packed",
                prefix,
                f0=0.06 if role == "Glass" else 0.04,
                fill_missing=True,
            )
        blender(RJSM / "export_probe.py")
        totals[name] = [
            inspect(work / "probe" / f"{name}_LOD{i}.gltf")["triangles"]
            for i in range(4)
        ]
        if ms_only:
            if (
                totals
                != (
                    {"RJSM_B05MainTower": [652, 336, 192, 124]}
                    if tower
                    else {"RJSM_B05ContextLight": [1272, 664, 312, 116]}
                )
                or len(scene) != 1
                or scene[0].tag != "SceneryObject"
            ):
                raise ValueError("Single model only, no exclusions")
            continue
        scaffold(work, cfg)
        blender(ROOT / "targets/xplane12/export_obj.py")
        xp = work / "xplane12/Custom Scenery" / name / "objects"
        tris = [0] * 4
        for p in xp.glob("*.obj"):
            for line in p.read_text().splitlines():
                if line.startswith("ATTR_LOD "):
                    idx = [0, 500, 2000, 8000].index(int(line.split()[1]))
                elif line.startswith("TRIS "):
                    tris[idx] += int(line.split()[2]) // 3
        if tris != totals[name]:
            raise ValueError((tris, totals[name]))
    dest = out / "offline" if a.smoke else out / "handoff"
    dest.mkdir()
    if not ms_only:
        bundle(
            out / "xp",
            pairs,
            a.dsftool.resolve(),
            icao="RJSM",
            package_name="RJSM_B05_" + package[9:],
        )
        if "exclude_" in (out / "xp/overlay.txt").read_text():
            raise ValueError("Exclusion")
        archive(
            dest,
            "xp",
            {
                p.relative_to(out / "xp").as_posix(): p
                for p in (out / "xp/Custom Scenery").rglob("*")
                if p.is_file()
            },
        )
    if a.smoke and package == "rjsm-b05-east01":
        print("XP study only", totals)
        return
    ms = dest / "ms"
    tools(ms)
    copy(HERE / "stage.py", ms / "stage.py")
    for work, cfg in holders:
        for p in [
            work / "manifest.json",
            work / (cfg["asset"] + ".blend"),
            *(work / "packed").glob("*.json"),
            *(work / "packed/msfs2024").glob("*.png"),
            *(work / "textures").glob("*.png"),
        ]:
            copy(p, ms / cfg["asset"] / p.relative_to(work))
    (ms / "plan.json").write_text(
        json.dumps(dict(models=totals, package=package), indent=2)
    )
    if tower:
        copy(HERE / "tower.md", dest / "windows.md")
    elif ms_only:
        copy(HERE / "light.md", dest / "windows.md")
        copy(HERE / "light_views.json", dest / "views.json")
    else:
        copy(HERE / "windows.md", dest / "windows.md")
    h = sums(dest)
    if not a.smoke:
        (dest / "READY").write_text(h + "\n")
    print(package, totals, h)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    for key in ("trial", "out", "civil", "blender"):
        cli.add_argument(key, type=Path)
    cli.add_argument("dsftool", type=Path, nargs="?")
    cli.add_argument("--smoke", action="store_true")
    run(cli.parse_args())
