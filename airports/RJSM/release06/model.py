# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the terminal apron details and hangar joints in Blender."""

import hashlib
import shutil
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector

# Each pair identifies the unmodified working input and the corresponding
# release candidate. Never apply these dimensions to unrelated hand edits.
SOURCES = {
    ("XPlane", "Terminal"): (
        "70cca96c827ea02081891834a7daea1783b2de1f683c1551ffd29d9d3c5bfaf5",
        "c7dbd42ffd5005e44c0ac1f54f41d7b31115883543a416568502f0d1996fa6f5",
    ),
    ("MSFS", "Terminal"): (
        "c2554838e8d8396498c3468a8e478f2c3217cd5cdd9d73bc5ebc1c300a20fc10",
        "2de57ab219232c93de58209374074d7876187e580c9d7d5d263f058a0bb10e2e",
    ),
    ("XPlane", "RJSM_B05MainArc"): (
        "3f7182175d56144fbdb5b8c498bf5a2362c3b7cb70c276222b950b742a195c9e",
        "681b83fbd4678d9b29cbb3123ffd0a256e8e2eb0748968ccb69c5b1f7d0c4a08",
    ),
    ("MSFS", "RJSM_B05MainArc"): (
        "65f30f26135e17ccfa79b6e2449da2ddf26ceef05cb2e2cfb9949f859d400965",
        "7c60ee2767b88d3a5dd27439e4fc6e11ccd323ad02cfa9d3ee805ccdac29f6a6",
    ),
}


def shift(level, part, axis, plane, delta):
    obj = bpy.data.objects[f"RJSM_Terminal_{part}_LOD{level}"]
    assert not obj.parent and obj.data.users == 1
    mat = obj.matrix_basis
    inv = mat.to_3x3().inverted()
    count = 0
    for vertex in obj.data.vertices:
        value = (mat @ vertex.co)[axis]
        if (
            plane is None
            or abs(value - plane) < 0.0001
            or (plane > 0 and abs(value + plane) < 0.0001)
        ):
            offset = Vector()
            offset[axis] = delta if value > 0 else -delta
            vertex.co += inv @ offset
            count += 1
    assert count, (part, level)
    obj.data.update()


def terminal_shell(level):
    # Extend cladding within the cap overhang, bringing glazing and joints with it.
    shift(level, "HallEnd", 0, 25, 0.060)
    if level < 2:
        for part in ("SideWindows", "SideJoints"):
            shift(level, part, 0, None, 0.060)
    shift(level, "RestaurantWall", 0, -25, 0.045)
    shift(level, "EastReturn", 0, 25, 0.045)
    shift(level, "FloorSlab", 0, 25, 0.035)
    shift(level, "FloorSlab", 1, 15, 0.035)
    shift(level, "DepartureSill", 1, -15.06, 0.035)
    shift(level, "WestBay", 2, 0.542, 1.255 - 0.542)
    if level < 2:
        shift(level, "WestWindowBars", 2, 0.54, 1.23 - 0.54)


def material_uv(tile, u, v):
    # Existing Trim atlas, with the same four-metre projection as terminal/build.py.
    if tile == 1:
        return ((1.03125 + 0.9375 * u) / 4, (3.03125 + 0.9375 * v) / 4)
    if tile == 2:
        return ((1040 + 480 * u) / 2048, (1806 + 228 * v) / 2048)
    if tile == 3:
        return ((1552 + 480 * u) / 2048, (1932 + 104 * v) / 2048)
    raise ValueError(tile)


