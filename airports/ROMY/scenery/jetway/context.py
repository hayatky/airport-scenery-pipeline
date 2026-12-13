# SPDX-License-Identifier: GPL-3.0-or-later
"""Render the Phase 3C instances alongside the existing clean sources in memory."""

import json
from math import radians
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT.parent / "work"


def read(asset, name):
    return json.loads((ROOT / asset / f"{name}.json").read_text())


def load(asset):
    path = WORK / asset / (read(asset, "manifest")["asset"] + ".blend")
    with bpy.data.libraries.load(str(path)) as (_src, dst):
        dst.collections = ["10_LOD0"]
    return dst.collections[0]


def place(collection, offset, angle=0):
    obj = bpy.data.objects.new(collection.name, None)
    obj.instance_type = "COLLECTION"
    obj.instance_collection = collection
    obj.location = offset
    obj.rotation_euler.z = radians(-angle)
    bpy.context.scene.collection.objects.link(obj)


def render(asset, neighbor, eye, target, scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 6
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.color = (0.48, 0.64, 0.84)
    place(load(neighbor), (0, 0, 0))
    model = load(asset)
    datum = read(neighbor, "manifest")["placement"]
    config = read(asset, "manifest")
    # Invert the tower tangent plane using the same curvature radii.
    from math import cos, sin, sqrt

    phi = radians(read("tower", "manifest")["placement"]["lat"])
    f = 1 / 298.257223563
    e2 = f * (2 - f)
    q = 1 - e2 * sin(phi) ** 2
    n = 6378137 / sqrt(q)
    m = n * (1 - e2) / q
    h = radians(datum["heading"])
    for p in config.get("instances", [config["placement"]]):
        east = radians(p["lon"] - datum["lon"]) * n * cos(phi)
        north = radians(p["lat"] - datum["lat"]) * m
        offset = (east * cos(h) - north * sin(h), east * sin(h) + north * cos(h), 0)
        place(model, offset, p["heading"] - datum["heading"])
    bpy.ops.object.camera_add(location=eye)
    cam = scene.camera = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = scale
    cam.rotation_euler = (
        (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    bpy.ops.object.light_add(type="SUN")
    sun = bpy.context.object
    sun.rotation_euler = (
        Vector((0.5, -0.7 if asset == "jetway" else 0.7, -0.92))
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    sun.data.energy = 3.1
    bpy.ops.mesh.primitive_plane_add(size=600)
    scene.render.filepath = str(WORK / asset / "context.png")
    bpy.ops.render.render(write_still=True)


render("jetway", "terminal", (22, 159, 104), (0, 19, 4), 171)
render("annex", "tower", (49, -79, 39), (0, -8, 14), 86)
