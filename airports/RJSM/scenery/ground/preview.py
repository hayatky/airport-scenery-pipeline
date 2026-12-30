# SPDX-License-Identifier: GPL-3.0-or-later
"""Produce XY projected sources and render a separate, terrain-sampled QA scene."""

import itertools
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from streetscape import build_kit

args = sys.argv[sys.argv.index("--") + 1 :]
root = Path(args[0]).resolve()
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


out = root / "projected"
out.mkdir()
for key, batch in data["batches"].items():
    item = obj(key, batch)
    item.select_set(True)
    bpy.context.view_layer.objects.active = item
    bpy.ops.export_scene.gltf(
        filepath=str(out / f"{key}.glb"),
        export_format="GLB",
        use_selection=True,
        export_tangents=True,
        export_extras=True,
    )
    item.select_set(False)


def railing():
    verts = []
    faces = []
    uv_faces = []

    def tube(start, end, radius):
        a, b = Vector(start), Vector(end)
        direction = (b - a).normalized()
        normal = Vector((0, 1, 0))
        up = direction.cross(normal)
        base = len(verts)
        sides = 8
        for point in (a, b):
            for i in range(sides):
                angle = i * math.tau / sides
                verts.append(
                    point + radius * (normal * math.cos(angle) + up * math.sin(angle))
                )
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((base + i, base + j, base + sides + j, base + sides + i))
            uv_faces.append(
                [
                    (i / 8, 0),
                    ((i + 1) / 8, 0),
                    ((i + 1) / 8, (b - a).length),
                    (i / 8, (b - a).length),
                ]
            )
        for level in (0, 1):
            ring = list(range(sides))
            if level == 0:
                ring.reverse()
            for i in range(1, sides - 1):
                tri = [ring[0], ring[i], ring[i + 1]]
                faces.append(tuple(base + level * sides + k for k in tri))
                uv_faces.append(
                    [
                        (
                            0.5 + 0.2 * math.cos(k * math.tau / sides),
                            0.5 + 0.2 * math.sin(k * math.tau / sides),
                        )
                        for k in tri
                    ]
                )

    for x in (-0.975, 0.975):
        tube((x, 0, -0.15), (x, 0, 0.95), 0.031)
    for z in (0.38, 0.91):
        tube((-1, 0, z), (1, 0, z), 0.023)
    for direction in (-1, 1):
        points = [
            (
                -0.97 + 1.94 * i / 20,
                0,
                0.645 + 0.247 * direction * math.cos(i * math.pi / 10),
            )
            for i in range(21)
        ]
        for start, end in itertools.pairwise(points):
            tube(start, end, 0.013)
    mesh = bpy.data.meshes.new("WaveRail")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    layer = mesh.uv_layers.new(name="UVMap")
    for face, coords in zip(mesh.polygons, uv_faces, strict=True):
        for k, uv in zip(face.loop_indices, coords, strict=True):
            layer.data[k].uv = uv
    mesh.materials.append(material("white"))
    rail = bpy.data.objects.new("WaveRail", mesh)
    scene.collection.children.link(bpy.data.collections.new("Furniture"))
    bpy.data.collections["Furniture"].objects.link(rail)
    rail.select_set(True)
    bpy.context.view_layer.objects.active = rail
    bpy.ops.export_scene.gltf(
        filepath=str(root / "WaveRail.glb"),
        export_format="GLB",
        use_selection=True,
        export_tangents=True,
    )
    rail.select_set(False)
    rail.hide_render = True
    return rail


def kerb():
    bpy.ops.mesh.primitive_cube_add(size=1)
    block = bpy.context.object
    block.name = "KerbBlock"
    block.dimensions = (0.996, 0.22, site["curb_height_m"] + 0.12)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for v in block.data.vertices:
        v.co.z += (site["curb_height_m"] - 0.12) / 2
    block.data.materials.append(material("curb"))
    block.data.uv_layers.active.name = "UVMap"
    for poly in block.data.polygons:
        axis = max(range(3), key=lambda i: abs(poly.normal[i]))
        for loop in poly.loop_indices:
            co = block.data.vertices[block.data.loops[loop].vertex_index].co
            block.data.uv_layers.active.data[loop].uv = (
                co[1 if axis == 0 else 0] + 0.5,
                co[1 if axis == 2 else 2] + 0.5,
            )
    bevel = block.modifiers.new("Arris", "BEVEL")
    bevel.width = 0.011
    bevel.segments = 1
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    for col in list(block.users_collection):
        col.objects.unlink(block)
    bpy.data.collections["Furniture"].objects.link(block)
    bpy.ops.export_scene.gltf(
        filepath=str(root / "KerbBlock.glb"),
        export_format="GLB",
        use_selection=True,
        export_tangents=True,
    )
    block.select_set(False)
    block.hide_render = True
    return block


