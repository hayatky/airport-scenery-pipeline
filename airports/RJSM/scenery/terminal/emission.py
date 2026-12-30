"""Only the stored emissive image and base alpha reach the camera. No lights, world or bounce light."""

import sys
from pathlib import Path

import bpy

for material in bpy.data.materials:
    if not material.name.startswith("M_RJSM_Terminal_"):
        continue
    nodes = material.node_tree.nodes
    link = material.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    em = nodes.new("ShaderNodeEmission")
    link(bs.inputs["Emission Color"].links[0].from_socket, em.inputs[0])
    shader = em.outputs[0]
    if material.name.endswith("_Glass"):
        clear = nodes.new("ShaderNodeBsdfTransparent")
        mix = nodes.new("ShaderNodeMixShader")
        link(bs.inputs["Alpha"].links[0].from_socket, mix.inputs[0])
        link(clear.outputs[0], mix.inputs[1])
        link(shader, mix.inputs[2])
        shader = mix.outputs[0]
    link(shader, nodes.get("Material Output").inputs[0])
assert all(view.endswith("-raw") for view in sys.argv[sys.argv.index("--") + 1 :])
diagnostic_prefix = "map-"
exec(compile(Path(__file__).with_name("views.py").read_text(), "views.py", "exec"))
