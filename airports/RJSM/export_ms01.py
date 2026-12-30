# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the MS01 standalone SDK inputs and verify against the F03 bare control."""

import argparse
import json
import shutil
import subprocess
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from airports.RJSM.export_landside import HOME, check_lods, guid, read, select_furniture
from airports.RJSM.export_terminal import archive, digest

PATCH = {
    "P1_asphalt",
    "Verge_grass",
    "Bays_white",
    "Edge_white",
    "CrossArrival_walk",
    "CrossDeparture_walk",
}
SCENE = "project/PackageSources/scene/placement.xml"
LIB = "project/PackageSources/modelLib"


def inputs(root):
    files = [
        root / n
        for n in (
            "asobo.py",
            "export_projected.py",
            "furniture.json",
            "projected.json",
            "street.json",
            "project/Project.xml",
            SCENE,
        )
    ]
    for pattern, count in [
        ("maps/*.png", 57),
        ("projected/*.glb", 64),
        (LIB + "/*/*.xml", 46),
        ("project/PackageDefinitions/*.xml", 1),
    ]:
        group = list(root.glob(pattern))
        if len(group) != count:
            raise ValueError(pattern)
        files.extend(group)
    return {p.relative_to(root).as_posix(): digest(p) for p in files}


def check_scene(src, base):
    old = read(base / "furniture.json")
    new = read(src / "furniture.json")
    removed = [
        i
        for i, p in enumerate(old)
        if p["asset"] == "WaveRail" and (p["x"], p["y"]) in {(20, -35.05), (22, -35.05)}
    ]
    assert (
        len(removed) == 2 and [p for i, p in enumerate(old) if i not in removed] == new
    )
    counts = Counter(p["asset"] for p in new)
    assert counts == {
        "WaveRail": 52,
        "KerbBlock": 166,
        "Lamp": 12,
        "P2Portal": 1,
        "Ramp": 2,
        "ParkingSign": 1,
    }
    scene = ET.parse(src / SCENE).getroot()
    control = ET.parse(base / SCENE).getroot()
    items = control.findall("SceneryObject")
    for i in removed:
        control.remove(items[i])
    assert ET.canonicalize(ET.tostring(scene), strip_text=True) == ET.canonicalize(
        ET.tostring(control), strip_text=True
    )
    assert len(scene) == 274 and len(scene.findall("ProjectedMesh")) == 40
    refs = {
        ET.parse(p).getroot().get("guid").upper(): p.parent.name
        for p in (src / LIB).glob("*/*.xml")
    }
    assert (
        len(refs) == 46
        and len(list(select_furniture(new, scene, refs, True, set()))) == 234
    )
    planes = read(src / "projected.json")
    assert len(planes) == 40
    for mesh in scene.findall("ProjectedMesh"):
        (obj,) = mesh
        assert (
            refs[guid(obj)] == mesh.get("displayName")
            and float(obj.get("heading")) == 185
        )
        assert obj.get("altitudeIsAgl") == "TRUE" and float(obj.get("alt")) == 0
    check_lods(src / LIB, planes + read(src / "street.json"))
    changed = set()
    for a, b in zip(read(base / "projected.json"), planes, strict=True):
        if a != b:
            assert (a | {"vertices": b["vertices"], "triangles": b["triangles"]}) == b
            changed.add(b["name"])
    assert changed == PATCH
    print("Projected 40 at 185 deg AGL 0; furniture", counts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--input", type=Path, required=True)
    cli.add_argument("--control", type=Path, required=True)
    cli.add_argument("--blender", required=True)
    args = cli.parse_args()
    out = args.out.resolve()
    src = args.input.resolve()
    base = args.control.resolve()
    before, after = inputs(base), inputs(src)
    assert before.keys() == after.keys()
    assert {k for k in before if before[k] != after[k]} == {
        SCENE,
        "furniture.json",
        "projected.json",
        *(f"projected/{name}.glb" for name in PATCH),
    }
    assert after["export_projected.py"] == digest(HOME / "export_projected.py")
    assert after["asobo.py"] == digest(HOME.parents[1] / "targets/msfs2024/asobo.py")
    out.mkdir(parents=True)
    ms = out / "msfs"
    for name in after:
        dst = ms / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / name, dst)
    assert inputs(ms) == after
    check_scene(ms, base)
    with (out / "probe.log").open("w") as log:
        subprocess.run(
            [
                args.blender,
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
    changed = set()
    bins = list((ms / "probe").glob("*/*.bin"))
    assert len(bins) == 64
    for f in bins:
        rel = f.relative_to(ms)
        assert digest(f) == digest(src / rel)
        if digest(f) != digest(base / rel):
            changed.add(f.parent.name)
            doc = read(f.with_suffix(".gltf"))
            part = doc["meshes"][0]["primitives"][0]
            pos = doc["accessors"][part["attributes"]["POSITION"]]
            assert pos["min"][1] == pos["max"][1] == 0
    assert changed == {"RJSM_F02_" + key for key in PATCH}
    print("Changed binaries", sorted(changed))
    archive(out, "candidate", {"msfs/" + name: ms / name for name in after})
    (out / "candidate-files.json").rename(out / "files.json")
    assert json.loads((out / "files.json").read_text()) == {
        "msfs/" + name: h for name, h in after.items()
    }
    print(len(after), digest(out / "candidate.zip"))


if __name__ == "__main__":
    main()
