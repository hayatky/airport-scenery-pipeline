# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the optional base, preserving the v0.6.0 overlays and adding approved rows."""

import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
from zipfile import ZipFile

from airports.RJSM.export_terminal import archive
from targets.xplane12.bundle import compile_overlay
from targets.xplane12.scaffold import scaffold
from tools.bundle_inputs import inputs, texture_sets
from tools.pack_textures import pack

from ..base05.build import HERE, RJSM, ROOT, copy, tools
from ..base05.check_base import PACK, TILE
from ..base05.integrate import check_payload
from ..base05.stage import inspect, read, validate
from ..base05.survey import enu, outline
from ..shared import digest, require_hash, sums

SRC = HERE / "rebuild"
CODE = Path(__file__).resolve().parent
ORIGIN = read(RJSM / "layout.json")["origin"]
DX, DY = enu(ORIGIN, ORIGIN["lon"] + 1, ORIGIN["lat"] + 1)
KEYS = (
    "asset",
    "guid",
    "profile",
    "materials",
    "min_size",
    "lod_materials",
    "msfs_night_emissive_scale",
    "has_glass",
)


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def geo(x, y):
    return dict(
        lat=round(ORIGIN["lat"] + y / DY, 9), lon=round(ORIGIN["lon"] + x / DX, 9)
    )


def release(kind):
    name = f"scenery/RJSM_Misawa_Base_{kind}_v0.6.0.zip"
    require_hash(RJSM / name, read(RJSM / "airport.json")["assets"][name])
    return ZipFile(RJSM / name)


