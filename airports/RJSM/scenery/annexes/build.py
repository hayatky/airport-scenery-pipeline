# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate separate local-origin, four-LOD working models."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[-1]).resolve()
spec = json.loads((HERE / "dimensions.json").read_text())


def material(role):
    mat = bpy.data.materials.new(f"M_{asset}_{role}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    connect = mat.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Emission Strength"].default_value = 1.6
    for i, (key, target) in enumerate(
        [
            ("BaseColor", "Base Color"),
            ("Roughness", "Roughness"),
            ("Metallic", "Metallic"),
            ("Normal", "Normal"),
            ("Emissive", "Emission Color"),
        ]
    ):
        tex = nodes.new("ShaderNodeTexImage")
        tex.location = (-885, 490 - i * 325)
        path = dest / "textures" / f"T_{asset}_{role}_{key}.png"
        tex.image = bpy.data.images.load(str(path))
        tex.image.filepath = "//textures/" + path.name
        if key not in ("BaseColor", "Emissive"):
            tex.image.colorspace_settings.name = "Non-Color"
        socket = tex.outputs[0]
        if key == "Normal":
            normal = nodes.new("ShaderNodeNormalMap")
            normal.location = (-440, -400)
            connect(socket, normal.inputs["Color"])
            socket = normal.outputs[0]
        if role == "Glass" and not i:
            mat.surface_render_method = "BLENDED"
            mat.use_backface_culling = True
            connect(tex.outputs["Alpha"], bs.inputs["Alpha"])
        connect(socket, bs.inputs[target])
    return mat


def box(group, tile, x, y, z, w, d, h, slope=0, top_only=False):
    vs, faces, cells = parts[(group, tile == -1)]
    start = len(vs)
    for c in (-1, 1):
        for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            rise = 0 if top_only and c < 0 else slope * b * d / 2
            vs.append(Vector((x + a * w / 2, y + b * d / 2, z + c * h / 2 + rise)))
    for seq in [
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        (0, 1, 5, 4),
        (1, 2, 6, 5),
        (2, 3, 7, 6),
        (3, 0, 4, 7),
    ]:
        faces.append([start + j for j in seq])
        cells.append(tile)


