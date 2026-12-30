"""Create temporary diagnostic materials. Load before views.py, never save."""

import json
import sys
from itertools import pairwise
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(bpy.data.filepath).parent
collection = bpy.data.collections["10_LOD0"]


def bounds(prefix):
    pts = [
        (ob.matrix_world @ Vector(p)).y
        for ob in collection.objects
        if ob.name.startswith("RJSM_Terminal_" + prefix)
        for p in ob.bound_box
    ]
    return min(pts), max(pts)


ranges = {key: bounds(key) for key in ("Letters", "PlantRoom", "LinkSlab")}
assert ranges["PlantRoom"][1] < ranges["Letters"][1]
assert abs(ranges["PlantRoom"][1] - ranges["Letters"][0]) < 0.035
assert all(abs(a - b) < 1e-4 for a, b in zip(ranges["LinkSlab"], (15, 45), strict=True))
scene = bpy.context.scene
# Route through opening around gate desk. Check a 1.2 m wide passenger.
path = [(22, 44.98), (22, 13.72), (17.46, 13.72), (17.46, 10.63), (6, 10.63)]
deps = bpy.context.evaluated_depsgraph_get()
for a, b in pairwise(path):
    for shift in (-0.60, 0, 0.60):
        for z in (4.58, 5.36, 6.35):
            u = Vector((*a, z))
            v = Vector((*b, z))
            delta = v - u
            start = u + Vector((-delta.y, delta.x, 0)).normalized() * shift
            hit, _, _, _, ob, _ = scene.ray_cast(
                deps, start, delta.normalized(), distance=delta.length
            )
            assert not hit, (a, b, shift, z, ob.name)
(root / "clearance.json").write_text(
    json.dumps(dict(y_bounds=ranges, walk_xy=path), indent=2)
)
mode = sys.argv[sys.argv.index("--") + 1]
sys.argv.remove(mode)
mat = bpy.data.materials.new(mode)
mat.use_nodes = True
nodes = mat.node_tree.nodes
link = mat.node_tree.links.new
out = nodes.get("Material Output")
em = nodes.new("ShaderNodeEmission")
link(em.outputs[0], out.inputs[0])
if mode == "checker":
    test = nodes.new("ShaderNodeTexChecker")
    test.inputs["Scale"].default_value = 96
    uv = nodes.new("ShaderNodeTexCoord")
    link(uv.outputs["UV"], test.inputs[0])
    link(test.outputs[0], em.inputs[0])
else:
    mix = nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = (0.025, 0.12, 0.82, 1)
    mix.inputs[2].default_value = (1, 0.01, 0.01, 1)
    if mode == "faces":
        test = nodes.new("ShaderNodeNewGeometry")
        link(test.outputs["Backfacing"], mix.inputs[0])
    else:
        test = nodes.new("ShaderNodeWireframe")
        test.use_pixel_size = True
        test.inputs[0].default_value = 0.79
        mix.inputs[1].default_value = (0.76, 0.76, 0.78, 1)
        mix.inputs[2].default_value = (0.01, 0.01, 0.01, 1)
        link(test.outputs[0], mix.inputs[0])
    link(mix.outputs[0], em.inputs[0])
for obj in collection.objects:
    if "Glass" in obj.name or "LobbyEntrance" in obj.name:
        obj.hide_render = True
    obj.data.materials[0] = mat
diagnostic_prefix = mode + "-"
exec(compile(Path(__file__).with_name("views.py").read_text(), "views.py", "exec"))
