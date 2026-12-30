# SPDX-License-Identifier: GPL-3.0-or-later
"""Plan one RJSM SDK project. Deliberately accepts no terminal model or official output."""

import argparse
import hashlib
import json
import struct
import xml.etree.ElementTree as ET
from pathlib import Path

from airports.RJSM.export_landside import (
    HOME,
    check_lods,
    guid,
    read,
    select_furniture,
    xy,
)
from airports.RJSM.export_ms01 import LIB, SCENE
from airports.RJSM.export_terminal import building
from targets.msfs2024.bundle import scene_xml
from targets.msfs2024.scaffold import write_model, write_project, write_xml

MS03_SHA = "7ee95dfe791f1658647bddb57e89aa323a0d0fbb2fa645ca53411e469d180112"
MANIFEST_SHA = "4b4d1a3469eaf98248245a45f3de504df5a60662ffbf93b5a3aa8c4351d6209a"


def check_hash(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected input: {path}")


def north_limit(path):
    # MS03 untransformed glTF positions are (X, height, -Y).
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])
    (node,) = doc["nodes"]
    assert not set(node).intersection(("translation", "rotation", "matrix", "scale"))
    (part,) = doc["meshes"][node["mesh"]]["primitives"]
    pos = doc["accessors"][part["attributes"]["POSITION"]]
    view = doc["bufferViews"][pos["bufferView"]]
    assert (
        pos["componentType"] == 5126 and pos["type"] == "VEC3" and "sparse" not in pos
    )
    start = 28 + size + view.get("byteOffset", 0) + pos.get("byteOffset", 0)
    return max(
        -struct.unpack_from("<fff", raw, start + i * view.get("byteStride", 12))[2]
        for i in range(pos["count"])
    )


