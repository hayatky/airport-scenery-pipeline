# SPDX-License-Identifier: GPL-3.0-or-later
"""Plan one B47 trial with independent parking inputs. Never installs or uploads."""

import argparse
import hashlib
import json
import shutil
import struct
import xml.etree.ElementTree as ET
from itertools import combinations
from pathlib import Path
from uuid import UUID

import numpy as np
from shapely import Polygon, polygons, union_all

from airports.RJSM.export_candidate import save
from airports.RJSM.export_landside import check_lods, guid, read, select_furniture, xy
from airports.RJSM.export_ms01 import LIB, SCENE
from airports.RJSM.export_ms_integration import image_names, north_limit, plan
from airports.RJSM.export_trials.msfs.check_b import B47
from airports.RJSM.export_trials.shared import digest, require_hash
from targets.msfs2024.scaffold import write_xml

B47_FILES = "33d52c5c61901ea58b8960f302261c9d7001a25e9bdb9d661a055199215e92d1"


# P1 keeps all MS03 placements, P2 keeps the MS02 set or omits only P2Link.
PLACEMENTS = {
    "access": "550d972cdd0f19e89bd09e38d5e24c08d7b2ed6bafd330b200e56b1dfdf14eda",
    "p1": "6422e10ffb982ba7f537bb4612116cd59ceea8cd4379b1532a724eb02f0ffcc5",
    "p2": "b9e6a0aa1ded5d37d486561fd070e4759760b1b6dd3cfbafb18fb5d7e06f09c0",
    "p2-native": "f888676ee58659417747faaa8d83e7e0579a12d6a756285d0021e38212702ae0",
}


def footprint(path):
    # Intersection is evaluated between groups. Individual painted strokes can cross.
    raw = path.read_bytes()
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])
    (prim,) = doc["meshes"][0]["primitives"]

    def values(i, dtype):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        assert view["buffer"] == 0 and "sparse" not in a
        return np.ndarray(
            (a["count"],),
            dtype=dtype,
            buffer=raw,
            offset=28 + size + view.get("byteOffset", 0) + a.get("byteOffset", 0),
            strides=(view.get("byteStride", np.dtype(dtype).itemsize),),
        )

    xyz = values(prim["attributes"]["POSITION"], "(3,)<f4")
    assert np.isfinite(xyz).all() and abs(xyz[:, 1]).max() < 1e-5
    idx = prim["indices"]
    triangles = values(
        idx,
        {5121: "u1", 5123: "<u2", 5125: "<u4"}[doc["accessors"][idx]["componentType"]],
    ).reshape(-1, 3)
    return union_all(polygons((xyz[:, [0, 2]] * [1, -1])[triangles]))


def registry(library):
    refs = {}
    names = set()
    for model in library.glob("*/*.xml"):
        name = model.parent.name
        key = "{" + str(UUID(ET.parse(model).getroot().attrib["guid"])).upper() + "}"
        if key in refs or name.casefold() in names:
            raise ValueError(f"Duplicate model name or GUID: {name} {key}")
        refs[key] = name
        names.add(name.casefold())
    return refs


