# SPDX-License-Identifier: GPL-3.0-or-later
"""Save flat geometry only. Render additive detail with synthetic ground and markings."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ground"))
import bpy
from mathutils import Vector
from rjsm_inputs import WORK, terminal

root = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
home = Path(__file__).resolve().parents[2]
rows = json.loads((root / "layers.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
collection = bpy.data.collections.new("Ground")
scene.collection.children.link(collection)


def material(name):
    mat = bpy.data.materials.new("M_AP01_" + name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    ns = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = ns.get("Principled BSDF")
    for i, role in enumerate(["BaseColor", "Roughness", "Normal"]):
        tex = ns.new("ShaderNodeTexImage")
        tex.location = (-700, 250 - 260 * i)
        tex.image = bpy.data.images.load(str(root / "textures" / f"{name}_{role}.png"))
        socket = tex.outputs[0]
        if i:
            tex.image.colorspace_settings.name = "Non-Color"
        else:
            link(tex.outputs["Alpha"], bs.inputs["Alpha"])
        if i == 2:
            n = ns.new("ShaderNodeNormalMap")
            n.location = (-390, -250)
            link(socket, n.inputs["Color"])
            socket = n.outputs[0]
        link(socket, bs.inputs[("Base Color", "Roughness", "Normal")[i]])
    return mat


def patch(name, xy, uv, mat, col, z=0):
    m = bpy.data.meshes.new(name)
    m.from_pydata([(x, y, z) for x, y in xy], [], [(0, 1, 2), (0, 2, 3)])
    m.update()
    u = m.uv_layers.new(name="UVMap")
    for loop in m.loops:
        u.data[loop.index].uv = uv[loop.vertex_index]
    m.materials.append(mat)
    ob = bpy.data.objects.new(name, m)
    col.objects.link(ob)
    return ob


(root / "projected").mkdir()
items = []
for row in rows:
    name = row["name"]
    c = bpy.data.collections.new(name)
    collection.children.link(c)
    ob = patch(name, row["xy"], [(0, 0), (1, 0), (1, 1), (0, 1)], material(name), c)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(
        filepath=str(root / "projected" / f"{name}.glb"),
        export_format="GLB",
        use_selection=True,
        export_tangents=True,
    )
    ob.select_set(False)
    items.append(ob)
for image in bpy.data.images:
    if image.source == "FILE":
        image.filepath = "//textures/" + Path(image.filepath).name
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / "projection.blend"), relative_remap=False
)
if "--models-only" in sys.argv:
    sys.exit(0)
for i, item in enumerate(items):
    item.location.z = 0.002 + 0.00045 * i
    item.visible_shadow = False
with bpy.data.libraries.load(str(WORK / "ground/f/projection.blend"), link=True) as (
    _,
    loaded,
):
    loaded.materials = [
        "RJSM_" + s for s in ("slabs", "asphalt", "grass", "yellow", "black", "white")
    ]


def base(mat, x0, y0, x1, y1, pitch, z):
    xy = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    patch(
        "Review_" + mat,
        xy,
        [(x / pitch, y / pitch) for x, y in xy],
        bpy.data.materials["RJSM_" + mat],
        scene.collection,
        z,
    )


base("grass", -420, -330, 420, 270, 7, -0.025)
base("asphalt", -208, -15, 141, 39, 8, -0.01)
base("slabs", -99, 31, 95, 180, 20, 0)
for x in [-55, 6, 66]:
    base("black", x - 0.16, 54, x + 0.16, 132, 2, 0.007)
    base("yellow", x - 0.105, 54, x + 0.105, 132, 2, 0.008)


def building(file, x=0, y=0):
    with bpy.data.libraries.load(str(file), link=True) as (_, loaded):
        loaded.collections = ["10_LOD0"]
    item = bpy.data.objects.new(file.stem, None)
    item.instance_type = "COLLECTION"
    item.instance_collection = loaded.collections[0]
    item.location = (x, y, 0)
    scene.collection.objects.link(item)
    return item


terms = [building(terminal(k)) for k in ["s", "xp-s-shift"]]
for k, (x, y, *_) in json.loads(
    (home / "scenery/annexes/dimensions.json").read_text()
).items():
    building(WORK / f"annexes/c/{k}/RJSM_{k}.blend", x, y)
scene.render.engine = "CYCLES"
scene.cycles.samples = 5
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_percentage = 100
scene.render.resolution_x = 1280
scene.render.resolution_y = 700
scene.world = bpy.data.worlds.new("Review")
scene.world.use_nodes = True


def light(kind, loc, size):
    bpy.ops.object.light_add(type=kind, location=loc)
    ob = bpy.context.object
    ob.data.color = (1, 0.84, 0.68)
    if kind == "AREA":
        ob.data.size = size
    return ob


sun = light("SUN", (0, 0, 100), 0)
sun.data.angle = 0.23
sun.rotation_euler = Vector((0.46, -0.7, -0.9)).to_track_quat("-Z", "Y").to_euler()
floods = [light("AREA", (x, 38, 18), 8) for x in [-38, 39]]
for lamp in floods:
    lamp.rotation_euler = Vector((0, 0.75, -1)).to_track_quat("-Z", "Y").to_euler()
under = [light("AREA", (x, 20.8, 3.47), 2) for x in (-22, -13, -5, 3, 11, 17)]
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
for key, eye, target, lens in [
    ("cockpit", (6, 87, 4.9), (5, 26, 1.0), 28),
    ("joint", (-11, 56, 1.6), (-16, 47, 0.2), 27),
    ("west", (-47, 86, 3.3), (-58, 56, 0.6), 27),
    ("east", (78, 86, 3.7), (62, 61, 0.6), 26),
    ("service", (-63, 45, 1.7), (-46, 36, 0.27), 28),
    ("bridge", (1, 81, 4.8), (15, 39, 1.9), 25),
    ("above", (6, 140, 117), (0, 73, 0), 22),
    ("dusk", (1, 108, 5.1), (-1, 24, 2), 32),
    ("dusk-detail", (-11, 56, 1.6), (-16, 47, 0.2), 27),
]:
    dusk = key.startswith("dusk")
    terms[0].hide_render = key == "bridge"
    terms[1].hide_render = key != "bridge"
    cam.location = eye
    cam.rotation_euler = (
        (Vector(target) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = lens
    sun.data.energy = 0.12 if dusk else 2
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
        (0.065, 0.083, 0.16, 1) if dusk else (0.79, 0.85, 1, 1)
    )
    for lamp in floods:
        lamp.data.energy = 15500 if dusk else 0
    for lamp in under:
        lamp.data.energy = 85 if dusk else 0
    for enabled in (
        [False, True]
        if key in ("cockpit", "joint", "west", "dusk-detail", "above", "bridge")
        else [True]
    ):
        for ob in items:
            ob.hide_render = not enabled
        scene.render.filepath = str(
            root / (key + ("" if enabled else "-before") + ".png")
        )
        bpy.ops.render.render(write_still=True)
