# SPDX-License-Identifier: GPL-3.0-or-later
"""Cycles projection from the architectural tile runs and reference finishes."""

import sys
from math import ceil, cos, pi, sin
from pathlib import Path
from random import Random
from runpy import run_path

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from maps import BAKE_SIZE

airport = Path(__file__).resolve().parents[2]
out = Path(sys.argv[-1]).resolve()
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.world = bpy.data.worlds.new("Bake")
scene.world.light_settings.distance = 0.24
finishes = ["render", "stone", "wood", "sea", "cement", "shell", "iv", "paving"]
with bpy.data.libraries.load(str(airport / "model/ROMY.blend")) as (_, data):
    data.materials = [
        *finishes,
        "aka",
        "burnished",
        "sienna",
        "terracotta",
        "shell lime",
    ]


def mesh(name, pts, faces, mat):
    m = bpy.data.meshes.new(name)
    m.from_pydata(pts, [], faces)
    m.materials.append(bpy.data.materials[mat])
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    o.select_set(True)
    return o


def rod(a, b, r, mat, n):
    # circular cross sections of the reference cover, bedding and overlap collars
    n = 32
    pts = [
        (p.x + r * cos(i * 2 * pi / n), p.y, p.z + r * sin(i * 2 * pi / n))
        for p in (a, b)
        for i in range(n)
    ]
    mesh(mat, pts, [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat)


def roof():
    def ignore(*args):
        pass

    rng = Random(14)
    arch = run_path(
        str(airport / "src/architecture.py"),
        dict(
            mat=ignore,
            V=V,
            face=ignore,
            hull=ignore,
            span=ignore,
            rod=rod,
            pick=rng.choice,
            ceil=ceil,
            pi=pi,
        ),
    )
    dx, dy = 0.247, 0.44
    arch["tiled"](
        (-dx, -dy, 0),
        (17 * dx, -dy, 0),
        (17 * dx, 11 * dy, 0),
        (-dx, 11 * dy, 0),
        "aka",
    )
    colors = [
        [rng.choice(["aka", "terracotta", "sienna", "burnished"]) for _ in range(10)]
        for _ in range(16)
    ]
    for i in range(-1, 18):
        for j in range(-1, 11):
            # Concave pan with a raised lip at the downhill overlap.
            pts = [
                (i * dx + t * dx / 16, j * dy + y, 0.038 * (t / 9) ** 2 + h)
                for y, h in [(0, 0.009), (0.015, 0.013), (dy + 0.01, -0.003)]
                for t in range(-9, 10)
            ]
            mesh(
                "Pan",
                pts,
                [(k, k + 1, k + 20, k + 19) for k in range(38) if k % 19 != 18],
                colors[i % 16][j % 10],
            )
    return 16 * dx, 10 * dy


def walls():
    for i, mat in enumerate(finishes):
        y = (7 - i) * 2
        if mat == "wood":
            tree = bpy.data.materials[mat].node_tree
            for n in list(tree.nodes):
                if n.type == "NEW_GEOMETRY":
                    pos = n.outputs["Position"]
                    targets = [link.to_socket for link in pos.links]
                    stretch = tree.nodes.new("ShaderNodeVectorMath")
                    stretch.operation = "MULTIPLY"
                    stretch.inputs[1].default_value = (0.18, 3.5, 1)
                    tree.links.new(pos, stretch.inputs[0])
                    for target in targets:
                        tree.links.new(stretch.outputs[0], target)
        mesh(
            mat,
            [(0, y, 0), (16, y, 0), (16, y + 2, 0), (0, y + 2, 0)],
            [(0, 1, 2, 3)],
            mat,
        )
        if mat in ("stone", "wood", "paving"):
            w, h = {"stone": (1, 0.5), "wood": (4, 0.2), "paving": (1, 1)}[mat]
            for j in range(round(2 / h)):
                for k in range(-1, int(16 / w)):
                    x = (k + 0.5 * (j % 2)) * w
                    bpy.ops.mesh.primitive_cube_add(
                        size=1, location=(x + w / 2, y + (j + 0.5) * h, 0.009)
                    )
                    block = bpy.context.object
                    block.dimensions = (w - 0.008, h - 0.008, 0.032)
                    bpy.ops.object.transform_apply()
                    block.data.materials.append(bpy.data.materials[mat])
                    bevel = block.modifiers.new("Joint", "BEVEL")
                    bevel.width = 0.009
                    bevel.segments = 3
    return 16, 16


for role, patch in [("Roof", roof), ("Wall", walls)]:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    w, h = patch()
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = scene.objects[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    source = bpy.context.object
    mat = bpy.data.materials.new(role)
    if mat.node_tree is None:  # Blender 4.x
        mat.use_nodes = True
    plane = mesh(
        "Receiver",
        [(0, 0, -0.04), (w, 0, -0.04), (w, h, -0.04), (0, h, -0.04)],
        [(0, 1, 2, 3)],
        role,
    )
    uv = plane.data.uv_layers.new()
    for loop, coord in zip(uv.data, [(0, 0), (1, 0), (1, 1), (0, 1)], strict=True):
        loop.uv = coord
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = plane
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    mat.node_tree.nodes.active = tex
    for key, kind in [
        ("BaseColor", "DIFFUSE"),
        ("Normal", "NORMAL"),
        ("Roughness", "ROUGHNESS"),
        ("AO", "AO"),
        ("Emissive", "EMIT"),
        ("Metallic", "EMIT"),
    ]:
        if key == "Metallic":
            # Cycles has no metallic pass. Read the reference BSDF through emission.
            for material in source.data.materials:
                tree = material.node_tree
                metallic = tree.nodes["Principled BSDF"].inputs["Metallic"]
                emission = tree.nodes.new("ShaderNodeEmission")
                if metallic.is_linked:
                    tree.links.new(
                        metallic.links[0].from_socket, emission.inputs["Color"]
                    )
                else:
                    emission.inputs["Color"].default_value = (
                        *([metallic.default_value] * 3),
                        1,
                    )
                tree.links.new(
                    emission.outputs[0],
                    next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs[
                        "Surface"
                    ],
                )
        im = bpy.data.images.new(key, BAKE_SIZE, BAKE_SIZE, alpha=False)
        if key not in ("BaseColor", "Emissive"):
            im.colorspace_settings.name = "Non-Color"
        tex.image = im
        scene.cycles.samples = 8 if key == "AO" else 1
        bpy.ops.object.bake(
            type=kind,
            pass_filter={"COLOR"} if kind == "DIFFUSE" else set(),
            use_selected_to_active=True,
            cage_extrusion=0.22,
            max_ray_distance=0.3,
            margin=0,
        )
        im.filepath_raw = str(out / f"T_ROMY_Terminal_{role}_{key}.png")
        im.save()
        print(im.filepath_raw, flush=True)
        tex.image = None
        bpy.data.images.remove(im)
