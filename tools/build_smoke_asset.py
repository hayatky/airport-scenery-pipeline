# SPDX-License-Identifier: GPL-3.0-or-later
"""Blender background builder. Pass an unused work directory containing source/."""

import argparse
import json
import re
import sys
from pathlib import Path

import bpy

# Atlas rectangles in source pixels, origin top-left. Flat swatches are shared.
WALL = (16, 16, 752, 752)
GLASS = (820, 20, 1004, 200)
WINDOW = (820, 260, 1004, 440)
DARK = (820, 500, 1004, 680)
LIGHT = (820, 740, 1004, 1000)


def material(folder, prefix, glass, asset):
    mat = bpy.data.materials.new(f"M_{asset}_" + ("Glass" if glass else "Opaque"))
    if mat.node_tree is None:  # Blender 4.x
        mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get("Principled BSDF")
    for i, (role, slot) in enumerate(
        [
            ("BaseColor", "Base Color"),
            ("Roughness", "Roughness"),
            ("Metallic", "Metallic"),
            ("Normal", "Normal"),
            ("Emissive", "Emission Color"),
        ]
    ):
        tex = tree.nodes.new("ShaderNodeTexImage")
        tex.location = (-850, 450 - i * 340)
        tex.image = bpy.data.images.load(
            str(folder / f"{prefix}_{role}.png"), check_existing=True
        )
        if role not in ("BaseColor", "Emissive"):
            tex.image.colorspace_settings.name = "Non-Color"
        output = tex.outputs["Color"]
        if glass and role == "BaseColor":
            tree.links.new(tex.outputs["Alpha"], shader.inputs["Alpha"])
            mat.surface_render_method = "BLENDED"
        if role == "Normal":
            node = tree.nodes.new("ShaderNodeNormalMap")
            node.location = (-500, -500)
            tree.links.new(output, node.inputs["Color"])
            output = node.outputs["Normal"]
        tree.links.new(output, shader.inputs[slot])
    shader.inputs["Emission Strength"].default_value = 1
    return mat


def box(collection, part, center, size, mat, swatch=LIGHT, front=None):
    name = f"{mat.name[2:].rsplit('_', 1)[0]}_{part}_{collection.name[3:]}"
    mesh = bpy.data.meshes.new(name)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    vertices = [
        tuple(c + s * d / 2 for c, s, d in zip(center, (x, y, z), size, strict=True))
        for z in (-1, 1)
        for x, y in corners
    ]
    faces = [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
    mesh.from_pydata(vertices, [], [*faces, (3, 2, 1, 0), (4, 5, 6, 7)])
    mesh.update()
    uv = mesh.uv_layers.new(name="UVMap")
    for edge in mesh.edges:
        edge.use_seam = True
    for face in mesh.polygons:
        left, top, right, bottom = front if front and face.index == 0 else swatch
        for loop, (u, v) in zip(
            face.loop_indices,
            [(left, bottom), (right, bottom), (right, top), (left, top)],
            strict=True,
        ):
            uv.data[loop].uv = (u / 1024, 1 - v / 1024)
    mesh.materials.append(mat)
    collection.objects.link(bpy.data.objects.new(name, mesh))


def build(folder, prefix, asset="ROMY_Smoke", has_glass=True):
    if not all(re.fullmatch("[A-Za-z0-9_-]+", v) for v in (asset, prefix)):
        raise ValueError("Invalid asset or prefix")
    path = folder / f"{asset}.blend"
    if path.exists() or (folder / "gltf").exists():
        raise FileExistsError("Preserve existing edits. Use a fresh work directory.")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    opaque = material(folder / "source", prefix, False, asset)
    glass = material(folder / "source", prefix, True, asset) if has_glass else opaque

    def collection(name):
        col = bpy.data.collections.new(name)
        scene.collection.children.link(col)
        return col

    collection("00_Reference")
    collection("90_QA_Helpers")
    (folder / "gltf").mkdir()
    for lod in range(4):
        col = collection(f"{lod + 1}0_LOD{lod}")
        box(col, "Shaft", (0, 0, 1.4), (4, 4, 4), opaque, LIGHT, WALL)
        box(col, "Roof", (0, 0, 5.5), (4.8, 4.8, 0.2), opaque, DARK)
        if lod < 3:
            box(col, "Deck", (0, 0, 3.5), (4.8, 4.8, 0.2), opaque, DARK)
            box(col, "Back", (0, 2.1, 4.5), (4.4, 0.2, 1.8), opaque)
            for side, x in [("Left", -2.1), ("Right", 2.1)]:
                box(col, side + "Frame", (x, -0.1, 4.5), (0.2, 4.2, 1.8), opaque)
            box(
                col,
                "Glass",
                (0, -2.1, 4.5),
                (4, 0.04, 1.8),
                glass,
                GLASS if has_glass else WINDOW,
            )
            if lod < 2:
                box(col, "Console", (0, -0.9, 3.98), (2.8, 0.8, 0.76), opaque, DARK)
            if lod == 0:
                box(
                    col,
                    "Screen",
                    (0, -0.9, 4.54),
                    (1.2, 0.1, 0.36),
                    opaque,
                    DARK,
                    WINDOW,
                )
                box(col, "Vent", (0, 0, 5.85), (0.8, 0.8, 0.5), opaque)
        else:
            box(col, "Cab", (0, 0, 4.4), (4.4, 4.4, 2), opaque, LIGHT, WINDOW)
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        for obj in col.objects:
            obj.select_set(True)
        bpy.ops.export_scene.gltf(
            filepath=str(folder / f"gltf/{asset}_LOD{lod}.gltf"),
            export_format="GLTF_SEPARATE",
            use_selection=True,
            export_tangents=True,
        )
        col.hide_render = lod != 0
        col.hide_viewport = lod != 0
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.save_as_mainfile(filepath=str(path), relative_remap=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("legacy_manifest", type=Path, nargs="?")
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--asset")
    parser.add_argument("--prefix")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    path = args.manifest or args.legacy_manifest
    cfg = json.loads(path.read_text(encoding="utf-8")) if path else {}
    asset = args.asset or cfg.get("asset", "ROMY_Smoke")
    build(
        args.folder.resolve(),
        args.prefix or cfg.get("prefix", f"T_{asset}_Opaque"),
        asset,
        cfg.get("has_glass", True),
    )
