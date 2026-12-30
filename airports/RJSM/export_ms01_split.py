# SPDX-License-Identifier: GPL-3.0-or-later
"""Partition the unconverted MS01 input for mutually exclusive diagnostic runs."""

import argparse
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from airports.RJSM.export_candidate import digest, save
from airports.RJSM.export_landside import check_lods, guid, read, select_furniture
from airports.RJSM.export_ms01 import LIB, SCENE, inputs
from airports.RJSM.export_terminal import archive
from targets.msfs2024.scaffold import write_project, write_xml

P2 = {"P2Gate", "P2Aisles", "P2Shoulders", "GateChannel", "P2Wear"}
# A01 uses the F02 Lamp model. Split by placement, not by model GUID.
ACCESS_LAMPS = {
    (-26, -111),
    (-22, -145),
    (-16, -177),
    (74, -30),
    (129, -30),
    (-184, -31),
}


def split(src, out, blender):
    hashes = inputs(src)
    if {"msfs/" + k: v for k, v in hashes.items()} != read(src.parent / "files.json"):
        raise ValueError("Input differs from MS01 file list")
    scene = ET.parse(src / SCENE).getroot()
    models = {
        ET.parse(f).getroot().get("guid").upper(): f
        for f in (src / LIB).glob("*/*.xml")
    }
    planes = {r["asset"]: r for r in read(src / "projected.json")}
    furniture = dict(
        (n, p)
        for p, n in select_furniture(
            read(src / "furniture.json"),
            scene,
            {k: f.parent.name for k, f in models.items()},
            True,
            set(),
        )
    )
    groups = {}
    for node in scene:
        if node.tag == "ProjectedMesh":
            row = planes[node.get("displayName")]
            if models[guid(node[0])].parent.name != row["asset"]:
                raise ValueError("Incorrect mesh GUID")
            group = (
                "p1"
                if row["asset"].startswith("RJSM_F02_")
                else "p2"
                if row["layer"] in P2
                else "access"
            )
        elif node.tag == "SceneryObject":
            p = furniture[node]
            group = "p1"
            if p["asset"] == "P2Portal":
                group = "p2"
            elif p["asset"] == "Lamp" and (p["x"], p["y"]) in ACCESS_LAMPS:
                group = "access"
        else:
            raise ValueError(node.tag)
        groups[node] = group
    out.mkdir(parents=True)
    for key, counts in [("p1", (26, 227)), ("p2", (5, 1)), ("access", (9, 6))]:
        folder = out / key
        ms = folder / "msfs"
        write_project(
            ms / "project", "rjsm-ms01-" + key, "RJSM MS01 " + key, creator="RJSM"
        )
        part = ET.Element(scene.tag, scene.attrib)
        part.extend(n for n in scene if groups[n] == key)
        write_xml(ms / SCENE, part)
        selected = {n.get("displayName") for n in part.findall("ProjectedMesh")}
        projected = [r for name, r in planes.items() if name in selected]
        objects = part.findall("SceneryObject")
        placed = [furniture[n] for n in objects]
        if (len(projected), len(placed)) != counts:
            raise ValueError("Unexpected MS01 selection")
        selected.update(models[guid(n)].parent.name for n in objects)
        street = [r for r in read(src / "street.json") if r["asset"] in selected]
        rows = projected + street
        if {r["asset"] for r in rows} != selected:
            raise ValueError("Missing model")
        for name, data in [
            ("projected", projected),
            ("street", street),
            ("furniture", placed),
        ]:
            save(ms / (name + ".json"), data)
        files = {"asobo.py", "export_projected.py"}
        files.update(
            f.relative_to(src).as_posix()
            for f in models.values()
            if f.parent.name in selected
        )
        for r in rows:
            files.add(f"projected/{r['name']}.glb")
            prefix = "_".join(r["asset"].split("_")[:2])
            for suffix in ["ALBD", "COMP", "NORM"]:
                files.add(f"maps/{prefix}_{r['material']}_{suffix}.png")
            if r["material"] == "Street":
                files.add(f"maps/{prefix}_Street_EMIS.png")
        for name in files:
            target = ms / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src / name, target)
            if digest(target) != hashes[name]:
                raise ValueError(name)
        check_lods(ms / LIB, rows)
        payload = {
            f.relative_to(folder).as_posix(): f for f in ms.rglob("*") if f.is_file()
        }
        with (folder / "probe.log").open("w") as log:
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
        bins = list((ms / "probe").glob("*/*.bin"))
        if len(bins) != len(rows) or any(
            digest(f) != digest(src / f.relative_to(ms)) for f in bins
        ):
            raise ValueError("Changed geometry")
        archive(folder, "candidate", payload)
        (folder / "candidate-files.json").rename(folder / "files.json")
        print(key, counts, len(selected), len(bins), len(payload))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--input", required=True, type=Path)
    cli.add_argument("--blender", required=True)
    args = cli.parse_args()
    split(args.input.resolve(), args.out.resolve(), args.blender)
