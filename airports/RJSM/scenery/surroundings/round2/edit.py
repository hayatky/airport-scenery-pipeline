# SPDX-License-Identifier: GPL-3.0-or-later
"""Probe original and independently editable copy. Requires a fresh build directory."""

import json
import runpy
import shutil
import struct
import sys
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[4]))
from tools.bundle_inputs import validate_manifest  # noqa: E402
from tools.inspect_asset import inspect  # noqa: E402

cfg = json.loads((here / "manifest.json").read_text())
validate_manifest(cfg, "RJSM")
src = Path(bpy.data.filepath)
dst = src.parent / "edit" / src.name
shutil.copytree(src.parent / "textures", dst.parent / "textures")
shutil.copyfile(src, dst)


def probe(path):
    for im in bpy.data.images:
        if im.source == "FILE":
            assert (
                im.filepath.startswith("//textures/")
                and Path(bpy.path.abspath(im.filepath)).is_file()
                and Path(bpy.path.abspath(im.filepath)).resolve().parent
                == path.parent / "textures"
            )
    for i in range(4):
        assert inspect(
            [f"{i + 1}0_LOD{i}"], [], "building" if not i else f"building_lod{i}", True
        )["passed"]
    runpy.run_path(str(here.parents[2] / "export_probe.py"))
    stats = []
    for i in range(4):
        m = json.loads((path.parent / "probe" / f"{path.stem}_LOD{i}.gltf").read_text())
        pp = [p for mesh in m["meshes"] for p in mesh["primitives"]]
        assert pp and len(m["materials"]) == 1
        assert all(
            {"NORMAL", "POSITION", "TANGENT", "TEXCOORD_0"} <= p["attributes"].keys()
            for p in pp
        )
        stats.append(
            [len(pp), sum(m["accessors"][p["indices"]]["count"] // 3 for p in pp)]
        )
        if i == 0:
            nodes = {n["name"]: n for n in m["nodes"]}

            def attr(part, key, model=m, lookup=nodes):
                p = model["meshes"][lookup[part]["mesh"]]["primitives"][0]
                acc = model["accessors"][p["attributes"][key]]
                if "max" in acc:
                    return acc["max"]
                assert acc["componentType"] == 5126 and acc["type"] == "VEC2"
                view = model["bufferViews"][acc["bufferView"]]
                data = (
                    path.parent / "probe" / model["buffers"][view["buffer"]]["uri"]
                ).read_bytes()
                base = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
                return [
                    0,
                    max(
                        struct.unpack_from(
                            "<ff", data, base + j * view.get("byteStride", 8)
                        )[1]
                        for j in range(acc["count"])
                    ),
                ]

            values = [
                nodes[cap]["translation"][1],
                attr(track, "POSITION")[1],
                attr(trim, "TEXCOORD_0")[1],
            ]
    return stats, values


cap, track, trim = [f"{src.stem}_{k}_LOD0" for k in ("Gutter", "Sill", "Fascia")]
stats, a = probe(src)
bpy.ops.wm.open_mainfile(filepath=str(dst))
bpy.context.preferences.filepaths.save_version = 0
bpy.data.objects[cap].location.z += 0.04
for v in bpy.data.objects[track].data.vertices:
    v.co.z *= 1.2
for loop in bpy.data.objects[trim].data.uv_layers.active.data:
    loop.uv.y += 0.25
bpy.ops.wm.save_as_mainfile(filepath=str(dst))
bpy.ops.wm.open_mainfile(filepath=str(dst))
after, b = probe(dst)
assert (
    stats == after
    and abs(b[0] - a[0] - 0.04) < 1e-5
    and abs(b[1] - a[1] * 1.2) < 1e-5
    and abs(b[2] - a[2] + 0.25) < 1e-5
)
(src.parent / "edit.json").write_text(
    json.dumps(dict(primitives_triangles=stats, before=a, after=b), indent=2)
)
