"""B47 comparison. Local returns only. Do not infer a walkable link."""

import shutil
import sys
from pathlib import Path

import bpy
from mathutils import Vector

src, dst = map(Path, sys.argv[1:])
file = "RJSM_Terminal.blend"
assert bpy.app.version == (4, 5, 17)
bpy.ops.wm.open_mainfile(filepath=str(src / file), load_ui=False, use_scripts=False)
scene = bpy.context.scene
assert scene.get("MSFS_comparison") == "B46 / walking pending"
dst.mkdir()
shutil.copytree(src / "textures", dst / "textures")
shutil.copy2(src / "lettering.json", dst / "lettering.json")


def get(name):
    return bpy.data.objects[f"RJSM_Terminal_{name}_LOD{i}"]


def add(name, template, boxes):
    old = get(template)
    o = old.copy()
    o.name = f"RJSM_Terminal_{name}_LOD{i}"
    old.users_collection[0].objects.link(o)
    mesh = bpy.data.meshes.new(o.name)
    src = old.data
    verts = []
    faces = []
    seed = [v.co for v in src.vertices[:8]]
    ctr = sum(seed, Vector()) / 8
    for x0, x1, y0, y1, z0, z1 in boxes:
        n = len(verts)
        for v in seed:
            verts.append(
                Vector(
                    (
                        x1 if v.x > ctr.x else x0,
                        y1 if v.y > ctr.y else y0,
                        z1 if v.z > ctr.z else z0,
                    )
                )
            )
        for f in src.polygons[:6]:
            assert max(f.vertices) < 8
            faces.append([n + j for j in f.vertices])
    o.location = sum(verts, Vector()) / len(verts)
    mesh.from_pydata([v - o.location for v in verts], [], faces)
    mesh.materials.append(src.materials[0])
    layer = mesh.uv_layers.new(name="UVMap")
    for j, loop in enumerate(layer.data):
        loop.uv = src.uv_layers.active.data[j % 24].uv
    mesh.update()
    o.data = mesh


for i in range(3):
    wall = get("MSBayScreen")
    for v in wall.data.vertices:
        p = v.co + wall.location
        if p.x < 20 and p.y > 14:
            v.co.y = 10.80 - wall.location.y
    wall.data.update()
    if i < 2:
        for name in ["LobbyStiles", "LobbyRails", "LobbyGlass"]:
            o = get(name)
            for v in o.data.vertices:
                y = v.co.y + o.location.y
                if y > 11.3:
                    v.co.y -= 0.6215
                elif 10.49 < y < 10.57:
                    v.co.y -= 0.31075
            o.data.update()
    add(
        "MSBayJacket",
        "MSBayScreen",
        [
            (19.86, 19.98, 12.65, 14.765, 4.5, 7.409),
            (19.56, 19.68, 10.80, 12.65, 4.5, 7.409),
            (19.68, 19.98, 10.80, 10.92, 4.5, 7.409),
            (19.68, 19.98, 12.53, 12.65, 4.5, 7.409),
        ],
    )
    add(
        "MSBayCorner",
        "MSBaySeal",
        [(19.86, 20.12, 15, 15.12, 3.935, 4.5), (23.44, 23.70, 15, 15.12, 3.935, 4.5)],
    )
scene["MSFS_comparison"] = "B47 / walking pending"
bpy.ops.wm.save_as_mainfile(filepath=str(dst / file), relative_remap=False)