def p1_inputs(folder):
    """Pin relative names and contents, excluding only the authoring probe."""
    if not folder.is_dir():
        raise ValueError("Expected the fixed MS03 p1/msfs folder")
    files = {}
    for path in folder.rglob("*"):
        rel = path.relative_to(folder)
        if rel.parts[0] == "probe":
            continue
        if path.is_symlink():
            raise ValueError(path)
        if path.is_file():
            files[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    digest = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    if len(files) != 124 or digest != MS03_SHA:
        raise ValueError("Unexpected MS03 input set")
    return files


def image_names(row):
    prefix = "_".join(row["asset"].split("_")[:2])
    suffixes = ["ALBD", "COMP", "NORM"]
    if row["material"] == "Street":
        suffixes.append("EMIS")
    return {f"{prefix}_{row['material']}_{suffix}.png" for suffix in suffixes}


def add_p1(out, folder, scene, images):
    files = p1_inputs(folder)
    (out / "ms03-files.json").write_text(
        json.dumps(files, sort_keys=True, indent=2) + "\n"
    )
    for key, expected in files.items():
        rel = Path(key)
        if rel.parts[0] == "project" and not rel.is_relative_to(LIB):
            continue
        dest = out / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as f:
            f.write((folder / rel).read_bytes())
        check_hash(dest, expected)
    ground = ET.parse(folder / SCENE).getroot()
    projected = read(out / "projected.json")
    rows = projected + read(out / "street.json")
    check_lods(out / LIB, rows)
    assert len(rows) == 47 and len(projected) == 27
    assert len({row["asset"] for row in rows}) == 32
    margin = next(r for r in projected if r["name"] == "P1Margin")
    loop = next(r for r in projected if r["name"] == "Loop_asphalt")
    assert margin["asset"] == "RJSM_F02_P1Margin_asphalt"
    assert image_names(margin) == image_names(loop)
    assert margin["texture_repeat_m"] == loop["texture_repeat_m"] == 8
    required = set().union(*(image_names(r) for r in rows))
    assert len(required) == 37 and required == {
        p.name for p in (out / "maps").glob("*.png")
    }
    assert {r["name"] for r in rows} == {
        p.stem for p in (out / "projected").glob("*.glb")
    }
    refs = {
        ET.parse(p).getroot().get("guid").upper(): p.parent.name
        for p in (out / LIB).glob("*/*.xml")
    }
    assert len(refs) == 33
    street = list(
        select_furniture(read(out / "furniture.json"), ground, refs, True, set())
    )
    assert len(street) == 227 and len(ground) == 254
    meshes = ground.findall("ProjectedMesh")
    assert len(meshes) == 27
    by_name = {row["asset"]: row for row in projected}
    assert len({m.get("displayName") for m in meshes}) == len(by_name) == 27
    for m in meshes:
        row = by_name[m.get("displayName")]
        (obj,) = m
        assert refs[guid(obj)] == m.get("displayName") == row["asset"]
        assert guid(obj) == "{" + row["guid"].upper() + "}"
        assert int(m.get("priority")) == row["priority"]
        assert obj.attrib == scene.find("SceneryObject").attrib
    for path in (out / "maps").glob("*.png"):
        name = path.name.casefold()
        if name in images:
            raise ValueError(f"Texture collision: {name}")
        images.add(name)
    limits = {
        r["name"]: north_limit(out / "projected" / (r["name"] + ".glb"))
        for r in projected
    }
    south = min(
        xy(v.get("lon"), v.get("lat"))[1] for v in scene.findall("Polygon/Vertex")
    )
    gap = south - max(limits.values())
    if gap <= 0:
        raise ValueError("Recheck projected meshes against building exclusion")
    scene.extend(ground)
    return {
        "source": "MS03 P1",
        "shared_asphalt": sorted(image_names(margin)),
        "north_y_m": limits,
        "exclusion_south_y_m": south,
        "minimum_separation_m": gap,
    }


def plan(out, p1=None):
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    manifest = HOME / "scenery/terminal/manifest.json"
    check_hash(manifest, MANIFEST_SHA)
    cfg = read(manifest)
    cfg["placement"]["msfs_building_exclusion"] = building(cfg["placement"])
    scene = scene_xml([(manifest.parent, cfg)])
    assert [n.tag for n in scene] == ["Polygon", "SceneryObject"]
    assert {n.get("name") for n in scene.findall("Polygon/Attribute")} == {
        "UniqueGUID",
        "ExcludeDetectedBuildings",
        "ExcludeOSMBuildings",
        "ExcludeMSBuildings",
    }
    obj = scene.find("SceneryObject")
    assert (
        obj.get("heading") == "185"
        and obj.get("alt") == "0"
        and obj.get("altitudeIsAgl") == "TRUE"
    )
    package = "rjsm-trial-terminal" + ("-p1" if p1 else "")
    out.mkdir(parents=True)
    (out / "NOT_BUILDABLE").write_text(
        "Planning only. No terminal geometry. No SDK build or installation.\n"
    )
    write_project(
        out / "project",
        package,
        "RJSM trial",
        creator="RJSM",
        order_hint="CUSTOM_AIRPORT",
    )
    write_model(out / LIB, cfg)
    images = {
        f"{prefix}_{suffix}.png".casefold()
        for prefix in cfg["materials"].values()
        for suffix in ("ALBD", "NORM", "COMP", "EMIS")
    }
    assert len(images) == 8
    clearance = add_p1(out, p1, scene, images) if p1 else None
    write_xml(out / SCENE, scene)
    models = list((out / LIB).glob("*/*.xml"))
    ids = [ET.parse(f).getroot().get("guid").upper() for f in models]
    assert len(ids) == len(set(ids)) == (33 if p1 else 1)
    assert set(ids) == {guid(o) for o in ET.parse(out / SCENE).iter("SceneryObject")}
    assert not list((out / "project").rglob("*.gltf"))
    report = dict(
        package=package,
        models=len(ids),
        placements=len(list(scene.iter("SceneryObject"))),
        images=sorted(images),
        clearance=clearance,
        terminal="pending",
    )
    (out / "plan.json").write_text(json.dumps(report, indent=2) + "\n")
    print(
        package,
        len(ids),
        report["placements"],
        len(images),
        clearance and clearance["minimum_separation_m"],
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--p1", type=Path, help="MS03 final/p1/msfs directory only")
    opts = parser.parse_args()
    plan(opts.out, opts.p1)