def copy(src, dst):
    if src.is_symlink() or dst.exists():
        raise ValueError(f"Unexpected link or duplicate: {src}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with src.open("rb") as f, dst.open("xb") as g:
        shutil.copyfileobj(f, g)
    require_hash(dst, digest(src))


def assemble(out, base, p1=None, p2=None, p2_native=None, access=None):
    if access and (not p1 or p2):
        raise ValueError("MS04 access requires P1 and no extended P2")
    if p2 and p2_native:
        raise ValueError("Choose only one P2")
    if not __debug__:
        raise RuntimeError("Checks required")
    manifest = base / "files.json"
    if not manifest.exists():
        manifest = base / "terminal-b47-ms03/files.json"
    require_hash(manifest, B47_FILES)
    hashes = read(manifest)
    plan(out)
    (out / "NOT_BUILDABLE").write_text(
        "Local plan only. No official conversion, installation or SDK build.\n"
    )
    for k, h in hashes.items():
        if k.startswith("terminal/") or k in {
            "walking.json",
            "asobo.py",
            "export_projected.py",
        }:
            require_hash(base / "input" / k, h)
            copy(base / "input" / k, out / k)
    require_hash(out / "terminal/RJSM_Terminal.blend", B47)
    scene = ET.parse(out / SCENE).getroot()
    origin = scene.find("SceneryObject")
    exclusion = Polygon(
        [xy(v.get("lon"), v.get("lat")) for v in scene.findall("Polygon/Vertex")]
    )
    groups = {"projected": [], "street": [], "furniture": []}
    seen = set()
    shapes = {}
    names = set()
    textures = set()
    for label, src, prefix, counts, last in [
        ("p1", p1, "RJSM_F02_", (27, 20, 227), "P1Margin"),
        ("access", access, "RJSM_A01_", (9, 4, 6), "TerminalDrive_asphalt"),
        ("p2", p2, "RJSM_A01_", (6, 4, 1), "P2Link"),
        ("p2-native", p2_native, "RJSM_A01_", (5, 4, 1), "P2Gate_asphalt"),
    ]:
        if src is None:
            continue
        for file in ("asobo.py", "export_projected.py"):
            require_hash(src / file, hashes[file])
        data = {k: read(src / (k + ".json")) for k in groups}
        assert tuple(map(len, data.values())) == counts
        projected = data["projected"]
        rows = projected + data["street"]
        assets = {r["asset"] for r in rows}
        assert all(
            (k.startswith(prefix) or (label == "access" and k == "RJSM_F02_Lamp"))
            and Path(k).name == k
            for k in assets
        )
        assert {r["name"] for r in projected} >= {last}
        assert {f.parent.name for f in (src / LIB).glob("*/*.xml")} == assets
        for model in (src / LIB).glob("*/*.xml"):
            dest = out / model.relative_to(src)
            if label == "access" and model.parent.name == "RJSM_F02_Lamp":
                require_hash(model, digest(dest))
            else:
                copy(model, dest)
        refs = registry(out / LIB)
        check_lods(out / LIB, rows)
        ground = ET.parse(src / SCENE).getroot()
        items = b"\n".join(ET.tostring(n).strip() for n in ground)
        if label == "p1":
            items = items.replace(
                b"RJSM_F02_P1Margin_shoulder", b"RJSM_F02_P1Margin_asphalt"
            )
        if hashlib.sha256(items).hexdigest() != PLACEMENTS[label]:
            raise ValueError(f"Unexpected placement or GUID change: {label}")
        assert len(ground) == counts[0] + counts[2]
        street = list(select_furniture(data["furniture"], ground, refs, True, seen))
        assert len(street) == counts[2] and all(p["enabled"] for p, _ in street)
        for item, _ in street:
            assert np.allclose(
                xy(item["lon"], item["lat"]), [item["x"], item["y"]], atol=0.001, rtol=0
            )
        for r in rows:
            name = r["name"]
            if label == "access" and r["asset"] == "RJSM_F02_Lamp":
                assert r in groups["street"]
                shared = Path("projected") / (name + ".glb")
                require_hash(src / shared, digest(out / shared))
                continue
            if name.casefold() in names or Path(name).name != name:
                raise ValueError(name)
            names.add(name.casefold())
            glb = Path("projected") / (name + ".glb")
            copy(src / glb, out / glb)
        images = set().union(*(image_names(r) for r in rows))
        assert images == {p.name for p in (src / "maps").glob("*.png")}
        for k in images:
            assert Path(k).name == k
            if k.casefold() in textures:
                require_hash(src / "maps" / k, digest(out / "maps" / k))
                continue
            textures.add(k.casefold())
            copy(src / "maps" / k, out / "maps" / k)
        by_asset = {r["asset"]: r for r in projected}
        pieces = []
        for mesh in ground.findall("ProjectedMesh"):
            (obj,) = mesh
            asset = mesh.attrib["displayName"]
            r = by_asset.pop(asset)
            assert (
                r["enabled"]
                and obj.tag == "SceneryObject"
                and obj.attrib == origin.attrib
            )
            assert (r["lat"], r["lon"], r["heading"], r["local_y_true_deg"]) == (
                40.696502,
                141.387777,
                5,
                5,
            )
            assert refs[guid(obj)] == asset and UUID(guid(obj)) == UUID(r["guid"])
            assert int(mesh.attrib["priority"]) == r["priority"]
            path = out / "projected" / (r["name"] + ".glb")
            north = north_limit(path)
            shape = footprint(path)
            if not np.isclose(north, shape.bounds[3]) or shape.intersects(exclusion):
                raise ValueError(
                    f"Projection conflicts with terminal exclusion: {asset}"
                )
            pieces.append(shape)
        assert not by_asset
        shapes[label] = union_all(pieces)
        scene.extend(ground)
        for k in groups:
            if label != "access" or k != "street":
                groups[k].extend(data[k])
    for first, second in combinations(shapes, 2):
        area = shapes[first].intersection(shapes[second]).area
        print(first, second, "overlap m²", area)
        if area >= 0.001:
            raise ValueError(f"Overlap: {first}, {second}")
    print(
        "Ground clearance to exclusion (m)",
        {k: round(v.distance(exclusion), 4) for k, v in shapes.items()},
    )
    refs = registry(out / LIB)
    assert set(refs) == {guid(n) for n in scene.iter("SceneryObject")}
    for obj in scene.iter("SceneryObject"):
        (ref,) = obj
        assert ref.tag == "LibraryObject" and float(ref.attrib["scale"]) == 1
    for k, v in groups.items():
        save(out / (k + ".json"), v)
    write_xml(out / SCENE, scene)
    report = dict(
        selected=list(shapes),
        models=len(refs),
        projections=len(groups["projected"]),
        objects=len(seen),
        ground_gltf=len(names),
        ground_png=len(textures),
        placements=digest(out / SCENE),
        terminal=B47,
    )
    save(out / "plan.json", report)
    print(report)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument(
        "--base",
        type=Path,
        required=True,
        help="verified B47 files.json and extracted input/",
    )
    cli.add_argument("--p1", type=Path)
    cli.add_argument("--access", type=Path)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--p2", type=Path)
    group.add_argument("--p2-native", type=Path)
    assemble(**vars(cli.parse_args()))