rail = railing()
block = kerb()
models = build_kit(root, material("Street"), {"WaveRail": rail, "KerbBlock": block})
for image in bpy.data.images:
    if image.source == "FILE":
        image.filepath = "//textures/" + Path(image.filepath).name
bpy.ops.wm.save_as_mainfile(
    filepath=str(root / "projection.blend"), relative_remap=False
)
if "--models-only" in sys.argv:
    sys.exit(0)
# Blend the sampled carriageway into the terminal datum only in this preview.
for y in (-15, -24):
    survey["heights"][survey["y"].index(y)][1:] = [28.5] * 3
fixtures = []
for panel in json.loads((root / "furniture.json").read_text()):
    x, y = panel["x"], panel["y"]
    inst = models[panel["asset"]].copy()
    scene.collection.objects.link(inst)
    inst.hide_render = False
    inst.hide_set(False)
    if panel["asset"] == "Lamp":
        fixtures.append((x, y + 1.18, height(x, y) + 7.33, 1100))
    if panel["asset"] == "ParkingSign":
        inst.rotation_euler.z = -1.570796
    inst.location = (x, y, height(x, y))
    if panel["asset"] in ("Lamp", "ParkingSign", "Tree", "Ramp"):
        continue
    inst.rotation_euler.y = -math.atan2(height(x + 1, y) - height(x - 1, y), 2)
for item in list(flat.all_objects):
    layer = item["layer"]
    if layer == "Kerb":
        item.hide_render = True
    for v in item.data.vertices:
        x, y, _ = v.co
        z = height(x, y) + item["priority"] * 0.003
        if layer in ("Walk", "Verge", "Kerb"):
            z += site["curb_height_m"] * min(
                1,
                max(
                    0,
                    (min(abs(x - k) for k in site["crossings_x_m"].values()) - 2)
                    / 1.25,
                ),
            )
        if layer.startswith("Cross"):
            if y >= -20.8:
                z = 0.117
            elif y >= -21.96:
                z = 0.010 + 0.122 * max(0, min(1, (y + 21.95) / 1.086))
            elif item.name.endswith(("tactile", "guide")):
                z += 0.002
        v.co.z = z
    if layer in ("Kerb", "Walk", "Verge"):
        mod = item.modifiers.new("Preview riser", "SOLIDIFY")
        mod.thickness = 0.18
        bevel = item.modifiers.new("Preview arris", "BEVEL")
        bevel.width = 0.012
        bevel.segments = 2

for item in flat.all_objects:
    if item["layer"] in ("Bays", "CrossArrival", "CrossDeparture", "Stop2") and any(
        v.co.z < height(v.co.x, v.co.y) + 0.004 for v in item.data.vertices
    ):
        raise ValueError(f"Undraped preview: {item.name}")

# Fill spaces outside the authored overlays; never saved or exported.
xs = [-450, -160, *survey["x"], 90, 450]
ys = [-380, *survey["y"], 230, 450]
verts = [(x, y, height(x, y) - 0.006) for y in ys for x in xs]
faces = []
for j in range(len(ys) - 1):
    for i in range(len(xs) - 1):
        a = j * len(xs) + i
        b = a + len(xs)
        faces.extend([(a, a + 1, b + 1), (a, b + 1, b)])
mesh = bpy.data.meshes.new("QA terrain")
mesh.from_pydata(verts, [], faces)
uv = mesh.uv_layers.new()
for loop in mesh.loops:
    x, y, z = verts[loop.vertex_index]
    uv.data[loop.index].uv = (x / 7, y / 7)
