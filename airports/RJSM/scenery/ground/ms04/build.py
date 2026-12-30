"""Blender: add only the selected new projected mesh to prepared inputs."""

import json
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from airports.RJSM.scenery.ground.verify import check_model

root = Path(sys.argv[-1]).resolve()
for key in ["p1", "p2", "access"]:
    folder = root / key / "msfs"
    row = json.loads((folder / "projected.json").read_text())[
        0 if key == "access" else -1
    ]
    tris = json.loads((folder.parent / "triangles.json").read_text())
    dest = folder / "projected" / (row["name"] + ".glb")
    assert not dest.exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coords = {}
    faces = [
        tuple(coords.setdefault(tuple(v), len(coords)) for v in tri) for tri in tris
    ]
    mesh = bpy.data.meshes.new(row["name"])
    mesh.from_pydata([(x, y, 0) for x, y, u, v in coords], [], faces)
    mesh.update()
    assert not mesh.validate() and all(
        p.area > 1e-6 and p.normal.z > 0.999 for p in mesh.polygons
    )
    uv = mesh.uv_layers.new(name="UVMap")
    data = list(coords)
    for loop in mesh.loops:
        uv.data[loop.index].uv = data[loop.vertex_index][2:]
    ob = bpy.data.objects.new(row["name"], mesh)
    bpy.context.scene.collection.objects.link(ob)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    mat = bpy.data.materials.new(row["asset"])
    mat.use_nodes = True
    mesh.materials.append(mat)
    bs = mat.node_tree.nodes.get("Principled BSDF")
    for suffix in ["ALBD", "NORM", "COMP"]:
        prefix = "_".join(row["asset"].split("_")[:2]) + "_" + row["material"]
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(
            str(folder / "maps" / f"{prefix}_{suffix}.png")
        )
        links = mat.node_tree.links
        if suffix == "ALBD":
            links.new(node.outputs[0], bs.inputs["Base Color"])
        else:
            node.image.colorspace_settings.name = "Non-Color"
            if suffix == "NORM":
                tmp = mat.node_tree.nodes.new("ShaderNodeNormalMap")
                links.new(node.outputs[0], tmp.inputs[1])
                links.new(tmp.outputs[0], bs.inputs["Normal"])
            else:
                tmp = mat.node_tree.nodes.new("ShaderNodeSeparateColor")
                links.new(node.outputs[0], tmp.inputs[0])
                links.new(tmp.outputs[1], bs.inputs["Roughness"])
                links.new(tmp.outputs[2], bs.inputs["Metallic"])
    bpy.ops.export_scene.gltf(
        filepath=str(dest),
        export_format="GLB",
        use_selection=True,
        export_tangents=True,
    )
    assert check_model(dest, len(tris)) == (row["triangles"], row["vertices"])