def detail_mesh(name, parts, level, refresh):
    label = f"RJSM_Terminal_{name}_LOD{level}"
    vertices = []
    faces = []
    for _, x, y, z, w, d, h in parts:
        start = len(vertices)
        vertices.extend(
            Vector((a * w / 2, b * d / 2, c * h / 2)) + Vector((x, y, z))
            for c in (-1, 1)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        )
        rings = [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            *((i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)),
        ]
        faces.extend(tuple(i + start for i in face) for face in rings)
    origin = sum(vertices, Vector()) / len(vertices)
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata([p - origin for p in vertices], [], faces)
    mesh.materials.append(bpy.data.materials["M_RJSM_Terminal_Trim"])
    uv = mesh.uv_layers.new(name="UVMap")
    for face in mesh.polygons:
        tile = parts[face.index // 6][0]
        a, b, c = face.normal
        points = []
        for index in face.vertices:
            x, y, z = vertices[index]
            if abs(c) > 0.5:
                points.append((x, y if c > 0 else -y))
            elif abs(a) > 0.5:
                points.append((y if a > 0 else -y, z))
            else:
                points.append((-x if b > 0 else x, z))
        u, v = zip(*points, strict=True)
        for loop, (s, t) in zip(face.loop_indices, points, strict=True):
            uv.data[loop].uv = material_uv(
                tile,
                (s - min(u)) / max(4, max(u) - min(u)),
                (t - min(v)) / max(4, max(v) - min(v)),
            )
    if refresh:
        obj = bpy.data.objects[label]
        old = obj.data
        assert old.users == 1
        obj.data = mesh
        bpy.data.meshes.remove(old)
        mesh.name = label
    else:
        obj = bpy.data.objects.new(label, mesh)
        bpy.data.collections[f"{10 * (level + 1)}_LOD{level}"].objects.link(obj)
    obj.location = origin


def apron_details(active_lod, refresh):
    groups = defaultdict(list)

    def box(name, *args):
        groups[name].append(args)

    for j in range(3):
        x = -12.86 - 4.48 * j
        box("WestSillFlashing", 2, x, 15.126, 1.24, 4.115, 0.286, 0.091)
        if active_lod < 2:
            box("WestHeader", 1, x, 15.111, 3.116, 4.052, 0.198, 0.093)
            for side in (-1, 1):
                box(
                    "WestReveal",
                    1,
                    x + side * 1.961,
                    15.102,
                    2.183,
                    0.093,
                    0.204,
                    1.858,
                )
            box("WestPlinth", 3, x, 15.057, 0.238, 4.473, 0.129, 0.55)
            if active_lod == 0:
                box("WestShade", 2, x, 15.13, 3.22, 4.17, 0.37, 0.108)
                box("WestDrip", 1, x, 15.297, 3.16, 4.137, 0.052, 0.064)
                for k in (-1, 0, 1):
                    box(
                        "WestPanelJoint",
                        3,
                        x + 1.31 * k,
                        15.009,
                        0.842,
                        0.024,
                        0.04,
                        0.697,
                    )
            door = 21.86 - j * 8.82
            for side in (-1, 1):
                box(
                    "ShutterGuides",
                    2,
                    door + side * 1.695,
                    15.211,
                    1.174,
                    0.129,
                    0.178,
                    2.435,
                )
                if active_lod == 0:
                    box(
                        "ShutterSeals",
                        1,
                        door + side * 1.627,
                        15.253,
                        1.19,
                        0.032,
                        0.064,
                        2.343,
                    )
            box("ShutterHoods", 3, door, 15.21, 2.427, 3.581, 0.247, 0.191)
            if active_lod == 0:
                box("ShutterHem", 2, door, 15.326, 2.349, 3.589, 0.047, 0.077)
                for dx in (-0.865, 0.865):
                    box(
                        "ShutterRecess",
                        1,
                        door + dx,
                        15.247,
                        0.366,
                        0.252,
                        0.025,
                        0.092,
                    )
                    box("ShutterPull", 2, door + dx, 15.27, 0.374, 0.198, 0.06, 0.023)
    for name, parts in groups.items():
        detail_mesh(name, parts, active_lod, refresh)


def hangar(asset, refresh):
    # Match the inner faces of the two 6.2 m wings on the 72 m facade.
    for i, part in enumerate(("Core", "Core", "Walls", "Envelope")):
        obj = bpy.data.objects[f"{asset}_{part}_LOD{i}"]
        assert not obj.parent and obj.data.users == 1
        mat = obj.matrix_basis
        for v in obj.data.vertices[:8]:
            p = mat @ v.co
            assert (
                abs(abs(p.x) - (29.8 if refresh else 30)) < 1e-5
                and min(abs(p.y + 29), abs(p.y - 25.8)) < 1e-5
            )
            p.x = 29.8 if p.x > 0 else -29.8
            v.co.x = (mat.inverted() @ p).x
        obj.data.update()
        if i < 2:
            cap = bpy.data.objects[f"{asset}_VentCap_LOD{i}"]
            matrix = cap.matrix_basis
            n = 0
            for v in cap.data.vertices:
                p = matrix @ v.co
                center = (round(p.x / 7.6 + 2.5) - 2.5) * 7.6
                if abs(abs(p.x - center) - (0.905 if refresh else 0.86)) < 1e-5:
                    if not refresh:
                        v.co.x += 0.045 if p.x > center else -0.045
                    n += 1
            assert n == 48
            cap.data.update()


def save(out):
    # Clear residual file browser paths even in unused bytes of the fixed-size fields.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b"_" * 1022
                    space.params.directory = b"//"
    for im in bpy.data.images:
        path = im.filepath
        assert path.startswith("//textures/") and not im.packed_file
        im.filepath_raw = "_" * 1022
        im.filepath_raw = path
    bpy.context.scene.render.filepath = "//renders/"
    bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=False, compress=True)


MSFS_LINK = "675e787c42b6d50f9866aff5b3382622e94bdce6b40085110455fbcb326f1b02"


def main(src, dest, fixed_link=False):
    sim = src.parent.name
    key = (sim, src.name)
    asset = "RJSM_Terminal" if src.name == "Terminal" else src.name
    model = src / (asset + ".blend")
    digest = hashlib.sha256(model.read_bytes()).hexdigest()
    ms_terminal = key == ("MSFS", "Terminal")
    if fixed_link and not ms_terminal:
        raise ValueError("--fixed-link requires MSFS/Terminal")
    fixed_link = fixed_link or (ms_terminal and digest == MSFS_LINK)
    allowed = (SOURCES[key][1], MSFS_LINK) if fixed_link else SOURCES.get(key, ())
    if not __debug__ or digest not in allowed:
        raise ValueError(f"Unexpected source {key} {digest}")
    version = (5, 3, 1) if key == ("XPlane", "Terminal") else (4, 5, 17)
    if bpy.app.version != version:
        raise ValueError(f"Expected Blender {version}")
    refresh = digest == SOURCES[key][1]
    bpy.ops.wm.open_mainfile(filepath=str(model), load_ui=False, use_scripts=False)
    dest.mkdir(parents=True)
    images = dest / "textures"
    images.mkdir()
    for image in bpy.data.images:
        if not image.filepath.startswith("//textures/") or image.packed_file:
            raise ValueError(image.filepath)
        p = Path(bpy.path.abspath(image.filepath)).resolve()
        if p.parent != src / "textures" or p.suffix != ".png":
            raise ValueError(p)
        shutil.copyfile(p, images / p.name)
    if fixed_link:
        from fixed_link import generate

        generate()
    elif src.name == "Terminal":
        for level in range(3):
            if not refresh:
                terminal_shell(level)
            apron_details(level, refresh)
    else:
        hangar(asset, refresh)
    save(dest / model.name)


if __name__ == "__main__":
    main(
        *(Path(p).resolve() for p in sys.argv[-2:]),
        fixed_link="--fixed-link" in sys.argv[1:-2],
    )
