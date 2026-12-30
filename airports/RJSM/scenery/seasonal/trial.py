# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline glTF comparison only. No package, placement or running-sim changes."""

import argparse
import json
import sys
from pathlib import Path

import bpy

p = argparse.ArgumentParser()
p.add_argument("output", type=Path)
p.add_argument("--sim", choices=["xp12", "msfs2024"], required=True)
p.add_argument("--month", type=int, choices=range(1, 13))
p.add_argument("--residual", choices=["Deck", "Canopy", "Verge"], nargs="+", default=[])
p.add_argument("--confirmed-clear-of-defaults", action="store_true")
args = p.parse_args(sys.argv[sys.argv.index("--") + 1 :])
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=False)
roles = (
    sorted(set(args.residual))
    if args.month in (12, 1, 2) and args.confirmed_clear_of_defaults
    else []
)
bounds = []
for i in range(4):
    col = bpy.data.collections[f"{i + 1}0_LOD{i}"]
    col.hide_viewport = False
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action="DESELECT")
    for ob in col.objects:
        role = ob.name.split("_")[-2]
        lo, hi = [
            tuple(fn(v[j] for v in ob.bound_box) for j in range(3)) for fn in (min, max)
        ]
        bounds.append([i, role, lo, hi])
        if role == "Verge":
            assert lo[0] > -13.9 and hi[1] < -31 and lo[1] > -31.5 and hi[2] < 0.55
        elif role == "Deck":
            assert lo[0] > -16 and hi[1] < 11.89
            for face in ob.data.polygons:
                ys = [ob.data.vertices[k].co.y for k in face.vertices]
                assert min(ys) > 11 or max(ys) < 7.5
            assert lo[1] > 2.3 and lo[2] < 8.273 < hi[2]
        else:
            assert (
                role == "Canopy"
                and lo[1] > -20.45
                and hi[1] < -15
                and lo[2] < 3.901 < hi[2]
            )
        ob.select_set(role in roles)
    assert len(bpy.context.selected_objects) == len(roles)
    if roles:
        path = out / f"Trial_LOD{i}.gltf"
        bpy.ops.export_scene.gltf(
            filepath=str(path),
            export_format="GLTF_SEPARATE",
            use_selection=True,
            export_tangents=True,
        )
        assert (
            sorted(
                n["name"].split("_")[-2] for n in json.loads(path.read_text())["nodes"]
            )
            == roles
        )
(out / "selection.json").write_text(
    json.dumps(
        dict(
            sim=args.sim,
            month=args.month,
            roles=roles,
            source_bounds=bounds,
            install=False,
        ),
        indent=2,
    )
)