def finish():
    col = bpy.data.collections[f"{lod + 1}0_LOD{lod}"]
    col.hide_render = col.hide_viewport = lod != 0
    for (group, glass), (vs, faces, cells) in parts.items():
        label = f"{asset}_{group}_LOD{lod}"
        mesh = bpy.data.meshes.new(label)
        centre = sum(vs, Vector()) / len(vs)
        mesh.from_pydata([v - centre for v in vs], [], faces)
        mesh.update()
        uv = mesh.uv_layers.new(name="UVMap")
        for face, tile in zip(mesh.polygons, cells, strict=True):
            if face.index % 6 == 0:
                order = [(0, 1), (1, 1), (1, 0), (0, 0)]
            else:
                order = [(0, 0), (1, 0), (1, 1), (0, 1)]
            for loop, (u, v) in zip(face.loop_indices, order, strict=True):
                if glass:
                    value = (u, v)
                else:
                    value = (
                        (tile % 4 + 0.02 + 0.96 * u) / 4,
                        1 - (tile // 4 + 0.02 + 0.96 * (1 - v)) / 4,
                    )
                uv.data[loop].uv = value
        mesh.materials.append(mats[int(glass)])
        ob = bpy.data.objects.new(label, mesh)
        ob.location = centre
        col.objects.link(ob)


def window(x, side, z, width, height, lit=False):
    y = side * depth / 2
    box("Recesses", 3, x, y + side * 0.04, z, width + 0.15, 0.105, height + 0.15)
    box("WindowBacks", 9 if lit else 6, x, y + side * 0.105, z, width, 0.035, height)
    if lod < 2:
        box("Glazing", -1, x, y + side * 0.161, z, width, 0.018, height)
        for dx in (-width / 2, 0, width / 2):
            box("Mullions", 4, x + dx, y + side * 0.186, z, 0.061, 0.094, height + 0.09)
        box(
            "Sills",
            1,
            x,
            y + side * 0.156,
            z - height / 2 - 0.046,
            width + 0.29,
            0.34,
            0.092,
        )
        if lod == 0:
            box(
                "Transom",
                3,
                x,
                y + side * 0.201,
                z + height * 0.27,
                width,
                0.075,
                0.055,
            )
            for dz in (-0.33, -0.19, -0.05, 0.09):
                box(
                    "Blinds", 10, x, y + side * 0.14, z + dz, width * 0.98, 0.014, 0.034
                )


def shutter(x, s, w, h, lit=False):
    y = s * depth / 2
    box("DockReveals", 3, x, y + s * 0.03, h / 2, w + 0.26, 0.12, h + 0.24)
    box("RollerDoors", 12, x, y + s * 0.102, h / 2, w, 0.065, h)
    if lod < 2:
        if lit:
            box("DoorHeadLight", 8, x, y + s * 0.356, h + 0.036, 1.19, 0.17, 0.097)
        for dx in (-w / 2, w / 2):
            box("Tracks", 4, x + dx, y + s * 0.151, h / 2, 0.119, 0.22, h)
        box("HeadBox", 10, x, y + s * 0.2, h + 0.19, w + 0.38, 0.43, 0.35)
        box(
            "DoorStrip",
            9 if lit else 6,
            x,
            y + s * 0.154,
            h * 0.61,
            w * 0.95,
            0.04,
            0.33,
        )
        if lod == 0:
            for q in range(-2, 3):
                box(
                    "DoorBars",
                    4,
                    x + q * w * 0.18,
                    y + s * 0.196,
                    h * 0.61,
                    0.053,
                    0.07,
                    0.35,
                )
            for dx in (-w / 2 + 0.15, w / 2 - 0.15):
                box("Buffers", 3, x + dx, y + s * 0.29, 0.54, 0.17, 0.31, 1.06)
                box("Reflectors", 11, x + dx, y + s * 0.455, 0.85, 0.17, 0.028, 0.13)


def flat_roof():
    box("Roof", 13, 0, 0, h + 0.06, w + 0.14, depth + 0.14, 0.15)
    for s in (-1, 1):
        box("Parapet", 1, 0, s * depth / 2, h + 0.28, w + 0.26, 0.21, 0.59)
        box("EndWall", 1, s * w / 2, 0, h + 0.28, 0.21, depth, 0.59)
        if lod < 2:
            box("Flashing", 4, 0, s * depth / 2, h + 0.594, w + 0.39, 0.31, 0.054)
            box("EndCap", 4, s * w / 2, 0, h + 0.594, 0.31, depth, 0.054)
    if lod < 3:
        for x, y, size in [(-0.32, 0.17, 1.15), (0.19, -0.1, 1.55), (0.32, 0.19, 0.78)]:
            box("RoofPlant", 10, x * w, y * depth, h + 0.48, size * 1.45, size, 0.75)
            if lod < 2:
                box(
                    "RoofVent",
                    3,
                    x * w,
                    y * depth,
                    h + 0.86,
                    size * 0.9,
                    size * 0.79,
                    0.04,
                )
                if lod == 0:
                    for i in range(8):
                        box(
                            "Grilles",
                            4,
                            x * w + (i - 3.5) * size * 0.105,
                            y * depth,
                            h + 0.889,
                            0.039,
                            size * 0.75,
                            0.035,
                        )


def gable():
    half = depth / 2
    rise = 0.84 if cargo else 0.58
    for s in (-1, 1):
        slope = -s * rise / half
        box(
            "Gable",
            0,
            0,
            s * half / 2,
            h + rise / 4 - 0.04,
            w,
            half,
            rise / 2 + 0.1,
            slope,
            True,
        )
        over = 2.7 if cargo else 0.54
        box(
            "Roof",
            2 if cargo else 5,
            0,
            s * (half + over) / 2,
            h + rise * 0.5 + 0.17 + slope * s * over / 2,
            w + 0.63,
            half + over,
            0.18,
            slope,
        )
        edge = h + 0.17 - rise * over / half
        box("Fascia", 3, 0, s * (half + over), edge, w + 0.71, 0.18, 0.235)
        if lod < 2:
            for x in (-w / 2, w / 2):
                box(
                    "EndFlash",
                    2,
                    x,
                    s * (half + over) / 2,
                    h + rise / 2 + 0.172 - rise * over / (2 * half),
                    0.83,
                    half + over,
                    0.214,
                    slope,
                )
            if lod == 0:
                count = round(w / 0.57)
                for j in range(count):
                    box(
                        "RoofSeams",
                        2,
                        -w / 2 + (j + 0.5) * w / count,
                        s * (half + over) / 2,
                        h + rise / 2 + 0.277 - rise * over / (2 * half),
                        0.039,
                        half + over,
                        0.041,
                        slope,
                    )
    box("Ridge", 2 if cargo else 4, 0, 0, h + rise + 0.28, w + 0.69, 0.36, 0.112)


def facade():
    box("Base", 4, 0, 0, -0.24, w + 0.04, depth + 0.04, 1.12)
    box("Body", 0, 0, 0, (h + 0.3) / 2, w, depth, h - 0.3)
    if cargo or name == "WestGarage":
        gable()
    else:
        flat_roof()
    if name == "Service":
        box("RearWing", 0, -2.43, 13.88, 1.44, 4.04, 8.04, 4.48)
        box("RearWingRoof", 4, -2.43, 13.88, 3.72, 4.24, 8.32, 0.21)
        if lod < 2:
            box("RearWingDoor", 3, -2.43, 17.95, 1.18, 2.75, 0.13, 2.42)
            box("RearWingPanel", 12, -2.43, 18.04, 1.15, 2.53, 0.08, 2.29)
    if cargo:
        box("NorthVestibule", 0, 2, depth / 2 + 2.1, 2.34, 4.5, 4.2, 6.28)
        box("NorthRoof", 2, 2, depth / 2 + 2.1, 5.5, 4.84, 4.64, 0.2)
    if office:
        box("RoofAccess", 0, 7, -1, h + 1.25, 6, 4.5, 2.45)
        box("RoofAccessCap", 1, 7, -1, h + 2.5, 6.32, 4.82, 0.18)
        box("Entry", 1, 6, -depth / 2 - 1.5, 1.4, 7, 3.1, 4.4)
        box("EntryRoof", 10, 6, -depth / 2 - 1.5, 3.6, 7.4, 3.6, 0.21)
    if lod == 3:
        for s in (-1, 1):
            box(
                "DistantBand",
                6 if office else 14,
                0,
                s * (depth / 2 + 0.04),
                h * 0.62,
                w * 0.88,
                0.1,
                1.15 if office else 2.6,
            )
        return
    for s in (-1, 1):
        for x in (-w / 2 + 0.16, w / 2 - 0.16):
            box("Pilaster", 1, x, s * depth / 2, h * 0.5, 0.34, 0.29, h)
        if office:
            if s < 0:
                # Public parking photograph: grouped upper lights and one west shutter.
                for i, x in enumerate((-15.15, -8.93, -2.71, 3.51, 15.15)):
                    window(x, s, 5.37, 5.34, 1.79, i == 2)
                    if lod < 2:
                        for k in (-2, -1, 1, 2):
                            box(
                                "RibbonFrames",
                                1,
                                x + k * 0.889,
                                -depth / 2 - 0.205,
                                5.37,
                                0.085,
                                0.09,
                                1.88,
                            )
                window(10.45, s, 5.34, 0.62, 1.25)
                shutter(-15.18, s, 5.21, 2.72)
                window(15.15, s, 1.95, 5.32, 1.65, True)
                box("PlantPanel", 4, -8.8, -depth / 2 - 0.04, 1.52, 2.18, 0.17, 3)
                for x, size in [(-10.42, 1.04), (-6.32, 1.55), (-3.51, 3.2)]:
                    box("WeatherHoods", 1, x, -depth / 2 - 0.32, 3.15, size, 0.74, 0.86)
                if lod < 2:
                    for x in (-16.5, -15.18, -13.86):
                        box(
                            "ShutterLights",
                            6,
                            x,
                            -depth / 2 - 0.19,
                            1.78,
                            0.71,
                            0.05,
                            0.19,
                        )
            else:
                for i in range(6):
                    x = (i - 2.5) * 5.92
                    window(x, s, 5.21, 4.61, 1.86, i == 1)
                    window(x, s, 1.83, 4.61, 1.49, i == 4)
                    if lod < 2:
                        for dx in (-1.15, 1.15):
                            for z in (1.83, 5.21):
                                box(
                                    "RibbonFrames",
                                    1,
                                    x + dx,
                                    depth / 2 + 0.208,
                                    z,
                                    0.087,
                                    0.096,
                                    1.61,
                                )
                box("Belt", 1, 0, depth / 2, 3.52, w + 0.18, 0.39, 0.22)
        elif cargo:
            if s > 0:
                box("DispatchDoor", 3, 2, depth / 2 + 4.24, 1.37, 1.86, 0.12, 2.81)
                box("DispatchPanel", 5, 2, depth / 2 + 4.32, 1.32, 1.67, 0.06, 2.58)
                box("DispatchWindow", 9, 2, depth / 2 + 4.37, 1.78, 1.48, 0.06, 0.67)
                box("DispatchCanopy", 2, 2, depth / 2 + 4.77, 3.11, 2.72, 1.34, 0.15)
                box("DispatchLamp", 8, 2, depth / 2 + 4.63, 3, 0.8, 0.16, 0.08)
            else:
                box("TruckDoors", 3, 0, -depth / 2 - 0.1, 1.62, 3.3, 0.23, 3.26)
                box("TruckGlazing", 9, 0, -depth / 2 - 0.24, 1.95, 3.1, 0.08, 1.91)
                box("TruckMullion", 4, 0, -depth / 2 - 0.31, 1.6, 0.12, 0.14, 3.27)
            for x in (-25, -20, -15, -10, 10, 15, 20, 25):
                shutter(x, s, 4.2, 4.16, x in (-15, 20))
            for x in (-5, 6.45) if s > 0 else (-5, 5):
                window(x, s, 2.02, 3.5, 1.46, x < 0)
            box(
                "DockCanopy",
                5,
                0,
                s * (depth / 2 + 1.47),
                4.93,
                w - 0.5,
                3.12,
                0.17,
                -s * 0.048,
            )
            if lod < 2:
                for x in range(-27, 29, 5):
                    if s > 0 and abs(x - 2) < 3:
                        continue
                    box(
                        "DockArms",
                        3,
                        x,
                        s * (depth / 2 + 1.32),
                        4.68,
                        0.152,
                        2.75,
                        0.17,
                    )
                    box(
                        "Stay",
                        4,
                        x,
                        s * (depth / 2 + 1.39),
                        5.36,
                        0.06,
                        2.81,
                        0.056,
                        -s * 0.28,
                    )
                    box(
                        "DockLamps",
                        8,
                        x + 1,
                        s * (depth / 2 + 1.58),
                        4.8,
                        0.95,
                        0.19,
                        0.095,
                    )
        else:
            n = 5 if name == "WestGarage" else 2 if w > 11 else 1
            if s == 1 and name == "Service":
                box("YardDoor", 3, w / 2 + 0.05, 1, 1.52, 0.19, 4.25, 3.1)
                box("YardPanel", 12, w / 2 + 0.16, 1, 1.46, 0.08, 4.03, 2.95)
            elif s == 1:
                for j in range(n):
                    shutter(
                        (j - (n - 1) / 2) * w / (n + 0.22),
                        s,
                        min(5.45, w / n - 0.95),
                        h - 0.91,
                    )
            elif name == "SmallGarage":
                # The road side is blank in the parking photograph.
                if lod < 2:
                    box("SideRecess", 3, w / 2 + 0.045, 0, 1.94, 0.12, 1.26, 0.97)
                    box("SidePane", -1, w / 2 + 0.14, 0, 1.94, 0.022, 1.14, 0.84)
                    box("SideMullion", 4, w / 2 + 0.17, 0, 1.94, 0.07, 0.055, 0.91)
            else:
                for j in range(n):
                    window(
                        (j - (n - 1) / 2) * w / (n + 0.2), s, 2.36, 2.22, 1.07, j == 0
                    )
        if lod < 2:
            for x in (-w / 2 + 0.54, w / 2 - 0.54):
                box("Downpipe", 4, x, s * (depth / 2 + 0.216), h / 2, 0.132, 0.13, h)
                if lod == 0:
                    for k in range(1, int(h)):
                        box(
                            "PipeCleat",
                            3,
                            x,
                            s * (depth / 2 + 0.215),
                            k,
                            0.165,
                            0.163,
                            0.053,
                        )
            for y in (-depth * 0.22, depth * 0.22):
                box("EndLouvre", 3, s * (w / 2 + 0.06), y, h * 0.66, 0.16, 1.8, 1.21)
                for i in range(8):
                    box(
                        "LouvreBlades",
                        4,
                        s * (w / 2 + 0.153),
                        y,
                        h * 0.66 + (i - 3.5) * 0.134,
                        0.17,
                        1.76,
                        0.048,
                    )
    if office:
        box("EntryGlass", 6, 6, -depth / 2 - 3.12, 1.39, 5.54, 0.08, 2.73)
        box("EntryFascia", 1, 6, -depth / 2 - 3.23, 3.13, 6.45, 0.06, 0.61)
        if lod < 2:
            for i in range(7):
                box(
                    "EntryFrame",
                    4,
                    6 + (i - 3) * 0.91,
                    -depth / 2 - 3.19,
                    1.4,
                    0.08,
                    0.11,
                    2.8,
                )
            box("EntryLight", 8, 6, -depth / 2 - 3.23, 2.76, 4.95, 0.09, 0.072)
    if office and lod < 2:
        box("Stack", 1, -5, 2, h + 1.56, 0.75, 0.77, 2.91)
        box("StackCap", 3, -5, 2, h + 3.02, 0.94, 0.91, 0.12)
        for x in (-0.94, 0.18):
            box("RoofFan", 4, x, -2, h + 1.01, 1.07, 1.1, 1.57)
            for z in (h + 0.72, h + 1.39):
                box("FanFace", 3, x, -2.565, z, 0.8, 0.055, 0.52)
    if lod == 0 and office:
        for x in (-11.7,):
            box("Aerial", 4, x, 2, h + 3, 0.083, 0.083, 6)
            for dx in (-0.17, 0.17):
                box("MastFrame", 4, x + dx, 2, h + 4.1, 0.047, 0.046, 8.2)
            for z in range(15):
                box("MastTies", 3, x, 2, h + 0.54 * z, 0.37, 0.04, 0.039)
            for z in (4.6, 5.2, 5.8, 7.9):
                box("AerialArms", 4, x, 2, h + z, 1.91, 0.053, 0.048)


for name, dimensions in spec.items():
    _, _, w, depth, h = dimensions
    if name == "Cargo":
        depth -= 5.4
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dest = root / name
    asset = "RJSM_" + name
    office = name == "Office"
    cargo = name == "Cargo"
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    for key in (
        "00_Reference",
        "10_LOD0",
        "20_LOD1",
        "30_LOD2",
        "40_LOD3",
        "90_QA_Helpers",
    ):
        scene.collection.children.link(bpy.data.collections.new(key))
    mats = [material(m) for m in ("Opaque", "Glass")]
    for level in range(4):
        lod = level
        parts = defaultdict(lambda: ([], [], []))
        facade()
        finish()
    bpy.ops.wm.save_as_mainfile(
        filepath=str(dest / f"{asset}.blend"), relative_remap=False
    )
