# SPDX-License-Identifier: GPL-3.0-or-later
import json
import runpy
import shutil
import sys
from pathlib import Path

import bpy

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[3]))
from tools.bundle_inputs import validate_manifest  # noqa: E402
from tools.inspect_asset import inspect  # noqa: E402

folder = Path(sys.argv[-1]).resolve()
cfg = json.loads((folder / "manifest.json").read_text())
validate_manifest(cfg, "RJSM")
asset = cfg["asset"]


def probe(d):
    bpy.ops.wm.open_mainfile(
        filepath=str(d / (asset + ".blend")), load_ui=False, use_scripts=False
    )
    assert len(bpy.data.images) == 5
    for im in bpy.data.images:
        assert (
            im.filepath.startswith("//textures/")
            and im.users
            and tuple(im.size) == (1024, 1024)
        )
    reports = {}
    for i in range(4):
        key = f"{i + 1}0_LOD{i}"
        reports[key] = inspect(
            [key], [], "building" if not i else f"building_lod{i}", True
        )
        assert reports[key]["passed"], reports[key]
    (d / "qa.json").write_text(json.dumps(reports, indent=2))
    runpy.run_path(str(here.parents[1] / "export_probe.py"))
    stats = []
    for i in range(4):
        model = json.loads((d / "probe" / f"{asset}_LOD{i}.gltf").read_text())
        pp = [p for mesh in model["meshes"] for p in mesh["primitives"]]
        assert len(model["materials"]) == 1 and all(
            {"TANGENT", "NORMAL", "POSITION", "TEXCOORD_0"} <= p["attributes"].keys()
            for p in pp
        )
        stats.append(
            [
                len(pp),
                sum(model["accessors"][p["indices"]]["count"] // 3 for p in pp),
                sum(
                    model["accessors"][p["attributes"]["POSITION"]]["count"] for p in pp
                ),
            ]
        )
    return stats


stats = probe(folder)
edit = folder.parent / (asset + "-qa") / "edit"
shutil.copytree(folder / "textures", edit / "textures")
name = asset + "_Latch_LOD0"
obj = bpy.data.objects[name]
obj.location.z += 0.04
obj.data.vertices[0].co.x += 0.02
obj.data.uv_layers.active.data[0].uv.x += 0.001


def values(o):
    return [o.location.z, o.data.vertices[0].co.x, o.data.uv_layers.active.data[0].uv.x]


before = values(obj)
bpy.ops.wm.save_as_mainfile(
    filepath=str(edit / (asset + ".blend")), relative_remap=False
)
assert probe(edit) == stats and values(bpy.data.objects[name]) == before
(edit.parent / "stats.json").write_text(json.dumps(stats))
