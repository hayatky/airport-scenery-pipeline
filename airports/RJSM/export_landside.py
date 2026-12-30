# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the F03 integration experiment from F02 and native-road A01."""

import argparse
import json
import math
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from airports.RJSM.export_forecourt import points, polygons
from airports.RJSM.export_native_p1 import filter_overlay
from airports.RJSM.export_terminal import archive
from targets.msfs2024.scaffold import write_project, write_xml
from targets.xplane12.bundle import compile_overlay

HOME = Path(__file__).resolve().parent
C, S = math.cos(math.radians(5)), math.sin(math.radians(5))


def xy(lon, lat):
    e, n = (float(lon) - 141.387777) * 84512, (float(lat) - 40.696502) * 111048
    return e * C - n * S, e * S + n * C


def align(text, loop):
    from shapely import Point
    from shapely.ops import nearest_points

    # Extend at the curb loop by 2 cm to close quantization cracks.
    names = []
    result = []
    inset = loop.buffer(-0.020)
    for line in text.splitlines():
        row = line.split()
        if line.startswith("POLYGON_DEF "):
            names.append(row[1].split("_")[0])
        elif line.startswith("BEGIN_POLYGON "):
            name = names[int(row[1])]
        elif line.startswith("POLYGON_POINT ") and name in (
            "CargoYard",
            "WestYard",
            "TerminalDrive",
            "Access",
        ):
            p = Point(xy(*row[1:3]))
            if p.distance(loop) < 0.0001 and (
                name != "Access" or p.distance(Point(-146, -55)) < 10
            ):
                q = nearest_points(p, inset)[1]
                if q.distance(p) >= 0.035:
                    raise ValueError("Unexpected seam displacement")
                lon = 141.387777 + (q.x * C + q.y * S) / 84512
                lat = 40.696502 + (q.y * C - q.x * S) / 111048
                line = f"POLYGON_POINT {lon:.10f} {lat:.10f}"
        result.append(line)
    return result


def bare_access(lines):
    names = [
        Path(row.split()[1]).stem for row in lines if row.startswith("OBJECT_DEF ")
    ]
    kept = [n for n in names if n not in ("Tree", "Hedge")]
    for line in lines:
        if line.startswith("OBJECT_DEF ") and Path(line.split()[1]).stem not in kept:
            continue
        if line.startswith("OBJECT "):
            _, idx, rest = line.split(" ", 2)
            name = names[int(idx)]
            if name not in kept:
                continue
            line = f"OBJECT {kept.index(name)} {rest}"
        yield line


def xp(out, ground, access, bare, tool):
    from shapely import Polygon, union_all

    text = (ground / "overlay.txt").read_text()
    loops = []
    for name, shape in polygons(text):
        if name.startswith("Loop_"):
            rings = [
                [xy(*pt) for pt in points(r)] for r in shape.split("BEGIN_WINDING")[1:]
            ]
            loops.append(Polygon(rings[0], rings[1:]))
    if not loops:
        raise ValueError("Missing loop")
    loop = union_all(loops)
    for tag, src in [("F02", ground), ("A01", access)]:
        lines = align((src / "overlay.txt").read_text(), loop)
        if tag == "F02":
            lines, removed = filter_overlay(lines, [])
            (out / "removed.json").write_text(json.dumps(removed, indent=2) + "\n")
        elif bare:
            lines = list(bare_access(lines))
        if any("exclude_" in line or "NETWORK_DEF" in line for line in lines):
            raise ValueError("Unexpected operational change")
        name = "RJSM_Landside_" + tag
        source = src / "payload/xp/Custom Scenery" / name
        dest = out / "xp/Custom Scenery" / name
        for line in lines:
            if not line.startswith(("OBJECT_DEF ", "POLYGON_DEF ")):
                continue
            rel = Path(line.split()[1])
            (dest / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / rel, dest / rel)
            for directive in (source / rel).read_text().splitlines():
                if directive.startswith("TEXTURE"):
                    tex = rel.parent / directive.split()[-1]
                    shutil.copyfile(source / tex, dest / tex)
        checks = out / tag
        checks.mkdir()
        compile_overlay(checks, dest, tool, 40, 141, lines)


def read(path):
    return json.loads(path.read_text())


def guid(node):
    return node.find("LibraryObject").get("name").upper()


def select_furniture(placements, nodes, refs, bare, seen):
    for p, n in zip(placements, nodes.findall("SceneryObject"), strict=True):
        if bare and p["asset"] in ("Tree", "Hedge"):
            continue
        expected = ("RJSM_A01_" if p["asset"] == "P2Portal" else "RJSM_F02_") + p[
            "asset"
        ]
        key = (expected, p["lon"], p["lat"])
        if key in seen or refs.get(guid(n)) != expected:
            raise ValueError(key)
        seen.add(key)
        assert (
            float(n.get("heading")) == (p["heading"] + 180) % 360
            and float(n.get("alt")) == 0
            and n.get("altitudeIsAgl") == "TRUE"
        )
        assert all(float(n.get(k)) == p[k] for k in ["lon", "lat"])
        yield p, n