mesh.materials.append(material("grass"))
scene.collection.objects.link(bpy.data.objects.new("QA terrain", mesh))
if len(args) > 1:
    with bpy.data.libraries.load(str(Path(args[1]).resolve()), link=True) as (src, dst):
        dst.collections = ["10_LOD0"]
    scene.collection.children.link(dst.collections[0])
    bpy.context.view_layer.update()
    terminal = dst.collections[0].all_objects
    feet = next(ob for ob in terminal if "_ColumnFoot_" in ob.name)
    walk = next(ob for ob in terminal if "_Walk_" in ob.name)
    edge = next(ob for ob in terminal if "_WalkEdge_" in ob.name)
    foot_x = [(feet.matrix_world @ v.co).x for v in feet.data.vertices]
    bounds = {}
    for ob in flat.all_objects:
        if not ob.name.endswith(("guide", "tactile")):
            continue
        pts = [v.co for v in ob.data.vertices if v.co.y > -21]
        if pts:
            xmin, xmax = min(v.x for v in pts), max(v.x for v in pts)
            clearance = min(max(xmin - x, x - xmax, 0) for x in foot_x)
            if clearance < 0.2:
                raise ValueError(ob.name)
            bounds[ob.name] = round(clearance, 3)
    bounds["walk_z"] = max((walk.matrix_world @ v.co).z for v in walk.data.vertices)
    bounds["edge_z"] = max((edge.matrix_world @ v.co).z for v in edge.data.vertices)
    bounds["ramp_top_z"] = max(v.co.z for v in models["Ramp"].data.vertices)
    bounds["ramp_seam_m"] = abs(bounds["edge_z"] - bounds["ramp_top_z"])
    if bounds["ramp_seam_m"] > 0.001:
        raise ValueError(bounds)
    (root / "interface.json").write_text(json.dumps(bounds, indent=2))
    fixtures.extend((x, -18.6, 2.77, 38) for x in range(-30, 31, 3))

scene.render.engine = "CYCLES"
scene.cycles.samples = 5
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.render.resolution_percentage = 100
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.world = bpy.data.worlds.new("Overcast")
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
    0.71,
    0.82,
    1,
    1,
)
bpy.ops.object.light_add(type="SUN", location=(0, 0, 70))
sun = bpy.context.object
sun.data.energy = 2.25
sun.data.angle = 0.095
sun.rotation_euler = Vector((0.6, -0.55, -1)).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
for name, eye, aim, lens in [
    ("cockpit", (6, 76, 4.65), (6, 51, 1.55), 26),
    ("curb", (-23, -18.75, 1.92), (-10, -26, 0.4), 25),
    ("west", (-143, -56, 1.92), (-131, -47, 1.55), 34),
    ("walk", (-29, -17.9, 1.75), (-15, -20, 1.3), 24),
    ("stand2", (1, 22, 9), (6, 56, 0), 32),
    ("overview", (0, 48, 340), (0, 48, 0), 24),
    ("departure", (-16.65, -16, 1.74), (-16.65, -23, 0), 21),
    ("arrival", (10, -19, 1.85), (16, -33, 0.8), 28),
    ("p1", (-52, -58, 128), (-52, -58, 0), 22),
]:
    cam.location = eye
    cam.data.lens = lens
    cam.rotation_euler = (Vector(aim) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    for dusk in (
        [False, True] if name in ("curb", "walk", "departure", "arrival") else [False]
    ):
        lights = []
        if dusk:
            for x, y, z, power in fixtures:
                light = bpy.data.lights.new("QA spill", "AREA")
                light.energy = power
                light.color = (1, 0.79, 0.54)
                light.size = 0.83
                lamp = bpy.data.objects.new("QA spill", light)
                lamp.location = (x, y, z)
                scene.collection.objects.link(lamp)
                lights.append(lamp)
        scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
            (0.045, 0.081, 0.17, 1) if dusk else (0.71, 0.82, 1, 1)
        )
        sun.data.energy = 0.07 if dusk else 2.25
        materials["Street"].node_tree.nodes.get("Principled BSDF").inputs[
            "Emission Strength"
        ].default_value = 6 if dusk else 0
        scene.render.filepath = str(root / (name + ("-dusk" if dusk else "") + ".png"))
        bpy.ops.render.render(write_still=True)
        for lamp in lights:
            bpy.data.objects.remove(lamp, do_unlink=True)
