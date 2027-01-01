# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["bpy==4.5.17", "numpy==1.26.4", "pillow==13.0.0"]
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Generate three independent, editable southern skyline studies in an empty folder."""

import argparse
import json
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "base05_main"
GUID = {
    "Indigo": "a130a50c-7f8b-440d-8d92-454553bf501a",
    "Bow": "d43c1bbf-5fca-4687-9b91-e152cd93d75b",
    "Shed": "7cdf20ae-87c5-448e-8daf-e2c306479971",
    "Row": "4142d639-2f12-4719-844d-4b11ae66b2c9",
}


def atlas(kind, dest):
    """Retain the original metal grain. Change finish, glazing and recessed lights."""
    subprocess.run([sys.executable, PREVIOUS / "candidates/atlas.py", dest], check=True)
    roof, door, wall = {
        "Bow": ((202, 208, 211), (124, 141, 155), (192, 192, 184)),
        "Indigo": ((66, 86, 108), (135, 143, 145), (169, 177, 181)),
        "Shed": ((149, 159, 163), (106, 117, 119), (184, 177, 158)),
        "Row": ((82, 87, 96), (123, 121, 114), (187, 175, 157)),
    }[kind]
    y, x = np.indices((256, 256))
    edge = np.minimum.reduce([x, y, 255 - x, 255 - y])
    for path in (dest / "textures").glob("*.png"):
        channel = path.stem.split("_")[-1]
        data = np.asarray(Image.open(path)).astype(float)
        for tile, color in {
            0: wall,
            1: roof,
            4: door,
            5: tuple(c + 9 for c in door),
            8: (213, 211, 201),
            9: (94, 104, 111),
            10: (55, 74, 84),
            11: (72, 87, 94),
            12: (62, 79, 94),
            13: (149, 116, 89),
            14: (220, 201, 166),
            15: (113, 123, 124),
        }.items():
            i, j = divmod(tile, 4)
            cell = data[256 * i : 256 * i + 256, 256 * j : 256 * j + 256]
            if channel == "BaseColor":
                cell += np.array(color) - cell.mean(axis=(0, 1))
                if tile in (10, 11):
                    cell[:] = (
                        np.array(color)
                        + (30 * np.exp(-y / 100) - 24 * np.exp(-edge / 14))[:, :, None]
                    )
                    cell[:, 123:132] = [142, 147, 146]
                if tile in (4, 5):
                    cell -= (42 * np.exp(-y / 43) + 22 * np.exp(-edge / 9))[:, :, None]
            if tile in (10, 11, 14):
                if channel == "Normal":
                    cell[:] = (128, 128, 255)
                elif channel == "Roughness":
                    cell[:] = 78
                elif channel == "Emissive":
                    tint = {10: (2, 4, 5), 11: (91, 76, 52), 14: (190, 158, 110)}[tile]
                    cell[:] = (
                        np.array(tint) * (1 - 0.85 * np.exp(-edge / 18))[:, :, None]
                    )
                    if tile != 14:
                        cell[:, 123:132] = 0
        Image.fromarray(data.clip(0, 255).astype("uint8")).save(path)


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
        connect(socket, bs.inputs[target])
    return mat


def strip(part, tile, sections, y0, y1, turn=False):
    """Watertight solid from (station, soffit, top) sections. Rotate for gables."""
    if lod == 3:
        part = "Envelope"
    vertices, faces = parts[part]
    start = len(vertices)
    for x, low, high in sections:
        for y, z in [(y0, low), (y1, low), (y1, high), (y0, high)]:
            vertices.append(Vector((-y, x, z) if turn else (x, y, z)))
    faces.append((tile, [start + i for i in (3, 2, 1, 0)]))
    for j in range(len(sections) - 1):
        k = start + 4 * j
        for i in range(4):
            a, b = k + i, k + (i + 1) % 4
            faces.append((tile, [a, b, b + 4, a + 4]))
    faces.append((tile, list(range(len(vertices) - 4, len(vertices)))))


def box(part, tile, x, y, z, w, d, h):
    strip(
        part,
        tile,
        [(x - w / 2, z - h / 2, z + h / 2), (x + w / 2, z - h / 2, z + h / 2)],
        y - d / 2,
        y + d / 2,
    )


def finish():
    col = bpy.data.collections[f"{(lod + 1) * 10}_LOD{lod}"]
    col.hide_viewport = col.hide_render = lod != 0
    for part, (verts, faces) in parts.items():
        label = f"{asset}_{part}_LOD{lod}"
        centre = sum(verts, Vector()) / len(verts)
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(
            [v - centre for v in verts], [], [indices for _, indices in faces]
        )
        mesh.update()
        uv = mesh.uv_layers.new(name="UVMap")
        for poly, (tile, indices) in zip(mesh.polygons, faces, strict=True):
            a, b, c = poly.normal
            points = []
            for ix in indices:
                x, y, z = verts[ix]
                if abs(c) > 0.7:
                    points.append((x, y if c > 0 else -y))
                else:
                    points.append((a * y - b * x, z))
            xs, ys = zip(*points, strict=True)
            for loop, (x, y) in zip(poly.loop_indices, points, strict=True):
                u = (x - min(xs)) / (max(xs) - min(xs))
                v = (y - min(ys)) / (max(ys) - min(ys))
                uv.data[loop].uv = (
                    (tile % 4 + 0.035 + 0.93 * u) / 4,
                    1 - (tile // 4 + 0.965 - 0.93 * v) / 4,
                )
        for e in mesh.edges:
            e.use_seam = True
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(label, mesh)
        obj.location = centre
        col.objects.link(obj)


def doors(width, y, h, count, depth, centre=0):
    """Individually stepped leaves, guides, kick plates and recessed transoms."""
    pitch = width / count
    if lod == 3:
        box("Doors", 4, centre, y, h / 2 - 0.43, width, 0.32, h + 0.86)
        return
    for i in range(count):
        x = centre + (i - (count - 1) / 2) * pitch
        front = y + 0.08 * (i % 2)
        box("Doors", 4 + i % 2, x, front, h / 2 - 0.43, pitch, 0.34, h + 0.86)
        box("Stiles", 6, x - pitch / 2, front + 0.205, h / 2, 0.148, 0.16, h)
        if lod < 2:
            box("Kick", 3, x, front + 0.195, 0.21, pitch - 0.14, 0.09, 0.63)
            for j in (-1, 1):
                u = x + j * pitch * 0.22
                box("Frame", 9, u, front + 0.225, h * 0.74, pitch * 0.41, 0.13, 1.05)
                box(
                    "Lights",
                    10,
                    u,
                    front + 0.303,
                    h * 0.74,
                    pitch * 0.41 - 0.15,
                    0.05,
                    0.87,
                )
            if lod == 0:
                for r in range(1, 6):
                    box(
                        "Folds",
                        6,
                        x,
                        front + 0.186,
                        r * h * 0.103,
                        pitch - 0.16,
                        0.06,
                        0.042,
                    )
                for dx in (-0.3, 0, 0.3):
                    box(
                        "Ribs",
                        15,
                        x + dx * pitch,
                        front + 0.212,
                        h * 0.34,
                        0.052,
                        0.074,
                        h * 0.627,
                    )
                box("Pulls", 2, x - pitch * 0.35, front + 0.24, 1.15, 0.07, 0.20, 0.64)
    box("Track", 2, centre, y + depth * 0.5, h + 0.10, width + 0.35, depth + 0.1, 0.32)
    box("Eave", 1, centre, y + depth, h + 0.39, width + 0.64, 0.67, 0.29)
    for s in (-1, 1):
        box(
            "Jamb",
            8,
            centre + s * (width / 2 + 0.17),
            y + depth * 0.48,
            h / 2 - 0.33,
            0.42,
            depth + 0.12,
            h + 0.95,
        )
        if lod < 2:
            box(
                "Lamp",
                14,
                centre + s * width * 0.33,
                y + depth - 0.05,
                h - 0.092,
                0.82,
                0.22,
                0.08,
            )


def hangar(kind):
    bow = kind == "Bow"
    w, d, h, n, rise = {
        "Bow": (58, 54, 11.4, 8, 3.5),
        "Shed": (68, 44, 9.3, 10, 2.35),
        "Indigo": (58, 44, 9.95, 8, 2.92),
    }[kind]
    half = w / 2
    front = d / 2
    opening = w - (11 if bow else 8)
    height = h - 2.05
    strip_half = half if bow else front
    steps = (24, 16, 10, 6)[lod] if bow else 2

    def arch(x):
        return h + rise * (
            1 - (x / strip_half) ** 2 if bow else 1 - abs(x) / strip_half
        )

    def profile(ext, bottom, offset):
        return [
            (
                x,
                bottom if bottom is not None else arch(x) + offset - 0.245,
                arch(x) + offset,
            )
            for x in np.linspace(-strip_half - ext, strip_half + ext, steps + 1)
        ]

    # The solid ends behind the sliding doors, with the lintel extending over them.
    box("Core", 0, 0, -0.93, (height - 0.98) / 2, w, d - 1.86, height + 0.98)
    strip(
        "Head",
        8,
        profile(0, height, 0),
        -front if bow else -half,
        front if bow else half,
        not bow,
    )
    strip(
        "Roof",
        1,
        profile(0.37, None, 0.21),
        -(front if bow else half) - 0.43,
        (front if bow else half) + 0.43,
        not bow,
    )
    if bow:
        doors(opening, front - 1.72, height, n, 1.73)
    else:
        # Two smaller openings separated by a recessed structural pier.
        divider = 3.4
        span = (opening - divider) / 2
        for s in (-1, 1):
            doors(span, front - 1.72, height, n // 2, 1.73, s * (span + divider) / 2)
        box(
            "Divider",
            0,
            0,
            front - 0.93,
            (height - 0.94) / 2,
            divider,
            1.86,
            height + 0.94,
        )
        if lod < 3:
            box("Fascia", 12, 0, front + 0.058, h - 0.65, w + 0.16, 0.17, 0.48)
            box("Service", 9, 0, front + 0.08, 1.27, 1.58, 0.21, 2.9)
            box("Hood", 6, 0, front + 0.39, 2.83, 2.06, 1.05, 0.18)
            box("Glazing", 11, 0, front + 0.192, 2.02, 1.16, 0.088, 0.64)
            box("Ridge", 6, 0, 0, h + rise + 0.21, w + 0.96, 0.52, 0.158)
            if lod < 2:
                for s in (-1, 1):
                    for k in (-1, 0, 1):
                        box(
                            "Louvers",
                            3,
                            s * (half + 0.09),
                            k * 6,
                            h + 0.41,
                            0.23,
                            4.13,
                            1.05,
                        )
                        if not lod:
                            for j in range(5):
                                box(
                                    "Slats",
                                    6,
                                    s * (half + 0.23),
                                    k * 6,
                                    h + 0.04 + 0.18 * j,
                                    0.17,
                                    4.21,
                                    0.085,
                                )
    for sign in (-1, 1):
        x = sign * (half + opening / 2) / 2
        box(
            "Returns",
            0,
            x,
            front - 0.93,
            (height - 0.9) / 2,
            half - opening / 2,
            1.86,
            height + 0.9,
        )
        if lod < 3:
            box(
                "WingCap",
                12,
                x,
                front + 0.13,
                height - 0.24,
                half - opening / 2 + 0.18,
                0.51,
                0.41,
            )
            box(
                "SideBand", 12, sign * (half + 0.045), 0, h - 1.18, 0.14, d + 0.15, 0.44
            )
            box("Plinth", 9, sign * (half + 0.032), 0, 0.17, 0.11, d - 0.16, 0.94)
            for k in range(6):
                u = (k - 2.5) * d / 6
                box(
                    "SideWindows",
                    10 if k % 3 else 11,
                    sign * (half + 0.09),
                    u,
                    h * 0.59,
                    0.21,
                    d / 6 - 1.1,
                    1.1,
                )
                if lod < 2:
                    box(
                        "Buttress",
                        8,
                        sign * (half + 0.16),
                        u - d / 12 + 0.22,
                        h / 2 - 0.44,
                        0.47,
                        0.34,
                        h + 0.82,
                    )
                    box(
                        "Sills",
                        6,
                        sign * (half + 0.17),
                        u,
                        h * 0.59 - 0.65,
                        0.35,
                        d / 6 - 0.95,
                        0.165,
                    )
                    for j in (-1, 0, 1):
                        box(
                            "Mullions",
                            8,
                            sign * (half + 0.23),
                            u + j * d / 24,
                            h * 0.59,
                            0.1,
                            0.10,
                            1.22,
                        )
                    if not lod:
                        box(
                            "Downpipe",
                            9,
                            sign * (half + 0.47),
                            u - d / 12 + 0.22,
                            h / 2,
                            0.19,
                            0.17,
                            h,
                        )
        if lod < 2:
            box("Personnel", 3, x, front + 0.04, 1.16, 1.37, 0.18, 2.48)
            box("Hood", 6, x, front + 0.36, 2.61, 1.96, 0.94, 0.155)
            box("Glazing", 11, x, front + 0.153, 1.82, 0.98, 0.075, 0.65)
    if lod < 3:
        for j in range(8):
            x = (j - 3.5) * w / 8
            box("RearBand", 10, x, -front - 0.048, h * 0.68, w / 8 - 0.88, 0.163, 1.15)
            if lod < 2:
                box(
                    "RearPier",
                    8,
                    x - w / 16 + 0.22,
                    -front - (0.105 if kind == "Indigo" else 0.13),
                    h / 2 - 0.43,
                    0.39,
                    0.38,
                    h + 0.81,
                )
            if bow:
                if 0 < j < 7:
                    box(
                        "SillBand",
                        6,
                        x,
                        front + 0.123,
                        h - 0.59,
                        w / 8 - 0.14,
                        0.40,
                        0.16,
                    )
                    box(
                        "Clerestory",
                        11 if j in (2, 6) else 10,
                        x,
                        front + 0.082,
                        h + 0.015,
                        w / 8 - 0.41,
                        0.217,
                        1.11,
                    )
            elif lod < 2 and (kind != "Indigo" or j in (1, 2, 5, 6)):
                box("Vent", 9, x, 0, h + rise + 0.36, 1.96, 1.1, 0.67)
                box("VentCap", 8, x, 0, h + rise + 0.74, 2.23, 1.38, 0.16)
        if not lod:
            for i in range(-9, 10):
                y = i * (d if bow else w) / 20
                strip(
                    "StandingSeams",
                    15,
                    profile(0.32, None, 0.258),
                    y - 0.043,
                    y + 0.043,
                    not bow,
                )


def row():
    box("Body", 0, 0, 0, 4.96, 88, 18, 11.84)
    strip(
        "Roof",
        1,
        [(-9.45, 10.84, 11.11), (0, 10.84, 13.77), (9.45, 10.84, 11.11)],
        -44.44,
        44.44,
        True,
    )
    if lod < 2:
        box("Ridge", 6, 0, 0, 13.78, 89, 0.54, 0.15)
        for i in range(-17, 18):
            strip(
                "Seams",
                7,
                [(-9.42, 11.02, 11.152), (0, 13.65, 13.814), (9.42, 11.02, 11.152)],
                2.5 * i - 0.038,
                2.5 * i + 0.038,
                True,
            )
    for side in (-1, 1):
        box("Eave", 1, 0, side * 9.44, 10.89, 88.95, 0.23, 0.29)
        for x in (-28, 0, 28):
            box("Lobby", 13, x, side * 9.45, 1.08, 4.23, 1.48, 4.06)
            box("WingCap", 6, x, side * 9.87, 3.29, 5.09, 2.25, 0.41)
            if lod < 3:
                box("Entry", 10, x, side * 10.21, 1.34, 2.38, 0.16, 2.86)
                box("Track", 2, x, side * 10.37, 2.86, 2.65, 0.23, 0.18)
                box("Lamp", 14, x, side * 10.44, 2.72, 1.34, 0.22, 0.12)
        if lod == 3:
            for k in range(3):
                box("Ribbon", 10, 0, side * 9.04, 2.07 + 3.47 * k, 86, 0.16, 1.37)
            continue
        box("Course", 9, 0, side * 9.055, 0.16, 87.95, 0.2, 0.93)
        for i in range(25):
            x = (i - 12) * 3.5
            for k in range(3):
                if k == 0 and i in (4, 12, 20):
                    continue
                z = 2.07 + 3.47 * k
                tile = 11 if ((i + 4) * (i + 7) + k * 11 + side * i) % 17 < 4 else 10
                box("Windows", tile, x, side * 9.051, z, 2.25, 0.17, 1.47)
                if lod < 2:
                    box("Sills", 8, x, side * 9.13, z - 0.79, 2.54, 0.37, 0.14)
                    if not lod:
                        for j in (-1, 1):
                            box(
                                "Reveal",
                                8,
                                x + 1.15 * j,
                                side * 9.11,
                                z,
                                0.126,
                                0.21,
                                1.54,
                            )
                        box("Header", 8, x, side * 9.105, z + 0.77, 2.43, 0.25, 0.129)
            if lod < 2 and i % 4 == 0:
                box("Pipe", 9, x + 1.53, side * 9.26, 5.30, 0.151, 0.165, 11.13)
                if side > 0:
                    box("Dormer", 6, x, 0, 13.91, 1.75, 1.1, 0.69)
                    box("VentCap", 9, x, 0, 14.28, 2.02, 1.34, 0.19)
                for z in (1.12, 5.02, 9.82):
                    box("Clips", 6, x + 1.53, side * 9.14, z, 0.21, 0.42, 0.106)
        if lod < 2:
            for k in range(3):
                for y in (-4, 0, 4):
                    box(
                        "EndLights",
                        10,
                        side * 44.06,
                        y,
                        2.07 + 3.47 * k,
                        0.16,
                        2.1,
                        1.47,
                    )


def build(kind, out, origin):
    global asset, dest, mat, lod, parts
    asset = "RJSM_B07S" + kind
    dest = out / asset
    dest.mkdir()
    atlas(kind, dest)
    cfg = json.loads((PREVIOUS / "MainArc/manifest.json").read_text())
    dx, dy, _ = next(row["origin_enu_m"] for row in rows if row["id"] == asset)
    cfg.update(
        asset=asset,
        guid=GUID[kind],
        materials={"Opaque": f"T_{asset}_Opaque"},
        placement=dict(
            lat=round(origin["lat"] + dy / 111048, 8),
            lon=round(origin["lon"] + dx / 84512, 8),
            heading=5,
            approximate=True,
        ),
        verified_in_sim=False,
    )
    (dest / "manifest.json").write_text(json.dumps(cfg, indent=2) + "\n")
    bpy.ops.wm.read_factory_settings(use_empty=True)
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
    mat = material("Opaque")
    for level in range(4):
        lod = level
        parts = defaultdict(lambda: ([], []))
        if kind == "Row":
            row()
        else:
            hangar(kind)
        finish()
    for im in bpy.data.images:
        p = im.filepath
        im.filepath_raw = "_" * 1022
        im.filepath_raw = p
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"_" * 1022
                    space.params.directory = b"//"
    scene.render.filepath = "//renders/"
    bpy.ops.wm.save_as_mainfile(
        filepath=str(dest / f"{asset}.blend"), relative_remap=False, compress=True
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--variant",
        action="store_true",
        help="Build the narrow replacement for the third placement only",
    )
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True)
    table = HERE / ("variant.json" if args.variant else "placements.json")
    rows = json.loads(table.read_text())
    shutil.copyfile(table, output / "placements.json")
    for key in dict.fromkeys(r["id"].removeprefix("RJSM_B07S") for r in rows):
        build(
            key,
            output,
            json.loads((HERE.parents[1] / "layout.json").read_text())["origin"],
        )
