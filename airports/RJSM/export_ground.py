# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare a landside-only ground trial in a fresh local folder."""

import argparse
import json
import math
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from airports.RJSM.scenery.ground.verify import check_model, points
from targets.msfs2024.scaffold import add_object, write_model, write_project, write_xml
from tools.pack_textures import pack

HOME = Path(__file__).resolve().parent
SOURCE = HOME / "work/ground/d"
LAYERS = [
    "Loop",
    "P1",
    "Walk",
    "Verge",
    "Access",
    "Kerb",
    "Edge",
    "CrossDeparture",
    "CrossArrival",
    "Lanes",
    "Bays",
    "Accessible",
    "Bus",
    "Path",
    "Drains",
]


def remove_terminal_side(text):
    """Select by material and location, independent of polygon order."""
    header, *blocks = text.split("BEGIN_POLYGON ")
    defs = [s.split()[1] for s in header.splitlines() if s.startswith("POLYGON_DEF ")]
    keep = [header]
    removed = []
    for block in blocks:
        mat = defs[int(block.split()[0])]
        if mat in ("guide.pol", "tactile.pol"):
            lat = [
                float(s.split()[2])
                for s in block.splitlines()
                if s.startswith("POLYGON_POINT ")
            ]
            # At both crossings the roadway separates the two sets of strips.
            if min(lat) > 40.69627:
                removed.append(mat)
                continue
        keep.append(block)
    if sorted(removed) != ["guide.pol", "tactile.pol"]:
        raise ValueError("Recheck crossing coordinates")
    return "BEGIN_POLYGON ".join(keep)


def xp(out, tool, rows, source=SOURCE, layers=LAYERS, tag="D01", objects=()):
    package = out / f"xp/Custom Scenery/RJSM_Landside_{tag}"
    nav = package / "Earth nav data/+40+140"
    nav.mkdir(parents=True)
    definitions = []
    polys = []
    for layer in layers:
        folder = source / "xp" / layer
        local_defs = []
        text = folder.with_suffix(".txt").read_text()
        if tag == "F02" and layer in ("CrossArrival", "CrossDeparture"):
            text = remove_terminal_side(text)
        for line in text.splitlines():
            if line.startswith("POLYGON_DEF "):
                pol = folder / line.split()[1]
                key = f"{layer}_{pol.stem}"
                p = rows[key]["priority"]
                order = f"taxiways {p}" if p < 2 else f"markings {p - 3}"
                content = (
                    pol.read_text().split("LAYER_GROUP")[0] + f"LAYER_GROUP {order}\n"
                )
                (package / f"{key}.pol").write_text(content)
                tex = pol.stem + "_BaseColor.png"
                shutil.copyfile(folder / tex, package / tex)
                local_defs.append(len(definitions))
                definitions.append(f"POLYGON_DEF {key}.pol")
            elif line.startswith("BEGIN_POLYGON "):
                _, idx, heading, dim = line.split()
                polys.append(f"BEGIN_POLYGON {local_defs[int(idx)]} {heading} {dim}")
            elif line.startswith(
                ("BEGIN_WINDING", "POLYGON_POINT", "END_WINDING", "END_POLYGON")
            ):
                polys.append(line)
    header = (source / "xp/P1.txt").read_text().split("POLYGON_DEF")[0]
    src = out.parent / "overlay.txt"
    dst = out.parent / "decoded.txt"
    src.write_text(header + "\n".join(definitions + polys + list(objects)) + "\n")
    dsf = nav / "+40+141.dsf"
    subprocess.run([tool, "--text2dsf", src, dsf], check=True)
    subprocess.run([tool, "--dsf2text", dsf, dst], check=True)
    if definitions != [
        line for line in dst.read_text().splitlines() if line.startswith("POLYGON_DEF ")
    ]:
        raise ValueError("DSF definitions changed")
    remaining = points(dst)
    errors = []
    originals = points(src)
    for head, original in originals:
        _, i = min(
            (math.dist(original[0], coords[0]), i)
            for i, (h, coords) in enumerate(remaining)
            if h == head and len(original) == len(coords)
        )
        _, restored = remaining.pop(i)
        if len(set(restored)) != len(restored):
            raise ValueError("Collapsed vertices")
        errors.extend(
            math.hypot((x - a) * 84512, (y - b) * 111048)
            for (x, y), (a, b) in zip(original, restored, strict=True)
        )
    if remaining or max(errors) > 0.02:
        raise ValueError("DSF coordinate mismatch")
    print(len(originals), len(errors), max(errors))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("name")
    cli.add_argument("--dsftool", type=Path, required=True)
    args = cli.parse_args()
    if not re.fullmatch("[A-Za-z0-9_-]+", args.name):
        cli.error("Expected a new run name")
    out = HOME / "work/export" / args.name / "payload"
    out.mkdir(parents=True)
    build(out, args.dsftool.resolve())


def build(out, tool, source=SOURCE, layers=LAYERS, tag="D01", objects=()):
    rows = {
        r["name"]: r
        for r in json.loads((source / "projected.json").read_text())
        if r["layer"] in layers
    }
    if {r["layer"] for r in rows.values()} != set(layers):
        raise ValueError("Missing ground layer")
    rows["Drains_black"]["priority"] = 4
    rows["Drains_curb"]["priority"] = 5
    xp(out, tool, rows, source, layers, tag, objects)
    project = out / "project"
    write_project(
        project, f"rjsm-landside-{tag.lower()}", f"RJSM Landside {tag}", creator="RJSM"
    )
    scene = ET.Element("FSData", version="9.0")
    (out / "projected").mkdir()
    batches = json.loads((source / "mesh.json").read_text())["batches"]
    for name, r in rows.items():
        r["enabled"] = True
        r["heading"] = r["local_y_true_deg"]
        r["asset"] = f"RJSM_{tag}_" + name
        r["min_size"] = [0]
        src = source / "projected" / f"{name}.glb"
        r["triangles"], r["vertices"] = check_model(
            src, len(batches[name]["triangles"])
        )
        shutil.copyfile(src, out / "projected" / src.name)
        write_model(project / "PackageSources/modelLib", r)
        mesh = ET.SubElement(
            scene, "ProjectedMesh", priority=str(r["priority"]), displayName=r["asset"]
        )
        add_object(mesh, r, r)
    write_xml(project / "PackageSources/scene/placement.xml", scene)
    for mat in sorted({r["material"] for r in rows.values()}):
        pack(source / "textures", out.parent / "packed", mat, fill_missing=True)
        for key in ("ALBD", "COMP", "NORM"):
            filename = f"{mat}_{key}.png"
            (out / "maps").mkdir(exist_ok=True)
            shutil.copyfile(
                out.parent / "packed/msfs2024" / filename,
                out / "maps" / (f"RJSM_{tag}_" + filename),
            )
    (out / "projected.json").write_text(
        json.dumps(list(rows.values()), indent=2) + "\n"
    )
    shutil.copyfile(HOME / "export_projected.py", out / "export_projected.py")
    shutil.copyfile(HOME.parents[1] / "targets/msfs2024/asobo.py", out / "asobo.py")


if __name__ == "__main__":
    main()