def check_lods(library, rows):
    """Match each SDK model's requested files to the planned exporter outputs."""
    outputs = {}
    for row in rows:
        asset = row["asset"]
        name = f"{asset}_LOD{row.get('lod', 0)}.gltf"
        outputs.setdefault(asset, []).append(name)
    for asset, files in outputs.items():
        (model,) = (library / asset).glob("*.xml")
        required = [n.attrib["ModelFile"] for n in ET.parse(model).findall("LODS/LOD")]
        if sorted(files) != sorted(required) or len(set(files)) != len(files):
            raise ValueError(f"Unresolved or duplicate LOD in {asset}")


def msfs(out, ground, access, bare, blender):
    ms = out / "msfs"
    write_project(
        ms / "project", "rjsm-landside-f02-a01", "RJSM Landside F02 A01", creator="RJSM"
    )
    sources = ms / "project/PackageSources"
    scene = ET.Element("FSData", version="9.0")
    refs = {}
    data = {"projected": [], "street": [], "furniture": []}
    shutil.copyfile(HOME / "export_projected.py", ms / "export_projected.py")
    shutil.copyfile(HOME.parents[1] / "targets/msfs2024/asobo.py", ms / "asobo.py")
    seen = set()
    for src in (ground / "payload", access / "payload"):
        for sub in ["projected", "maps", "project/PackageSources/modelLib"]:
            for f in (src / sub).iterdir():
                if f.name.startswith("."):
                    continue
                target = ms / sub / f.name
                target.parent.mkdir(parents=True, exist_ok=True)
                if target.exists():
                    raise FileExistsError(target)
                if f.is_dir():
                    shutil.copytree(f, target)
                    uid = (
                        ET.parse(next(target.glob("*.xml")))
                        .getroot()
                        .get("guid")
                        .upper()
                    )
                    if uid in refs:
                        raise ValueError(uid)
                    refs[uid] = target.name
                else:
                    shutil.copyfile(f, target)
        for key in ("projected", "street"):
            data[key].extend(read(src / (key + ".json")))
        nodes = ET.parse(src / "project/PackageSources/scene/placement.xml").getroot()
        if any(n.tag not in ("ProjectedMesh", "SceneryObject") for n in nodes):
            raise ValueError("Unexpected scene element")
        for p, n in select_furniture(
            read(src / "furniture.json"), nodes, refs, bare, seen
        ):
            data["furniture"].append(p)
            scene.append(n)
        for n in nodes.findall("ProjectedMesh"):
            assert refs[guid(n[0])] == n.get("displayName")
            if (
                float(n[0].get("heading")) != 185
                or float(n[0].get("alt")) != 0
                or n[0].get("altitudeIsAgl") != "TRUE"
            ):
                raise ValueError("Unexpected projection transform")
            scene.append(n)
    models = {r["asset"] for r in data["street"]}
    if bare != models.isdisjoint({"RJSM_F02_Tree", "RJSM_F02_Hedge"}):
        raise ValueError("Use the matching F02 vegetation mode")
    if (
        len(data["projected"]) != 40
        or len(seen) != (236 if bare else 340)
        or sum(k[0] == "RJSM_F02_Lamp" for k in seen) != 12
    ):
        raise ValueError("Unexpected F03 placement count")
    if set(refs.values()) != {r["asset"] for r in data["projected"] + data["street"]}:
        raise ValueError("Missing or orphaned library model")
    check_lods(sources / "modelLib", data["projected"] + data["street"])
    scene[:] = sorted(scene, key=lambda n: int(n.get("priority", 99)))
    write_xml(sources / "scene/placement.xml", scene)
    for key, rows in data.items():
        (ms / (key + ".json")).write_text(json.dumps(rows, indent=2) + "\n")
    with (out / "probe.log").open("w") as log:
        subprocess.run(
            [
                blender,
                "-b",
                "--factory-startup",
                "-t",
                "6",
                "--python-exit-code",
                "1",
                "-P",
                ms / "export_projected.py",
                "--",
                "--probe",
            ],
            stdout=log,
            stderr=subprocess.STDOUT,
            check=True,
        )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--msfs-only", action="store_true")
    cli.add_argument("--dsftool", type=Path)
    for k in ("ground", "access"):
        cli.add_argument("--" + k, type=Path, required=True)
    cli.add_argument("--blender", required=True)
    cli.add_argument("--without-vegetation", action="store_true")
    a = cli.parse_args()
    if not a.msfs_only and not a.dsftool:
        cli.error("--dsftool required for XP")
    out = a.out.resolve()
    out.mkdir(parents=True)
    if not a.msfs_only:
        xp(out, a.ground, a.access, a.without_vegetation, a.dsftool)
    msfs(out, a.ground, a.access, a.without_vegetation, a.blender)
    archive(
        out,
        "candidate",
        {
            p.relative_to(out).as_posix(): p
            for d in (["msfs"] if a.msfs_only else ["xp", "msfs"])
            for p in (out / d).rglob("*")
            if p.is_file()
            and not set(p.relative_to(out).parts) & {"probe", "__pycache__"}
        },
    )


if __name__ == "__main__":
    main()
