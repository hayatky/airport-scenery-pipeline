# SPDX-License-Identifier: GPL-3.0-or-later
"""Compose staged B48 sources without modifying donors or copying SDK caches."""

import argparse
import hashlib
import json
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native08 import OLD, SCENE, read, required, selected, sha
from stage_margin import ASSET, checked_files, deps

BASE = "34fcec551d6395be31073a43ea20aa4f0a06584cebd7e4fd169bab9290632f1f"
LIB = Path("PackageSources/modelLib")
TERM = "RJSM_Terminal"
GATE = "RJSM_A01_P2Gate_asphalt"
AISLES = "RJSM_A01_P2Aisles_asphalt"
TARGET = "62cb3bbeed016fbd5c9231ec8ba5de6ac10dc7e28ae79c35d2f06e8e47daccb5"


def geometry(model):
    doc = read(model)
    (buf,) = doc["buffers"]
    binary = (model.parent / unquote(buf["uri"])).resolve()
    assert binary.parent == model.parent
    data = binary.read_bytes()

    def stream(index):
        a = doc["accessors"][index]
        v = doc["bufferViews"][a["bufferView"]]
        assert v["buffer"] == 0 and "sparse" not in a
        size = {"VEC3": 3, "SCALAR": 1}[a["type"]] * {
            5121: 1,
            5123: 2,
            5125: 4,
            5126: 4,
        }[a["componentType"]]
        start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = v.get("byteStride", size)
        end = start + stride * (a["count"] - 1) + size
        assert stride >= size and 0 <= start < end <= v.get("byteOffset", 0) + v[
            "byteLength"
        ] <= len(data)
        raw = (
            data[start:end]
            if stride == size
            else b"".join(data[i : i + size] for i in range(start, end, stride))
        )
        return hashlib.sha256(raw).digest()

    return sorted(
        (stream(p["attributes"]["POSITION"]), stream(p["indices"]))
        for m in doc["meshes"]
        for p in m["primitives"]
    )


# POSITION and index data from the checked standard exports, independent of mesh order.
EXPECTED = {
    "RJSM_Terminal_LOD0.gltf": "ed0118a1865a548bfe38e8fdbb29a393e2591a5b8c32af06ff9aa625ace16be0",
    "RJSM_Terminal_LOD1.gltf": "de0207fd72ddc5b9f61032f4d57ecb82f574e24d2ce295c8493899a2b1f54a11",
    "RJSM_Terminal_LOD2.gltf": "92e77d89c9411cfd96841d8a9e5cbaae00e6006e463fa661f9958e565e9d9bf6",
    "RJSM_Terminal_LOD3.gltf": "6d7322144f835f19955766435c542d808b81e7ad51621bb9b5af7696b4023010",
    "RJSM_F02_P1Margin_shoulder_LOD0.gltf": "89966834b9eb2709961706cb1de0c4b485645624c31060abc813da7feea82716",
    "RJSM_A01_P2Gate_asphalt_LOD0.gltf": "8ed23b5b4e78422018d3cd48275912dfe3981ebf74af2e90a2d3a63afbe6e451",
    "RJSM_A01_P2Aisles_asphalt_LOD0.gltf": "c89a1596f2910285b6da7dd6ddaacf7cb000d1e54a671b7802c3f8891d96db3c",
}


def check_geometry(model):
    actual = hashlib.sha256(b"".join(a + b for a, b in geometry(model))).hexdigest()
    assert actual == EXPECTED[model.name], model


