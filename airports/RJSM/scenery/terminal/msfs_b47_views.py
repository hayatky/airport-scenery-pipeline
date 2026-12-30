"""Temporary obstruction and luminous witness marks for matched Cycles views."""

import sys
from pathlib import Path

import bpy

root = Path(sys.argv.pop(sys.argv.index("--") + 1))
root.mkdir()


def marker(pos, dims, color, power):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    ob = bpy.context.object
    ob.dimensions = dims
    mat = bpy.data.materials.new("QA only")
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = color
    bs.inputs["Emission Color"].default_value = color
    bs.inputs["Emission Strength"].default_value = power
    ob.data.materials.append(mat)
    for col in list(ob.users_collection):
        col.objects.unlink(ob)
    bpy.context.scene.collection.objects.link(ob)


if "witness" in root.name:
    for y in [11.54, 11.72, 11.9, 12.08]:
        marker((19.798, y, 5.85), (0.14, 0.15, 2.54), (0.85, 0.07, 0.015, 1), 1.0)
    for x in [20.16, 23.40]:
        marker((x, 14.909, 4.21), (0.01, 0.13, 0.53), (0.85, 0.07, 0.015, 1), 1.0)
p = Path(__file__).with_name("views.py")
exec(
    compile(
        p.read_text()
        .replace("root = Path(bpy.data.filepath).parent", "")
        .replace(
            "views = {",
            """views = {
"reception":((13.579,11.388,6.297),(19.579,10.85,4.572),22.81),
"near":((17.229,12.388,6.417),(23.229,11.85,4.692),22.81),
"oblique":((19.07,13.04,6.39),(19.32,10.5,5.72),22.81),
"west":((18.45,16.66,4.85),(19.98,15.06,4.21),41),
"east":((25.04,16.66,4.85),(23.58,15.06,4.21),41),
""",
        ),
        str(p),
        "exec",
    )
)
