# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply isolated official glTFs to a fresh copy of the checked MS04-full sources."""

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import unquote

from airports.RJSM.export_lod_counts import inspect

ASSET = "RJSM_F02_P1Margin_shoulder"
LIB = Path("modelLib")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_files(root, manifest, expected):
    if sha(manifest) != expected:
        raise ValueError(manifest)
    for key, h in json.loads(manifest.read_text()).items():
        if sha(root / key) != h:
            raise ValueError(key)


def deps(lib, row):
    folder = lib / row["asset"]
    model = folder / (row["asset"] + "_LOD0.gltf")
    doc = json.loads(model.read_text(encoding="utf-8-sig"))
    if (
        inspect(model)["triangles"] != row["triangles"]
        or doc["asset"]["extensions"]["ASOBO_normal_map_convention"][
            "tangent_space_convention"
        ]
        != "DirectX"
    ):
        raise ValueError(model)
    images = [(folder / unquote(i["uri"])).resolve() for i in doc["images"]]
    prefix = "_".join(row["asset"].split("_")[:2]) + "_" + row["material"]
    expected = {f"{prefix}_{key}.png".lower() for key in ("ALBD", "NORM", "COMP")}
    assert len(images) == 3 and all(p.parent == lib / "texture" for p in images)
    assert {
        re.sub(r"_comp-[0-9]+[.]png$", "_comp.png", p.name.lower()) for p in images
    } == expected
    (buf,) = doc["buffers"]
    binary = (folder / unquote(buf["uri"])).resolve()
    assert binary.parent == folder and binary.suffix == ".bin"
    return {
        p.relative_to(lib)
        for p in [model, binary, *images, *(i.with_suffix(".png.xml") for i in images)]
    }


def stage(base, delta, out):
    if not __debug__:
        raise RuntimeError("Checks required")
    checked_files(
        base,
        base.parent / "files.json",
        "882a9227dac91cda000e6bf8fefe5c67332db5885060502b1d0a1382af6ac621",
    )
    checked_files(delta, delta.parent / "files.json", "PATCH_PIN")
    root = base / "project"
    if base in out.parents or delta in out.parents:
        raise ValueError("Use a separate destination")
    src = root / "PackageSources"
    lib = src / LIB
    fresh = delta / "project/PackageSources" / LIB
    rows = json.loads((delta / "projected.json").read_text())
    assert [r["asset"] for r in rows] == [ASSET]
    original = json.loads((base / "projected.json").read_text())
    assert all(row in original for row in rows)
    removed = set().union(*(deps(lib, r) for r in rows))
    added = set().union(*(deps(fresh, r) for r in rows))
    assert len(removed) == len(added) == 8
    models = list(lib.glob("*/*.gltf"))
    assert len(models) == 69 and len(list((lib / "texture").glob("*.png"))) == 66
    for f in models:
        if f.relative_to(lib) not in removed:
            doc = json.loads(f.read_text(encoding="utf-8-sig"))
            for item in doc.get("images", []) + doc.get("buffers", []):
                if (
                    "uri" in item
                    and (f.parent / unquote(item["uri"])).resolve().relative_to(lib)
                    in removed
                ):
                    raise ValueError(f"Shared file: {f}")
    out.mkdir()
    dest = out / "PackageSources"
    inventory = {p.relative_to(src): p for p in src.rglob("*") if p.is_file()}
    for key in removed:
        inventory.pop(LIB / key)
    for key in added:
        assert LIB / key not in inventory
        inventory[LIB / key] = fresh / key
    for k, p in inventory.items():
        target = dest / k
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, target)
        assert sha(target) == sha(p)
    assert deps(dest / LIB, rows[0]) == added
    for k in ("Project.xml", "PackageDefinitions/rjsm-b47-ms04-full.xml"):
        target = out / k.replace("ms04-full", "margin06")
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(
            (root / k)
            .read_bytes()
            .replace(b"ms04-full", b"margin06")
            .replace(b"MS04 full", b"margin06")
        )
    print("PASS: 68 glTFs reused; 1 replaced; source files checked", len(inventory))


if __name__ == "__main__":
    stage(*(Path(s).resolve() for s in sys.argv[1:]))
