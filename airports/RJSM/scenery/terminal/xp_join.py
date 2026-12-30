"""Close the XP lounge side in a fresh copy without altering the existing opening or floor."""

import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector

src, dst = (Path(arg).resolve() for arg in sys.argv[-2:])
file = "RJSM_Terminal.blend"
bpy.ops.wm.open_mainfile(filepath=str(src / file), load_ui=False, use_scripts=False)
if any("Gauge" in o.name or "XPSleeve" in o.name for o in bpy.data.objects):
    raise ValueError("Expected a non-gauge XP lounge without a door enclosure")


def limits(key, level):
    obj = bpy.data.objects[f"RJSM_Terminal_{key}_LOD{level}"]
    xs = [v.co.x + obj.location.x for v in obj.data.vertices]
    return round(min(xs), 3), round(max(xs), 3)


# The upstream XP-only input determines the centre. All added X dimensions
# are local design offsets from that centre, in metres.
c = round(sum(limits("XPJamb", 0)) / 2, 3)
for lod in range(3):
    if limits("XPJamb", lod) != (round(c - 1.354, 3), round(c + 1.354, 3)) or limits(
        "XPClosure", lod
    )[0] != round(c + 1.357, 3):
        raise ValueError("Unexpected XP bay geometry")
dst.mkdir()
shutil.copy2(src / "lettering.json", dst / "lettering.json")
shutil.copytree(src / "textures", dst / "textures")
uvs = [
    (1040, 1806, 480, 228),
    (528, 1552, 480, 480),
    (1582, 1040, 440, 54),
    (16, 1808, 480, 224),
    (1552, 1932, 480, 104),
]


def add(group, shapes, level):
    name = f"RJSM_Terminal_XP{group}_LOD{level}"
    obj = bpy.data.objects[f"RJSM_Terminal_XPJamb_LOD{level}"].copy()
    obj.name = name
    bpy.data.collections[f"{level + 1}0_LOD{level}"].objects.link(obj)
    verts = []
    faces = []
    tiles = []
    for tile, x1, x2, y1, y2, z1, z2 in shapes:
        assert x1 < x2 and y1 < y2 and z1 < z2
        start = len(verts)
        for z in [z1, z2]:
            for x, y in [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]:
                verts.append(Vector((round(c + x, 4), y, z)))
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


for i in range(3):
    # Side returns meet both jambs. The backing closes the sightline independently of the default facade.
    add(
        "Sleeve",
        [
            (3, -1.343, -1.153, 12.50, 14.76, 4.5, 7.409),
            (3, 1.147, 1.347, 12.50, 14.76, 4.5, 7.409),
            (3, -1.153, 1.147, 12.50, 14.76, 6.96, 7.409),
            (3, -1.343, 1.347, 12.40, 12.50, 4.5, 7.409),
        ],
        i,
    )
    add(
        "Collar",
        [
            (0, -1.252, -0.923, 14.96, 15.14, 4.5, 6.9035),
            (0, 0.867, 1.252, 14.96, 15.14, 4.5, 6.9035),
            (0, -0.923, 0.867, 14.96, 15.14, 6.66, 6.9035),
        ],
        i,
    )
    add(
        "Stops",
        [
            (1, -1.252, 1.252, 14.76, 14.79, 6.9985, 7.33),
            (1, -1.353, -1.252, 14.76, 15.24, 6.902, 6.9035),
            (1, 1.252, 1.354, 14.76, 15.24, 6.902, 6.9035),
            (1, 1.354, 1.357, 14.79, 15.21, 4.5, 6.902),
        ],
        i,
    )
    if i < 2:
        add(
            "Kick",
            [
                (1, -1.358, -1.343, 12.4, 14.395, 4.5, 4.63),
                (1, 1.347, 1.362, 12.4, 14.76, 4.5, 4.63),
                (1, -1.358, -0.982, 12.383, 12.4, 4.5, 4.63),
                (1, 0.982, 1.362, 12.383, 12.4, 4.5, 4.63),
            ],
            i,
        )

    def pair(t, u, v, a, b, z, h):
        return [(t, -v, -u, a, b, z, h), (t, u, v, a, b, z, h)]

    trim = [
        *pair(1, 0.9, 0.982, 12.265, 12.4, 4.5, 6.65),
        (1, -0.982, 0.982, 12.265, 12.4, 6.65, 6.785),
        (2, -0.9, 0.9, 12.36, 12.4, 4.5, 6.65),
    ]
    add("DoorFrame", trim, i)
    add("Leaf", pair(4, 0.009, 0.888, 12.30, 12.36, 4.517, 6.638), i)
    if i < 2:
        trim = pair(0, 0.15, 0.475, 12.278, 12.30, 5.775, 6.445) + pair(
            2, 0.18, 0.445, 12.27, 12.278, 5.807, 6.413
        )
        trim += pair(0, 0.026, 0.87, 12.29, 12.30, 4.535, 4.73)
        trim += pair(1, 0.086, 0.77, 12.238, 12.27, 5.486, 5.536)
        for x in (0.11, 0.70):
            trim += pair(0, x, x + 0.045, 12.27, 12.30, 5.466, 5.556)
        if not i:
            trim += pair(0, 0.018, 0.035, 12.282, 12.30, 4.735, 6.628)
            for z in [4.82, 5.57, 6.31]:
                trim += pair(0, 0.868, 0.9, 12.27, 12.30, z, z + 0.082)
        add("DoorDetail", trim, i)
bpy.ops.wm.save_as_mainfile(filepath=str(dst / file), relative_remap=False)
