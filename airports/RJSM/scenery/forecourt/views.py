# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the stop with terminal u, F02, A01 and annexes C."""

import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ground"))
import bpy
from mathutils import Vector
from rjsm_inputs import WORK, terminal

args = sys.argv[sys.argv.index("--") + 1 :]
dest = Path(args[0]).resolve()
root = WORK / "access/e"
data = json.loads((root / "mesh.json").read_text())
site = data["site"]
survey = site["survey"]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
materials = {}
flat = bpy.data.collections.new("Ground")
scene.collection.children.link(flat)


def material(key):
    if key in materials:
        return materials[key]
    mat = materials[key] = bpy.data.materials.new("RJSM_" + key)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bs = nodes.get("Principled BSDF")
    for i, role in enumerate(("BaseColor", "Roughness", "Normal")):
        tex = nodes.new("ShaderNodeTexImage")
        tex.location = (-820, 400 - i * 320)
        path = root / "textures" / f"{key}_{role}.png"
        tex.image = bpy.data.images.load(str(path))
        if i:
            tex.image.colorspace_settings.name = "Non-Color"
        socket = tex.outputs[0]
        if i == 2:
            normal = nodes.new("ShaderNodeNormalMap")
            normal.location = (-470, -220)
            mat.node_tree.links.new(socket, normal.inputs["Color"])
            socket = normal.outputs[0]
        mat.node_tree.links.new(
            socket, bs.inputs[("Base Color", "Roughness", "Normal")[i]]
        )
    return mat


def height(x, y):
    def at(v, axis):
        a = survey[axis]
        j = next((i for i in range(1, len(a)) if v <= a[i]), len(a) - 1)
        return j - 1, max(0, min(1, (v - a[j - 1]) / (a[j] - a[j - 1])))

    i, u = at(x, "x")
    j, v = at(y, "y")
    h = survey["heights"]
    p, q = h[j][i : i + 2]
    r, s = h[j + 1][i : i + 2]
    return p + (q - p) * u + (r - p) * v + (p + s - r - q) * min(u, v) - 28.5


def obj(key, batch):
    mesh = bpy.data.meshes.new(key)
    verts = {}
    faces = []
    for tri in batch["triangles"]:
        faces.append(tuple(verts.setdefault((x, y, 0.0), len(verts)) for x, y in tri))
    mesh.from_pydata(list(verts), [], faces)
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        x, y, _ = mesh.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (x / batch["tile_m"], y / batch["tile_m"])
    mesh.materials.append(material(batch["material"]))
    item = bpy.data.objects.new(key, mesh)
    layer = batch["layer"]
    if layer not in flat.children:
        flat.children.link(bpy.data.collections.new(layer))
    flat.children[layer].objects.link(item)
    item["priority"] = batch["priority"]
    item["layer"] = batch["layer"]
    return item


ground = WORK / "ground/f"
annex = WORK / "annexes/c"
office = Path(__file__).resolve().parents[1] / "annexes"
spec = json.loads((office / "dimensions.json").read_text())
heights = json.loads((office / "elevations.json").read_text())
bpy.ops.wm.open_mainfile(filepath=str(ground / "projection.blend"))
scene = bpy.context.scene
flat = bpy.data.collections["Ground"]
materials.clear()
with bpy.data.libraries.load(str(root / "projection.blend"), link=True) as (_, loaded):
    loaded.objects = ["P2Portal_LOD0"]

# Sampled outer slope and level mock pads are for reviewing road continuity only.
for j, y in enumerate(survey["y"]):
    for i, x in enumerate(survey["x"]):
        if -60 <= x <= 36 and -24 <= y <= 32:
            survey["heights"][j][i] = 28.5
        if x in (68, 100, 137) and -15 <= y <= 18:
            survey["heights"][j][i] = 28.4
        if x == -208 and -15 <= y <= 32:
            survey["heights"][j][i] = 29.4
        if x == -155 and y >= 0:
            survey["heights"][j][i] = 28.9
qa = json.loads((root / "qa_mesh.json").read_text())
fdata = json.loads((ground / "mesh.json").read_text())["batches"]
for ob in list(flat.all_objects):
    ob.hide_render = True
for key, tris in qa.items():
    batch = data["batches"].get(key) or fdata[key]
    mat = batch["material"]
    if mat not in materials and "RJSM_" + mat in bpy.data.materials:
        materials[mat] = bpy.data.materials["RJSM_" + mat]
    item = obj(key + "Review", dict(batch, triangles=tris))
    for v in item.data.vertices:
        x, y, _ = v.co
        z = height(x, y) + batch["priority"] * 0.002
        if batch["layer"] in ("Walk", "Verge"):
            z += 0.13
        v.co.z = z
