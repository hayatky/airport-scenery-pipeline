"""Selectively replace three existing stair details in a new terminal copy."""

import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

target = sys.argv[-3]
src, dst = map(lambda s: Path(s).resolve(), sys.argv[-2:])
file = "RJSM_Terminal.blend"
if dst.exists():
    raise FileExistsError(dst)
bpy.ops.wm.open_mainfile(filepath=str(src / file), load_ui=False, use_scripts=False)
if any("Gauge" in o.name for o in bpy.data.objects):
    raise ValueError("Measurement model excluded")
if target == "xp-entry":
    if not (src / "sections.json").is_file() or not (src / "route.json").is_file():
        raise ValueError("Expected the checked XP entrance candidate")
    required = ("XPClosure", "XPPortalHeader")
elif target == "msfs-b46":
    if (
        bpy.app.version != (4, 5, 17)
        or bpy.context.scene.get("MSFS_comparison") != "B46 / walking pending"
    ):
        raise ValueError("Expected a B46 comparison scene in bpy 4.5.17")
    required = ("MSBayTop", "MSBayEast", "MSBayWest", "Baffle")
elif target == "msfs-measured":
    if bpy.app.version != (4, 5, 17):
        raise ValueError("Use isolated bpy 4.5.17 for the measured portal")
    required = ("MeasuredHead", "MeasuredEast", "MeasuredWest")
else:
    raise ValueError("Expected xp-entry, msfs-b46 or msfs-measured")
for lod in range(3):
    for key in required:
        if f"RJSM_Terminal_{key}_LOD{lod}" not in bpy.data.objects:
            raise ValueError(f"Missing {key} in LOD{lod}")
for lod in (0, 1):
    for key, count in (("StairLight", 8), ("TowerLamps", 24), ("TowerFloods", 24)):
        obj = bpy.data.objects[f"RJSM_Terminal_{key}_LOD{lod}"]
        if len(obj.data.vertices) != count:
            raise ValueError(
                f"Unexpected source or stair detail already applied: {obj.name}"
            )
dst.mkdir()
shutil.copytree(src / "textures", dst / "textures")
shutil.copy2(src / "lettering.json", dst / "lettering.json")
# Existing opaque atlas: grey metal, graphite, dark neutral pane, pale wall, zinc.
uvs = [
    (1040, 1806, 480, 228),
    (528, 1552, 480, 480),
    (1582, 1040, 440, 54),
    (16, 1808, 480, 224),
    (1552, 1932, 480, 104),
]


def replace(group, shapes, level):
    obj = bpy.data.objects[f"RJSM_Terminal_{group}_LOD{level}"]
    verts = []
    faces = []
    tiles = []
    for tile, x, y, z, w, d, h, *pitch in shapes:
        rot = Matrix.Rotation(pitch[0] if pitch else 0, 3, "Y")
        start = len(verts)
        for a, b, c in [
            (-1, -1, -1),
            (1, -1, -1),
            (1, 1, -1),
            (-1, 1, -1),
            (-1, -1, 1),
            (1, -1, 1),
            (1, 1, 1),
            (-1, 1, 1),
        ]:
            verts.append(
                Vector((x, y, z)) + rot @ Vector((w * a / 2, d * b / 2, h * c / 2))
            )
        for f in [
            (3, 2, 1, 0),
            (4, 5, 6, 7),
            (0, 1, 5, 4),
            (1, 2, 6, 5),
            (2, 3, 7, 6),
            (3, 0, 4, 7),
        ]:
            faces.append([start + k for k in f])
            tiles.append(tile)
    origin = sum(verts, Vector()) / len(verts)
    old = obj.data
    mesh = bpy.data.meshes.new("new")
    mesh.from_pydata([v - origin for v in verts], [], faces)
    mesh.materials.append(old.materials[0])
    layer = mesh.uv_layers.new(name="UVMap")
    for face, tile in zip(mesh.polygons, tiles, strict=True):
        x, y, w, h = uvs[tile]
        for loop, (a, b) in zip(
            face.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)], strict=True
        ):
            layer.data[loop].uv = ((x + w * a) / 2048, (y + h * b) / 2048)
    mesh.update()
    obj.location = origin
    obj.data = mesh
    if old.users == 0:
        bpy.data.meshes.remove(old)
    mesh.name = obj.name


for level in (0, 1):
    x = -26.10
    pane = [(2, x, -13.864, 6.99, 0.682, 0.068, 1.49)]
    for sign in (-1, 1):
        pane.extend(
            [
                (1, x + sign * 0.379, -13.917, 6.99, 0.076, 0.174, 1.49),
                (1, x, -13.917, 6.99 + sign * 0.789, 0.834, 0.174, 0.088),
            ]
        )
    pane.append((4, x, -13.975, 6.117, 0.96, 0.29, 0.08))
    if not level:
        pane.extend(
            [
                (0, x, -14.103, 6.06, 0.96, 0.034, 0.034),
                (1, x, -13.951, 7.775, 0.85, 0.266, 0.028),
            ]
        )
    replace("StairLight", pane, level)
    supports = []
    lamps = []
    for y in (-12.99, -9.74, -6.49):
        supports.extend(
            [
                (4, -27.955, y, 11.81, 0.087, 0.09, 0.40),
                (0, -28.112, y, 11.968, 0.26, 0.09, 0.078),
            ]
        )
        lamps.append((4, -28.36, y, 11.94, 0.28, 0.345, 0.237, -0.48))
        if not level:
            lamps.extend(
                [
                    (1, -28.497, y, 11.869, 0.034, 0.354, 0.26, -0.48),
                    (3, -28.517, y, 11.858, 0.014, 0.29, 0.193, -0.48),
                ]
            )
            supports.append((0, -27.955, y, 11.72, 0.275, 0.255, 0.052))
    # West face wall-mounted equipment and vertical conduit seen in the oblique photo.
    supports.extend(
        [
            (0, -28.095, -7.73, 5.71, 0.066, 0.085, 11.14),
            (4, -28.274, -5.86, 10.29, 0.418, 0.845, 0.615),
        ]
    )
    if not level:
        supports.extend(
            [
                (1, -28.496, -5.86, 10.29, 0.026, 0.744, 0.484),
                (0, -28.102, -6.82, 10.31, 0.078, 1.91, 0.06),
            ]
        )
        for k in range(5):
            supports.append((0, -28.535, -5.86, 10.08 + 0.103 * k, 0.068, 0.752, 0.035))
        for y in (-6.16, -5.56):
            supports.append((0, -28.30, y, 9.953, 0.47, 0.061, 0.059))
    replace("TowerLamps", supports, level)
    replace("TowerFloods", lamps, level)
bpy.ops.wm.save_as_mainfile(filepath=str(dst / file), relative_remap=False)
