"""Disposable Cycles review scene. No diagnostic nodes are saved."""

import shutil

import bpy
from mathutils import Vector


def render(folder, width, samples):
    folder.mkdir()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.transparent_max_bounces = 16
    scene.render.resolution_x = width
    scene.render.resolution_y = round(width * 0.625)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    cols = [bpy.data.collections[f"{i + 1}0_LOD{i}"] for i in range(4)]
    points = [Vector(p) for obj in cols[0].objects for p in obj.bound_box]
    low = Vector([min(axis) for axis in zip(*points, strict=True)])
    high = Vector([max(axis) for axis in zip(*points, strict=True)])
    center = (high + low) / 2
    span = (high - low).length
    bpy.ops.object.camera_add()
    camera = scene.camera = bpy.context.object
    camera.data.type = "ORTHO"
    camera.data.clip_end = span * 6

    def view(direction):
        camera.location = center + Vector(direction).normalized() * span * 2
        camera.rotation_euler = (
            (center - camera.location).to_track_quat("-Z", "Y").to_euler()
        )
        inverse = camera.rotation_euler.to_matrix().transposed()
        bounds = [inverse @ (p - center) for p in points]
        camera.data.ortho_scale = 2.25 * max(
            max(abs(p.x), abs(p.y) * 1.6) for p in bounds
        )

    bpy.ops.object.light_add(type="SUN", rotation=(0.83, -0.47, -0.16))
    sun = bpy.context.object.data
    sun.energy = 3.6
    sun.angle = 0.09
    scene.world = bpy.data.worlds.new("Review sky")
    if scene.world.node_tree is None:
        scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"].inputs[0]
    day = (0.52, 0.63, 0.78, 1)
    sky.default_value = day
    bpy.ops.mesh.primitive_plane_add(
        size=span * 10, location=(center.x, center.y, -0.002)
    )
    ground = bpy.context.object
    pavement = bpy.data.materials.new("Review ground")
    pavement.diffuse_color = (0.26, 0.28, 0.29, 1)
    ground.data.materials.append(pavement)

    def shot(name, lod=0):
        for i, col in enumerate(cols):
            col.hide_viewport = col.hide_render = i != lod
        scene.render.filepath = str(folder / f"{name}.png")
        if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
            raise RuntimeError(name)

    view((-0.45, 1, 0.32))
    shot("landside")
    view((0.46, -1, 0.44))
    shot("day")
    shutil.copyfile(folder / "day.png", folder / "lod0.png")
    for i in (1, 2, 3):
        shot(f"lod{i}", i)
    sky.default_value = (0.13, 0.15, 0.24, 1)
    sun.color = (1, 0.53, 0.28)
    sun.energy = 0.85
    shot("dusk")
    sky.default_value = (0.015, 0.024, 0.058, 1)
    sun.energy = 0.04
    shot("night")
    sun.energy = 3.6
    sun.color = (1, 1, 1)
    sky.default_value = day
    diagnostic = bpy.data.materials.new("Review only")
    if diagnostic.node_tree is None:
        diagnostic.use_nodes = True
    tree = diagnostic.node_tree
    base = tree.nodes["Principled BSDF"].inputs["Base Color"]
    checker = tree.nodes.new("ShaderNodeTexImage")
    checker.image = bpy.data.images.new("Grid", width=2048, height=2048)
    checker.image.generated_type = "COLOR_GRID"
    tree.links.new(checker.outputs[0], base)
    for obj in cols[0].objects:
        obj.data.materials[0] = diagnostic
    shot("checker")
    geometry = tree.nodes.new("ShaderNodeNewGeometry")
    wire = tree.nodes.new("ShaderNodeWireframe")
    wire.use_pixel_size = True
    wire.inputs["Size"].default_value = 0.8
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.inputs[1].default_value = (0.045, 0.2, 0.84, 1)
    mix.inputs[2].default_value = (1, 0.01, 0.005, 1)
    tree.links.new(geometry.outputs["Backfacing"], mix.inputs[0])
    edges = tree.nodes.new("ShaderNodeMixRGB")
    edges.inputs[2].default_value = (0.002, 0.002, 0.002, 1)
    tree.links.new(mix.outputs[0], edges.inputs[1])
    tree.links.new(wire.outputs[0], edges.inputs[0])
    tree.links.new(edges.outputs[0], base)
    shot("orientation")