panels = json.loads((ground / "furniture.json").read_text()) + json.loads(
    (root / "furniture.json").read_text()
)


def link(path, x, y, z):
    with bpy.data.libraries.load(str(path), link=True) as (_, loaded):
        loaded.collections = ["10_LOD0"]
    obj = bpy.data.objects.new(path.stem, None)
    obj.instance_type = "COLLECTION"
    obj.instance_collection = loaded.collections[0]
    obj.location = (x, y, z)
    scene.collection.objects.link(obj)
    return obj


link(terminal("u"), 0, 0, 0)
for name, (x, y, _w, _d, _h) in spec.items():
    link(annex / name / f"RJSM_{name}.blend", x, y, heights[name][0] - 28.5)

for panel in panels:
    name = panel["asset"]
    original = bpy.data.objects.get(name + "_LOD0") or bpy.data.objects[name]
    inst = original.copy()
    scene.collection.objects.link(inst)
    inst.hide_render = False
    inst.hide_set(False)
    inst.location = (panel["x"], panel["y"], height(panel["x"], panel["y"]))
    inst.rotation_euler.z = math.radians(5 - panel["local_y_true_deg"])


def surface(label, mat, xs, ys, bias):
    verts = [(x, y, height(x, y) + bias) for y in ys for x in xs]
    faces = []
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a = j * len(xs) + i
            faces.extend(
                [(a, a + 1, a + 1 + len(xs)), (a, a + 1 + len(xs), a + len(xs))]
            )
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(verts, [], faces)
    uv = mesh.uv_layers.new()
    for loop in mesh.loops:
        x, y, _z = verts[loop.vertex_index]
        uv.data[loop.index].uv = (x / 8, y / 8)
    mesh.materials.append(bpy.data.materials["RJSM_" + mat])
    scene.collection.objects.link(bpy.data.objects.new(label, mesh))


surface(
    "ReviewGrass", "grass", [-650, *survey["x"], 650], [-650, *survey["y"], 650], -0.009
)
surface("ReviewApron", "slabs", [-96, -60, -20, 0, 36, 68, 96], [31, 32, 180], 0.001)
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_percentage = 100
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.world = bpy.data.worlds.new("Overcast")
scene.world.use_nodes = True
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.angle = 0.13
sun.rotation_euler = Vector((0.5, -0.77, -1)).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object

shots = []
for night in ("", "-night"):
    for label, x, y, z, aim, lens in [
        ("queue", 33.77, -19.12, 1.66, (40, -19.92, 1.53), 28),
        ("post", 35.75, -19.77, 1.53, (38, -20.27, 1.51), 34),
        ("road", 52, -29, 2.20, (32, -18.8, 1.93), 28),
        ("wide", 36, -68, 13, (19, -16, 2.5), 30),
    ]:
        shots.append((label + night, (x, y, z + height(x, y)), aim, lens))
fixtures = []
for x in (82, 92, 102, 113, 122, 132):
    for side in (-1, 1):
        bpy.ops.object.light_add(type="AREA", location=(x, 0.8 + side * 7.2, 4.52))
        lamp = bpy.context.object
        lamp.data.size = 1.25
        lamp.data.color = (1, 0.83, 0.61)
        fixtures.append(lamp)
for panel in panels:
    if panel["asset"] == "Lamp":
        bpy.ops.object.light_add(
            type="AREA",
            location=(
                panel["x"],
                panel["y"] + 1.18,
                7.3 + height(panel["x"], panel["y"]),
            ),
        )
        lamp = bpy.context.object
        lamp.data.size = 1.1
        lamp.data.color = (1, 0.81, 0.6)
        fixtures.append(lamp)
assets = []
for name, (x, y, *_) in json.loads(
    Path(__file__).with_name("dimensions.json").read_text()
).items():
    assets.append(link(dest / name / f"RJSM_{name}.blend", x, y, height(x, y)))
for x in [34.98 + i * 3.16 for i in range(5)]:
    bpy.ops.object.light_add(type="AREA", location=(x, -19.62, 2.878))
    light = bpy.context.object
    light.data.size = 1.27
    light.data.color = (1, 0.93, 0.82)
    fixtures.append(light)
for name, eye, aim, lens in shots:
    night = name.endswith("night")
    for lamp in fixtures:
        lamp.data.energy = (950 if lamp.data.size < 1.2 else 55) if night else 0
    cam.location = eye
    cam.data.lens = lens
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
        (0.04, 0.06, 0.12, 1) if night else (0.77, 0.85, 1, 1)
    )
    sun.data.energy = 0.05 if night else 2
    for off in [True, False] if name.startswith("wide") else [False]:
        for item in assets:
            item.hide_render = off
        scene.render.filepath = str(dest / (name + ("-before" if off else "") + ".png"))
        bpy.ops.render.render(write_still=True)