def export(work, cfg, blender, xp):
    name = cfg["asset"]
    save(work / "manifest.json", cfg)

    def run(script, *args):
        with (work / "export.log").open("a") as log:
            subprocess.run(
                [
                    blender,
                    "-b",
                    "--factory-startup",
                    "--disable-autoexec",
                    "-t",
                    "5",
                    "--python-exit-code",
                    "1",
                    work / (name + ".blend"),
                    "-P",
                    script,
                    "--",
                    *args,
                ],
                cwd=ROOT,
                check=True,
                stdout=log,
                stderr=subprocess.STDOUT,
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
    tris = [
        inspect(work / "probe" / f"{name}_LOD{i}.gltf")["triangles"] for i in range(4)
    ]
    if tris != [
        v["metrics"]["evaluated_triangles"]
        for v in read(work / "qa.json")["lods"].values()
    ]:
        raise ValueError(("probe", name, tris))
    for _, prefix, role in texture_sets(cfg):
        pack(
            work / "textures",
            work / "packed",
            prefix,
            f0=0.06 if role == "Glass" else 0.04,
            fill_missing=True,
        )
    if xp:
        scaffold(work, cfg)
        run(ROOT / "targets/xplane12/export_obj.py")
        found = [0] * 4
        for obj in (work / "xplane12/Custom Scenery" / name / "objects").glob("*.obj"):
            for ln in obj.read_text().splitlines():
                if ln.startswith("ATTR_LOD "):
                    idx = [0, 500, 2000, 8000].index(int(ln.split()[1]))
                if ln.startswith("TRIS "):
                    found[idx] += int(ln.split()[2]) // 3
        if found != tris:
            raise ValueError((name, found, tris))
    return tris


def original(out, blender):
    manifests = read(SRC / "models.json")
    with release("Blender") as z:
        for ref in manifests.values():
            sim = "MSFS" if "packed" in ref else "XPlane"
            cfg = ref["manifest"]
            name = cfg["asset"]
            work = out / sim / name
            print(sim, name, flush=True)
            for rel in [name + ".blend", *["textures/" + p for p in ref["textures"]]]:
                z.extract(f"{sim}/{name}/{rel}", out)
            for p, h in ref["textures"].items():
                require_hash(work / "textures" / p, h)
            tris = export(work, cfg, blender, sim == "XPlane")
            for p, h in ref.get("packed", {}).items():
                require_hash(work / "packed/msfs2024" / p, h)
            yield sim, work, cfg, tris


def xp_stage(out, models, lines, tool):
    tmp = out / "xp"
    dest = tmp / PACK
    base = (SRC / "overlay.txt").read_text().splitlines()
    objs = [s for s in base if s.startswith("OBJECT ")]
    defs = [s for s in base if s.startswith("OBJECT_DEF ")]
    for work, cfg in models:
        name = cfg["asset"]
        folder = work / "xplane12/Custom Scenery" / name / "objects"
        for p in folder.iterdir():
            if p.suffix not in (".png", ".obj"):
                raise ValueError(p)
            if p.suffix == ".obj":
                check_payload(p.read_bytes())
            else:
                from PIL import Image

                with Image.open(p) as im:
                    if im.info:
                        raise ValueError((p, im.info.keys()))
                    im.verify()
            copy(p, dest / "objects" / p.name)
        if name.startswith("RJSM_B07"):
            for stem, _, _ in texture_sets(cfg):
                i = len(defs)
                defs.append(f"OBJECT_DEF objects/{stem}.obj")
                for p in cfg["instances"]:
                    objs.append(
                        "OBJECT {} {} {} {}".format(i, p["lon"], p["lat"], p["heading"])
                    )
    old = base[: base.index("PROPERTY sim/require_object 1/0")]
    compile_overlay(
        tmp,
        dest,
        tool,
        40,
        141,
        old + lines + ["PROPERTY sim/require_object 1/0", *defs, *objs],
    )
    with release("XPlane12") as z:
        for n in z.namelist():
            if (
                n.startswith(PACK + "/")
                and not (n.endswith(TILE) and len(defs) > 3)
                and z.read(n) != (tmp / n).read_bytes()
            ):
                raise ValueError("legacy delta " + n)
    archive(
        out / "handoff",
        "xp",
        {p.relative_to(tmp).as_posix(): p for p in dest.rglob("*") if p.is_file()},
    )


def prepare_new(src, work, blender):
    raw = read(src / "manifest.json")
    name = raw["asset"]
    if (
        not re.fullmatch("RJSM_B07[NS][A-Za-z0-9_]+", name)
        or src.name != name
        or raw["profile"] != "building"
    ):
        raise ValueError(name)
    cfg = {k: raw[k] for k in KEYS if k in raw}
    cfg.update(
        placement={k: raw["placement"][k] for k in ("lat", "lon", "heading")},
        verified_in_sim=False,
    )
    work.mkdir(parents=True)
    copy(src / (name + ".blend"), work / (name + ".blend"))
    for _, prefix, _ in texture_sets(cfg):
        if not re.fullmatch("T_" + name + "_[A-Za-z0-9_]+", prefix):
            raise ValueError(prefix)
        for slot in ["BaseColor", "Normal", "Metallic", "Roughness", "Emissive"]:
            rel = f"textures/{prefix}_{slot}.png"
            copy(src / rel, work / rel)
    tris = export(work, cfg, blender, True)
    save(work / "counts.json", tris)
    print(name, tris, flush=True)
    return tris


def selection(rows, sim, cache, out):
    grouped = {}
    result = []
    for row in rows:
        if sim not in row["enabled"]:
            continue
        x, y, z = row["origin_enu_m"]
        outline(row)
        if (
            abs(x) > 2100
            or abs(y) > 1500
            or z
            or not re.fullmatch("RJSM_B07[NS][A-Za-z0-9_]+", row["id"])
        ):
            raise ValueError(row)
        grouped.setdefault(row["id"], []).append(
            dict(**geo(x, y), heading=row["heading_deg"])
        )
    for name, points in grouped.items():
        work = cache / name
        cfg = read(work / "manifest.json")
        cfg.update(placement=points[0], instances=points)
        manifest = out / (name + ".json")
        save(manifest, cfg)
        result.append((work, manifest))
    return result


def ms_stage(out, legacy, cache, rows, donor, extras):
    import math

    from targets.msfs2024.scaffold import add_exclusions

    ms = out / "handoff/ms"
    tools(ms)
    copy(CODE / "windows.py", ms / "windows.py")
    copy(CODE / "windows.md", ms / "windows.md")
    copy(donor, ms / "donor.json")
    stage = out / "ms-cfg"
    stage.mkdir()
    pairs = selection(rows, "MSFS", cache, stage)
    active = [w.name for w, _ in pairs]
    legacy_pairs = [(w.parent, w) for w in (legacy / "MSFS").glob("*/manifest.json")]
    assert len(legacy_pairs) == 2
    old = read(donor)
    data = (SRC / "placement.xml").read_bytes().rstrip()
    scene = ET.fromstring(data)
    assert hashlib.sha256(data).hexdigest() == old["sources"]["scene/placement.xml"]

    def canon(n):
        return ET.canonicalize(ET.tostring(n), strip_text=True)

    assert sorted(map(canon, scene.findall("SceneryObject"))) == sorted(
        map(canon, validate(legacy_pairs))
    )
    used = set()
    exclusion_ids = {
        a.get("value")
        for a in scene.findall("Polygon/Attribute")
        if a.get("name") == "UniqueGUID"
    }
    for r in rows:
        if "MSFS" not in r["enabled"]:
            continue
        key = r["key"]
        if not r.get("ms_box"):
            continue
        if key in used:
            raise ValueError(key)
        used.add(key)
        a, b = r["ms_box"]
        ox, oy, _ = r["origin_enu_m"]
        x, y = r.get("ms_center", (ox, oy))
        h = math.radians(r["heading_deg"])
        # The default building may be off-centre. Keep the mask over our building.
        dx = (x - ox) * math.cos(h) - (y - oy) * math.sin(h)
        dy = (x - ox) * math.sin(h) + (y - oy) * math.cos(h)
        vertices = []
        if (
            a <= 0
            or b <= 0
            or not all(
                abs(i) >= max(a / 2, abs(dx)) and abs(j) >= max(b / 2, abs(dy))
                for i, j in r["footprint_local_xy_m"]
            )
        ):
            raise ValueError(key)
        for i, j in [
            (-a / 2, -b / 2),
            (a / 2, -b / 2),
            (a / 2, b / 2),
            (-a / 2, b / 2),
        ]:
            p = geo(
                x + i * math.cos(h) + j * math.sin(h),
                y - i * math.sin(h) + j * math.cos(h),
            )
            vertices.append((p["lat"], p["lon"]))
        add_exclusions(
            scene,
            dict(
                guid=r.get(
                    "ms_exclusion_seed", str(uuid5(NAMESPACE_URL, "RJSM/base07/" + key))
                ),
                placement={"msfs_building_exclusion": vertices},
            ),
        )
        uid = scene[-1].find("Attribute[@name='UniqueGUID']").get("value")
        if uid in exclusion_ids:
            raise ValueError(f"duplicate exclusion GUID for {key}")
        exclusion_ids.add(uid)
    if pairs:
        scene.extend(validate(pairs))
    ET.indent(scene)
    (ms / "placement.xml").write_bytes(
        ET.tostring(scene, encoding="utf-8", xml_declaration=True)
    )
    totals = {}
    for name in extras:
        if name not in active:
            work = cache / name
            pairs.append((work, work / "manifest.json"))
    inputs(legacy_pairs + pairs, icao="RJSM")
    for work, path in pairs:
        name = work.name
        totals[name] = read(work / "counts.json")
        copy(path, ms / name / "manifest.json")
        for p in [
            work / (name + ".blend"),
            work / "qa.json",
            *(work / "packed").glob("*.json"),
            *(work / "packed/msfs2024").glob("*.png"),
            *(work / "textures").glob("*.png"),
        ]:
            copy(p, ms / name / p.relative_to(work))
    save(
        ms / "plan.json",
        dict(
            models=totals,
            active=active,
            legacy="rjsm-b05-pair",
            building_only=sorted(used),
        ),
    )
    (ms / "READY").write_text(sums(ms) + "\n")
    print(
        "MS",
        len(active),
        len(scene.findall("SceneryObject")),
        len(scene.findall("Polygon")),
        digest(ms / "SHA256SUMS"),
    )


def facade_lines(rows, ledger):
    """Only accept local facade rectangles associated with a selected building."""
    import math

    keys = [r["key"] for r in rows]
    if len(keys) != len(set(keys)) or set(keys) != set(ledger):
        raise ValueError("selection / ledger mismatch")
    lines = []
    for row in rows:
        x, y, _ = row["origin_enu_m"]
        radius = max(math.hypot(*p) for p in row["footprint_local_xy_m"]) + 15
        for rect in ledger[row["key"]]:
            if not re.fullmatch(r"\d+\.\d+(?:/\d+\.\d+){3}", rect):
                raise ValueError(rect)
            a, b, c, d = map(float, rect.split("/"))
            if not (
                141 < a < c < 142
                and 40 < b < d < 41
                and c - a < 0.0001
                and d - b < 0.0001
            ):
                raise ValueError(rect)
            u, v = enu(ORIGIN, (a + c) / 2, (b + d) / 2)
            if math.hypot(u - x, v - y) > radius:
                raise ValueError(row["key"])
            lines.append("PROPERTY sim/exclude_fac " + rect)
    if len(lines) != len(set(lines)):
        raise ValueError("duplicate exclusion")
    return lines


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--models", type=Path, nargs="+", required=True)
    parser.add_argument("--extra", action="append", default=[])
    for arg in ("blender", "dsftool", "xp-rows", "xp-exclusions", "ms-rows", "donor"):
        parser.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("enable assertions")
    xp, ms = read(args.xp_rows), read(args.ms_rows)
    for rows, sim in [(xp, "XPlane"), (ms, "MSFS")]:
        if len({r["key"] for r in rows if sim in r["enabled"]}) != len(rows):
            raise ValueError(sim)
    lines = facade_lines(xp, read(args.xp_exclusions))
    out = args.out.resolve()
    out.mkdir(parents=True)
    (out / "handoff").mkdir()
    cache = out / "converted"
    blender = args.blender.resolve()
    for name in sorted({r["id"] for r in xp + ms} | set(args.extra)):
        if not re.fullmatch("RJSM_B07[NS][A-Za-z0-9_]+", name):
            raise ValueError(name)
        (src,) = [
            root.resolve() / name for root in args.models if (root / name).is_dir()
        ]
        prepare_new(src, cache / name, blender)
    legacy = list(original(out, blender))
    stage = out / "xp-cfg"
    stage.mkdir()
    pairs = selection(xp, "XPlane", cache, stage)
    pairs.extend((p, p / "manifest.json") for sim, p, _, _ in legacy if sim == "XPlane")
    xp_stage(out, inputs(pairs, icao="RJSM"), lines, args.dsftool.resolve())
    ms_stage(out, out, cache, ms, args.donor, args.extra)


if __name__ == "__main__":
    main()
