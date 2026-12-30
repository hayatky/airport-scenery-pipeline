# SPDX-License-Identifier: GPL-3.0-or-later
"""Reopen and inspect each independent asset, then probe the exported tangents."""

import json
import runpy
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
from tools.bundle_inputs import validate_manifest  # noqa: E402
from tools.inspect_asset import inspect  # noqa: E402

root = Path(sys.argv[-1]).resolve()
results = {}
seen = set()
for name in json.loads((HERE / "dimensions.json").read_text()):
    cfg = json.loads((HERE / name / "manifest.json").read_text())
    validate_manifest(cfg, "RJSM")
    if cfg["guid"] in seen:
        raise ValueError("duplicate guid")
    seen.add(cfg["guid"])
    folder = root / name
    bpy.ops.wm.open_mainfile(filepath=str(folder / (cfg["asset"] + ".blend")))
    lods = {}
    for i in range(4):
        key = f"{i + 1}0_LOD{i}"
        bpy.data.collections[key].hide_viewport = False
        bpy.context.view_layer.update()
        lods[key] = inspect(
            [key], [], "building" if not i else f"building_lod{i}", True
        )
    (folder / "qa.json").write_text(
        json.dumps(
            dict(lods=lods, passed=all(d["passed"] for d in lods.values())), indent=2
        )
    )
    results[name] = []
    if not all(d["passed"] for d in lods.values()):
        continue
    runpy.run_path(str(HERE.parents[1] / "export_probe.py"))
    for i in range(4):
        model = json.loads(
            (folder / "probe" / f"{cfg['asset']}_LOD{i}.gltf").read_text()
        )
        primitives = [p for mesh in model["meshes"] for p in mesh["primitives"]]
        if not all(
            {"POSITION", "TEXCOORD_0", "NORMAL", "TANGENT"} <= p["attributes"].keys()
            for p in primitives
        ):
            raise ValueError(name)
        if {m["name"] for m in model["materials"]} != {
            f"M_{cfg['asset']}_{role}" for role in cfg["lod_materials"][i]
        }:
            raise ValueError((name, i, model["materials"]))
        results[name].append(
            dict(
                tris=lods[f"{i + 1}0_LOD{i}"]["metrics"]["evaluated_triangles"],
                vertices=sum(
                    model["accessors"][p["attributes"]["POSITION"]]["count"]
                    for p in primitives
                ),
                primitives=len(primitives),
            )
        )
(root / "summary.json").write_text(json.dumps(results, indent=2))
if any(len(v) != 4 for v in results.values()):
    raise ValueError(results)