def compose(base, out, native=None, margin=None, gate=None, target=None):
    if not __debug__ or (native and target):
        raise ValueError("Enable checks and select one access option")
    assert not out.exists() and all(
        p not in out.parents for p in (base, margin, gate) if p
    )
    checked_files(base, base.parent / "files.json", BASE)
    src = base / "project"
    lib = src / LIB
    assert sha(base / SCENE) == OLD
    files = {p.relative_to(lib): p for p in required(lib, ET.parse(base / SCENE))}
    assert len(files) == 318
    for i in range(4):
        name = f"{TERM}_LOD{i}.gltf"
        model = lib / TERM / name
        check_geometry(model)
        assert (
            read(model)["asset"]["extensions"]["ASOBO_normal_map_convention"][
                "tangent_space_convention"
            ]
            == "DirectX"
        )
    scene = (base / SCENE).read_bytes()
    access = "drive"
    if native:
        scene = selected(base, native)
        access = "native"
        for asset, _ in read(native)["remove_assets"]:
            keys = [k for k in files if k.parts[0] == asset]
            assert len(keys) == 3
            for k in keys:
                del files[k]
    if target:
        assert sha(target) == TARGET
        scene = target.read_bytes()
        assert scene.startswith((base / SCENE).read_bytes().split(b"</FSData>")[0])
        access = "target06"
    for donor, label, rows in [
        (margin, "margin06", [(ASSET, 14, "shoulder")]),
        (gate, "gate07", [(GATE, 3, "edge07"), (AISLES, 219, "asphalt")]),
    ]:
        if not donor:
            continue
        assert (
            ET.parse(donor / "Project.xml").getroot().get("Name") == "rjsm-b47-" + label
        )
        assert sha(donor / "PackageSources/scene/placement.xml") == OLD
        other = donor / LIB
        for asset, triangles, material in rows:
            xml = Path(asset) / (asset + ".xml")
            assert sha(other / xml) == sha(lib / xml)
            check_geometry(other / asset / (asset + "_LOD0.gltf"))
            keys = deps(
                other, dict(asset=asset, triangles=triangles, material=material)
            )
            remove = [
                k
                for k in files
                if (k.parts[0] == asset and k != xml)
                or (
                    asset == ASSET
                    and k.parent.name == "texture"
                    and k.name.lower().startswith("rjsm_f02_shoulder_")
                )
            ]
            assert len(remove) == (8 if asset == ASSET else 2)
            for k in remove:
                del files[k]
            for k in keys:
                if k in files:
                    assert (
                        asset == AISLES
                        and k.parent.name == "texture"
                        and sha(files[k]) == sha(other / k)
                    ), k
                else:
                    assert not (asset == AISLES and k.parent.name == "texture")
                    files[k] = other / k
    assert len({k.as_posix().casefold() for k in files}) == len(files)
    root = ET.fromstring(scene)
    assert [
        len(root.findall(k)) for k in ("ProjectedMesh", "SceneryObject", "Polygon")
    ] == [38 if native else 41, 232 if native else 235, 2 if target else 1]
    assert sum(k.suffix == ".png" for k in files) == (69 if gate else 66)
    assert sum(k.suffix == ".gltf" for k in files) == (66 if native else 69)
    tag = "rjsm-b48-" + access + ("-m06" if margin else "") + ("-g07" if gate else "")
    out.mkdir()
    for k, p in files.items():
        dest = out / LIB / k
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)
        assert sha(dest) == sha(p)
    placement = out / "PackageSources/scene/placement.xml"
    placement.parent.mkdir()
    placement.write_bytes(scene)
    for key in ("Project.xml", "PackageDefinitions/rjsm-b48-ms04-full.xml"):
        dest = out / key.replace("rjsm-b48-ms04-full", tag)
        dest.parent.mkdir(exist_ok=True)
        dest.write_bytes(
            (src / key)
            .read_bytes()
            .replace(b"rjsm-b48-ms04-full", tag.encode())
            .replace(b"B48 MS04 full", tag.encode())
        )
    verified = required(out / LIB, ET.parse(placement))
    assert len(verified) == len(files)
    print(
        json.dumps(
            dict(
                package=tag,
                placement=sha(placement),
                sources={
                    p.relative_to(out).as_posix(): sha(p) for p in sorted(verified)
                },
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser()
    parser.add_argument("base", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--margin", type=Path)
    parser.add_argument("--gate", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--native", type=Path)
    group.add_argument("--target", type=Path)
    compose(
        **{k: v.resolve() if v else None for k, v in vars(parser.parse_args()).items()}
    )
