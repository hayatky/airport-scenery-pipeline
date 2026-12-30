"""Build an editable airside slice. Coordinates are in terminal metres."""

import json
import sys
from collections import defaultdict
from functools import partial
from itertools import pairwise
from math import cos, pi, radians, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

dest = Path(sys.argv[-1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
for name in (
    "00_Reference",
    "10_LOD0",
    "20_LOD1",
    "30_LOD2",
    "40_LOD3",
    "90_QA_Helpers",
):
    scene.collection.children.link(bpy.data.collections.new(name))


def material(role):
    mat = bpy.data.materials.new(f"M_RJSM_Terminal_{role}")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = nodes.get("Principled BSDF")
    bs.inputs["Emission Strength"].default_value = 1
    for i, (key, socket) in enumerate(
        [
            ("BaseColor", "Base Color"),
            ("Roughness", "Roughness"),
            ("Metallic", "Metallic"),
            ("Normal", "Normal"),
            ("Emissive", "Emission Color"),
        ]
    ):
        tex = nodes.new("ShaderNodeTexImage")
        tex.location = (-850, 500 - i * 320)
        tex.image = bpy.data.images.load(
            str(dest / "textures" / f"T_RJSM_Terminal_{role}_{key}.png")
        )
        tex.image.filepath = "//textures/" + tex.image.name
        if key not in ("BaseColor", "Emissive"):
            tex.image.colorspace_settings.name = "Non-Color"
        source = tex.outputs["Color"]
        if key == "Normal":
            norm = nodes.new("ShaderNodeNormalMap")
            norm.location = (-465, -435)
            link(source, norm.inputs["Color"])
            source = norm.outputs["Normal"]
        if key == "BaseColor" and role == "Glass":
            mat.surface_render_method = "BLENDED"
            mat.use_backface_culling = True
            link(tex.outputs["Alpha"], bs.inputs["Alpha"])
        link(source, bs.inputs[socket])
    return mat


mats = [material(role) for role in ("Trim", "Glass")]
groups = defaultdict(lambda: ([], [], []))


def box(name, tile, x, y, z, w, d, h, angle=0, bevel=0):
    """Local boxes, baked orientation and independent connected components."""
    if bevel and name.startswith("Seat") and name.endswith(("Pad", "Back")):
        upholstered(name, tile, x, y, z, w, d, h, angle)
        return
    verts, faces, cells = groups[name]
    rot = Matrix.Rotation(radians(angle), 3, "Y")
    vs = [
        (a * w / 2, b * d / 2, c * h / 2)
        for c in (-1, 1)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    fs = [
        (3, 2, 1, 0),
        (4, 5, 6, 7),
        *((i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)),
    ]
    if active_lod < 2 and name in {
        "Fascia",
        "CurbRoof",
        "CurbFascia",
        "WestApronLip",
        "VisitorRoof",
        "StairHead",
        "StairHouse",
        "HallEnd",
        "DepartureSill",
    }:
        # Closed rings preserve shared edges around the full width of the wall.
        along_x = w >= d
        n = max(1, round(max(w, d) / 5))
        if active_lod == 1:
            n = max(1, n // 2)
        if name == "CurbRoof":
            n = 9
        vs = []
        fs = [(3, 2, 1, 0)]
        for i in range(n + 1):
            for side, up in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                a = i / n - 0.5
                if name == "CurbRoof" and 0 < i < n:
                    a = (i - 4.5) * 7.5 / w
                vs.append(
                    (w * a, d * side / 2, h * up / 2)
                    if along_x
                    else (-w * side / 2, d * a, h * up / 2)
                )
            if i:
                for j in range(4):
                    first = 4 * (i - 1) + j
                    r = 4 * (i - 1) + (j + 1) % 4
                    fs.append((first, r, r + 4, first + 4))
        fs.append(tuple(range(n * 4, n * 4 + 4)))
        tile = 66 if 2 < h < 5 else 65
    if bevel:
        bm = bmesh.new()
        bv = [bm.verts.new(v) for v in vs]
        for f in fs:
            bm.faces.new([bv[i] for i in f])
        bm.normal_update()
        bmesh.ops.bevel(
            bm,
            geom=[*bm.verts, *bm.edges],
            offset=bevel,
            segments=2 if bevel > 0.03 else 1,
            affect="EDGES",
        )
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.verts.index_update()
        vs = [v.co.copy() for v in bm.verts]
        fs = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
    start = len(verts)
    verts.extend(rot @ Vector(v) + Vector((x, y, z)) for v in vs)
    faces.extend(tuple(i + start for i in f) for f in fs)
    cells.extend([tile] * len(fs))


def trim_uv(tile, u, v):
    if tile == -1:
        return (u, v)
    if tile == 0:
        return ((16 + 480 * u) / 2048, (1808 + 224 * v) / 2048)
    if 65 <= tile <= 68:
        k = tile - 65
        return (
            (8 + 256 * (k % 2) + 240 * u) / 2048,
            (1672 - 128 * (k // 2) + 112 * v) / 2048,
        )
    if tile in (69, 70):
        return (
            (1551 + 482 * u) / 2048,
            ((533 if tile == 69 else 666) + (108 if tile == 69 else 90) * v) / 2048,
        )
    if tile == 2:
        return ((1040 + 480 * u) / 2048, (1806 + 228 * v) / 2048)
    if tile == 64:
        return ((1036 + 488 * u) / 2048, (1548 + 232 * v) / 2048)
    if tile == 3:
        return ((1552 + 480 * u) / 2048, (1932 + 104 * v) / 2048)
    if tile >= 60:
        return ((1544 + 128 * (tile - 60) + 112 * u) / 2048, (1576 + 112 * v) / 2048)
    if tile >= 56:
        return ((1547 + 490 * u) / 2048, (1872 - 54 * (tile - 56) + 42 * v) / 2048)
    if tile == 11:
        tile = 4
    if tile == 53:
        return ((1552 + 478 * u) / 2048, (1126 + 264 * v) / 2048)
    if tile == 52:
        return ((1551 + 482 * u) / 2048, (775 + 234 * v) / 2048)
    if tile == 6:
        tile = 31
    if tile == 7:
        return ((1582 + 440 * u) / 2048, (1040 + 54 * v) / 2048)
    if tile == 10:
        return ((1546 + 18 * u) / 2048, (1506 + 18 * v) / 2048)
    if tile >= 48:
        i = tile - 48
        return (
            (1032 + i % 2 * 256 + 240 * u) / 2048,
            (776 - i // 2 * 256 + 240 * v) / 2048,
        )
    if tile >= 40:
        return ((1037 + 486 * u) / 2048, (1478 - 64 * (tile - 40) + 51 * v) / 2048)
    if tile == 14:
        tile = 16
    if tile == 15:
        return ((1552 + 480 * u) / 2048, (131 + 353 * v) / 2048)
    if tile == 13:
        return ((1580 + 420 * u) / 2048, (24 + 56 * v) / 2048)
    if tile >= 32:
        return ((524 + 488 * u) / 2048, (442 - (tile - 32) * 80 + 60 * v) / 2048)
    if tile >= 16:
        i = tile - 16
        return (
            (1032 + (i % 4) * 128 + 112 * u) / 2048,
            (392 - i // 4 * 128 + 112 * v) / 2048,
        )
    return (
        (tile % 4 + 0.03125 + 0.9375 * u) / 4,
        (3 - tile // 4 + 0.03125 + 0.9375 * v) / 4,
    )


def finish(level):
    lod = bpy.data.collections[f"{10 * (level + 1)}_LOD{level}"]
    lod.hide_render = lod.hide_viewport = level != 0
    for name, (verts, faces, cells) in groups.items():
        label = f"RJSM_Terminal_{name}_LOD{level}"
        mesh = bpy.data.meshes.new(label)
        origin = sum(verts, Vector()) / len(verts)
        mesh.from_pydata([v - origin for v in verts], [], faces)
        glass = cells[0] == -1
        assert all((i == -1) == glass for i in cells)
        mesh.materials.append(mats[int(glass)])
        uv = mesh.uv_layers.new(name="UVMap")
        for face, tile in zip(mesh.polygons, cells, strict=True):
            a, b, c = face.normal
            if (
                name in {"ReclaimSkirt", "ReclaimRim", "ReclaimLip"}
                and face.index % 4 in (1, 3)
                and face.index >= 2
            ):
                face.use_smooth = True
            soft = (
                level == 0
                and name.startswith("Seat")
                and name.endswith(("Pad", "Back"))
            )
            if soft:
                face.use_smooth = True
            project = (
                (lambda v, c=c: (v.x, v.y if c > 0 else -v.y))
                if abs(c) >= max(abs(a), abs(b))
                else (lambda v, a=a: (v.y if a > 0 else -v.y, v.z))
                if abs(a) > abs(b)
                else (lambda v, b=b: (-v.x if b > 0 else v.x, v.z))
            )
            pts = [project(verts[i]) for i in face.vertices]
            u, v = zip(*pts, strict=True)
            width, height = max(u) - min(u), max(v) - min(v)
            if tile in (12, 13, 32, 33, 34, 35, 36, 37, 53) and not (
                abs(a) > 0.98 if name in {"ExitFace", "Display"} else abs(b) > 0.98
            ):
                tile = 1 if tile != 37 else 0
            if 40 <= tile <= 47 and not (
                abs(a) > 0.98
                if name in {"ToiletBlade", "DepartBlade", "RentalBlade", "ExitBlade"}
                else abs(b) > 0.98
            ):
                tile = 1
            if (56 <= tile <= 59 or tile == 64) and abs(b) < 0.98:
                tile = 1
            if tile in (65, 66) and abs(c) > 0.5:
                tile = 0
            if name == "CurbRoof" and level < 2 and b < -0.9:
                tile = 69
            if name == "HallEnd" and a * verts[face.vertices[0]].x < 0:
                tile = 0
            if name in {"Departure", "Arrival", "AirportName"} and abs(b) < 0.98:
                tile = 2
            if name.startswith("Letters") and b < 0.95:
                tile = 2
            stretch = tile in (8, 9, 12, 13, -1) or tile >= 16
            for loop, (s, t) in zip(face.loop_indices, pts, strict=True):
                fu = (s - min(u)) / (width if stretch else max(width, 4))
                fv = (t - min(v)) / (height if stretch else max(height, 4))
                if soft:
                    if face.index % 46 >= 36 and face.index % 46 in (36, 41):
                        fu = 0.015 + 0.97 * fu
                        fv = 0.015 + 0.97 * fv
                    else:
                        fu = 0.21 + 0.58 * fu
                        fv = 0.21 + 0.58 * fv
                if tile == -1:
                    exterior = name in {
                        "ApronGlass",
                        "LobbyEntrance",
                        "StreetGlass",
                        "AutomaticGlass",
                        "DiningGlass",
                        "DeckDoors",
                    }
                    uv.data[loop].uv = (
                        (268 if exterior else 12) / 512 + 232 * fu / 512,
                        (12 + 488 * fv) / 512,
                    )
                elif tile == 54:
                    center = 16.65 if s > 0 else -16.65
                    uv.data[loop].uv = (
                        (1548 + 100 * (s - center + 1.2)) / 2048,
                        (1423 + 60 * fv) / 2048,
                    )
                elif tile == 55:
                    uv.data[loop].uv = (
                        (
                            1805
                            + (221 if level == 3 else (t - min(v)) * 40 / 0.3)
                            * (fv if level == 3 else 1)
                        )
                        / 2048,
                        (
                            (1420 + 13 * (1 - fu))
                            if level == 3
                            else (1448 + 40 * (1 - fu))
                        )
                        / 2048,
                    )
                else:
                    uv.data[loop].uv = trim_uv(tile, fu, fv)
        obj = bpy.data.objects.new(label, mesh)
        obj.location = origin
        lod.objects.link(obj)
    groups.clear()


# s runs west from the fixed passage centreline, t south from apron wall.
here = Path(__file__).resolve().parent
layout = json.loads((here.parents[1] / "layout.json").read_text())["terminal"]
placement = json.loads((here / "manifest.json").read_text())["placement"]
assert (layout["lat"], layout["lon"], layout["heading_deg"]) == (
    placement["lat"],
    placement["lon"],
    placement["heading"],
)
gx, gy, floor = layout["jetway"]["opening_local_m"]
px, py, pz = layout["jetway"]["pivot_local_m"]
assert gx == px and floor == pz
length = py - gy


def add_part(level, name, tile, s, t, z, w, d, h, angle=0, bevel=0):
    if level == 2 and name in {
        "LinkJoint",
        "LinkWindows",
        "LinkRail",
        "LinkSeam",
        "ApronServicePanes",
        "Recesses",
        "Carpet",
        "LobbyGlass",
        "Diffusers",
        "CanopyBearers",
        "ClockBody",
        "Shoe",
        "Counter",
        "Monitor",
        "Display",
        "QueuingPier",
        "Reader",
        "ExitFace",
        "ExitHousing",
        "AirReturn",
        "CorridorDado",
        "Plinth",
        "Headstock",
        "ShadeRail",
    }:
        return
    if level >= 1 and name.startswith("Seat"):
        if level >= 2 or bevel in (0.021, 0.024) or (name.endswith("Rail") and w < 0.5):
            return
        bevel = 0
    if level >= 2 and name in {
        "ServiceSills",
        "ServiceLintels",
        "Fanlights",
        "InnerSills",
        "Shoe",
        "Reader",
        "ExitHangers",
        "Recesses",
        "LobbyStiles",
        "LobbyRails",
        "Sills",
        "Drip",
        "Skirting",
        "MonitorPost",
        "ColumnLining",
    }:
        return
    box(
        name,
        tile,
        gx - s,
        gy - t,
        floor + z,
        w,
        d,
        h,
        angle,
        bevel if level == 0 else 0,
    )


pitch = 2.56
count = 11
start = 3.35
end = start + count * pitch
left = -3.0
centre = (left + end) / 2
span = end - left


def build(level):
    global active_lod
    active_lod = level
    part = partial(add_part, level)
    if level == 3:
        distance()
        finish(level)
        return
    if level == 2:
        part("Floor", 5, centre, 4.8, -0.01, span, 9.6, 0.02)
    part("Foundation", 14, centre, 4.8, -floor / 2 - 0.47, span, 9.6, floor + 0.66)
    part("ApronPlinth", 3, centre, -0.045, 0.015 - floor, span, 0.12, 0.38)
    part("FloorSlab", 0, centre, 4.8, -0.105, span, 9.6, 0.17)
    part("ApronBeam", 0, (end + 1.35) / 2, -0.04, 0.35, end - 1.35, 0.36, 0.76)
    part("Fascia", 0, centre, 0, 3.34, span, 0.47, 1.02)
    part("Roof", 3, centre, 4.8, 3.236, span, 9.16, 0.40)
    part("Coping", 2, centre, 0, 3.86, span + 0.06, 0.57, 0.082)
    part("Drip", 1, centre, -0.24, 2.88, span, 0.09, 0.048)
    part("Ceiling", 4, centre, 4.8, 2.974, span, 9.6, 0.13)
    for i in range(9):
        t = left + (i + 0.5) * span / 9
        part(
            "LobbyWall",
            [17, 24, 4, 24, 4, 17, 11, 0, 0][i],
            t,
            9.5,
            1.46,
            span / 9,
            0.17,
            2.92,
        )
    if level < 2:
        for s in (8.47, 13.59):
            part("FireCabinet", 11, s, 0.724, 0.391, 0.46, 0.284, 0.781)
            part("FireCabinetBadge", 10, s, 0.87, 0.59, 0.23, 0.014, 0.058)
        for s in (7.13, 14.63, 22.13):
            part("MapCases", 2, s, 9.36, 1.54, 1.63, 0.103, 1.1)
            part("MapBacking", 11, s, 9.3, 1.54, 1.54, 0.025, 1.01)
            part("MapTitle", 15, s, 9.28, 1.94, 1.42, 0.019, 0.12)
            for i in range(4):
                part(
                    "Leaflets",
                    [8, 9, 3, 15][i],
                    s - 0.52 + i * 0.343,
                    9.27,
                    1.47,
                    0.285,
                    0.023,
                    0.65,
                )
        for s in (10.85, 18.34):
            part("SecurityPosts", 1, s, 9.28, 1.28, 2.28, 0.08, 2.56)
            for k in (-1, 1):
                part("SecurityDoors", 15, s + k * 0.553, 9.22, 1.24, 1.04, 0.08, 2.36)
                part("DoorLite", 11, s + k * 0.553, 9.17, 1.61, 0.91, 0.031, 1.29)
                part("KickPlate", 2, s + k * 0.553, 9.165, 0.18, 0.91, 0.041, 0.22)
                part("DoorPull", 1, s + k * 0.114, 9.121, 1.05, 0.043, 0.071, 0.33)
        for s in (26.7, 27.93):
            part("Drinks", 11, s, 8.94, 0.92, 1.18, 0.86, 1.84, 0, 0.035)
            part("DrinksPanel", 6, s, 8.49, 1.29, 1.06, 0.05, 0.89)
            for row in range(3):
                part("DrinksShelf", 2, s, 8.435, 0.887 + row * 0.28, 1.01, 0.11, 0.049)
                for j in range(9):
                    part(
                        "Bottles",
                        (3, 8, 9, 15)[(j + row) % 4],
                        s - 0.44 + j * 0.11,
                        8.438,
                        1.004 + row * 0.28,
                        0.074,
                        0.072,
                        0.18,
                    )
            part("CollectionSlot", 7, s, 8.482, 0.26, 0.81, 0.07, 0.18)
        for z in (0.54, 0.68):
            part("DeskStripes", 3, 3.728, 2.65, z, 0.032, 1.04, 0.028)
        part("GateSign", 2, 3.721, 2.65, 0.61, 0.025, 0.91, 0.108)
        part("ClockBody", 2, 11.89, 4.31, 2.694, 0.21, 0.395, 0.392)
        part("ClockFace", 11, 12.0, 4.31, 2.694, 0.024, 0.36, 0.36)
        part("ClockHands", 7, 12.017, 4.36, 2.694, 0.015, 0.118, 0.016)
        part("ClockHands", 7, 12.018, 4.31, 2.746, 0.015, 0.016, 0.15)

    part("Skirting", 7, centre, 9.39, 0.065, span, 0.06, 0.13)
    for i in range(9):
        for j in range(3):
            part(
                "Carpet",
                5,
                left + span / 9 * (i + 0.5),
                1.6 + j * 3.2,
                -0.01,
                span / 9,
                3.2,
                0.02,
            )
    for i in range(count + 1):
        s = start + i * pitch
        part("Piers", 0, s, 0, 1.78, 0.78, 0.39, 2.12)
        part("ColumnLining", 24, s, 0.39, 1.45, 0.75, 0.4, 2.9)
        part("Shoe", 7, s, 0.405, 0.065, 0.77, 0.4, 0.13)
        if i == count:
            break
        s += pitch / 2
        w = pitch - 0.78
        part("Sills", 2, s, -0.035, 0.735, w, 0.54, 0.064)
        if i >= 7:
            part("Sunshades", 1, s, 0.185, 1.80, w - 0.028, 0.035, 2.06)
            part("ShadeRail", 2, s, 0.199, 0.784, w, 0.056, 0.045)
        part("ApronGlass", -1, s, 0.082, 1.798, w - 0.07, 0.012, 2.07)
        for offset in (-w / 2 + 0.035, w / 2 - 0.035):
            part("Jambs", 1, s + offset, 0.034, 1.796, 0.085, 0.204, 2.076)
        for z in (0.805, 2.36, 2.79):
            part("Transoms", 1, s, 0.02, z, w - 0.125, 0.18, 0.085)
        for offset in (-w / 6, w / 6):
            part("Fanlights", 1, s + offset, 0.02, 2.576, 0.06, 0.145, 0.352)
        part("InnerSills", 11, s, 0.26, 0.75, w, 0.34, 0.065)
        part("ApronServiceFrame", 1, s, -0.018, -1.54, 1.89, 0.082, 0.68)
        for k in (-1, 0, 1):
            part(
                "ApronServicePanes", 15, s + 0.60 * k, -0.065, -1.54, 0.56, 0.021, 0.56
            )
        part("ServiceSills", 2, s, -0.08, -1.915, 1.98, 0.25, 0.058)
        part("ServiceLintels", 0, s, -0.155, -1.14, 2.04, 0.39, 0.105)
        for j in range(3):
            t = 1.7 + j * 3.08
            part("Recesses", 7, s, t, 2.899, 0.225, 1.87, 0.026)
            part("Diffusers", 31, s, t, 2.881, 0.167, 1.79, 0.018)
    # Clear portal at t=0. Open edges for the next building sections.
    part("PortalEast", 0, -2.16, 0, 1.42, 1.68, 0.42, 2.84)
    part("PortalWest", 0, 2.35, 0, 1.42, 2.02, 0.42, 2.84)
    part("PortalHeader", 0, 0, 0, 2.68, 2.7, 0.42, 0.38)

    part("GatePartition", 4, -1.45, 3, 1.45, 0.18, 6, 2.9)
    part("QueuingPier", 4, 3.35, 3.7, 1.45, 0.74, 0.65, 2.9)
    part("Counter", 11, 3.31, 2.65, 0.485, 0.81, 1.28, 0.97)
    part("CounterTop", 7, 3.31, 2.65, 1, 0.89, 1.36, 0.06)
    part("Reader", 7, 3.56, 2.65, 1.17, 0.17, 0.38, 0.28, 0, 0.028)
    part("Monitor", 7, 3.4, 2.65, 2.26, 0.105, 1.23, 0.72)
    part("Display", 12, 3.457, 2.65, 2.26, 0.012, 1.17, 0.658)
    part("MonitorPost", 2, 3.4, 2.65, 2.76, 0.06, 0.06, 0.30)
    for t in (4.47, 6.19, 7.91):
        part("LobbyGlass", -1, 2.2, t, 1.45, 0.015, 1.71, 2.89)
        for z in (0.05, 1.04, 2.16, 2.86):
            part("LobbyRails", 1, 2.2, t, z, 0.12, 1.72, 0.075)
        for dt in (-0.86, 0):
            part("LobbyStiles", 1, 2.2, t + dt, 1.45, 0.11, 0.063, 2.9)
    part("LobbyStiles", 1, 2.2, 8.77, 1.45, 0.11, 0.063, 2.9)
    part("ExitHousing", 11, 9.7, 4.3, 2.52, 0.13, 0.64, 0.29)
    part("ExitFace", 13, 9.77, 4.3, 2.52, 0.016, 0.594, 0.244)
    for k in (-1, 1):
        part("ExitHangers", 2, 9.7, 4.3 + k * 0.22, 2.786, 0.018, 0.018, 0.25)
    for i in range(8):
        s = 6 + i * 2.5
        for j, t in enumerate((2.38, 6.46)):
            row = f"Seat{i + 1}{'A' if not j else 'B'}"
            part(row + "Rail", 7, s, t, 0.292, 0.18, 2.54, 0.095)
            for offset in (-0.94, 0.94):
                part(row + "Feet", 7, s, t + offset, 0.163, 0.11, 0.07, 0.273)
                part(row + "Feet", 2, s, t + offset, 0.046, 1.09, 0.09, 0.052, 0, 0.018)
                for k in (-1, 1):
                    part(
                        row + "Feet",
                        7,
                        s + 0.47 * k,
                        t + offset,
                        0.012,
                        0.087,
                        0.085,
                        0.024,
                    )
            for k in (-1, 1):
                tile = (
                    (9, 9, 9, 8, 8, 9, 9, 8)[i]
                    if k == 1
                    else (9, 9, 8, 8, 8, 8, 9, 9)[i]
                )
                for q in range(4):
                    y = t + (q - 1.5) * 0.616
                    part(
                        row + "Pad",
                        tile,
                        s + k * 0.345,
                        y,
                        0.4,
                        0.54,
                        0.59,
                        0.112,
                        -4 * k,
                        0.046,
                    )
                    part(
                        row + "Back",
                        tile,
                        s + k * 0.15,
                        y,
                        0.661,
                        0.108,
                        0.59,
                        0.538,
                        14 * k,
                        0.05,
                    )
                    part(
                        row + "Pad",
                        tile,
                        s + k * 0.34,
                        y,
                        0.456,
                        0.44,
                        0.493,
                        0.047,
                        -4 * k,
                        0.021,
                    )
                    part(
                        row + "Back",
                        tile,
                        s + k * 0.202,
                        y,
                        0.67,
                        0.054,
                        0.49,
                        0.424,
                        14 * k,
                        0.024,
                    )
                    part(
                        row + "Rail",
                        7,
                        s + k * 0.266,
                        y,
                        0.322,
                        0.45,
                        0.07,
                        0.059,
                        -4 * k,
                    )
    if level < 2:
        # Rows facing the aisle sit between transverse banks at the ends.
        for i in (3, 4, 5, 6):
            for suffix, t in (("A", 2.38), ("B", 6.46)):
                origin = Vector((gx - 6 - i * 2.5, gy - t, 0))
                rot = Matrix.Rotation(pi / 2, 3, "Z")
                for name, (verts, _, _) in groups.items():
                    if name.startswith(f"Seat{i + 1}{suffix}"):
                        verts[:] = [origin + rot @ (v - origin) for v in verts]
    # The light-coloured canopy returns under the bridge. Keep the passage clear.
    if level < 2:
        for i in range(6):
            part("WallWash", 18, start + pitch * 2 * i, -0.029, -2.7, 0.36, 0.067, 3.37)
    if level < 2:
        for j in range(6):
            s = start + pitch * 2 * j + 1.14
            part("WarmEdge", 52, s, -6.447, -0.719, 4.36, 0.017, 0.184)
            part("WarmSoffit", 52, s, -4.948, -0.813, 4.93, 2.91, 0.024)
        for j in range(9):
            x = -30 + j * 7.5
            box("StreetWash", 70, x, -18.51, 2.953, 6.3, 3.54, 0.039)
    part("Canopy", 3, centre, -3.2, -0.68, span, 6.4, 0.23)
    part("CanopyEdge", 2, centre, -6.393, -0.70, span, 0.075, 0.31)
    part("CanopyShadow", 1, centre, -6.435, -0.64, span, 0.014, 0.058)
    if level < 2:
        for i in range(47):
            part(
                "CanopyStandingSeams",
                3,
                left + 0.4 + i * 0.734,
                -3.32,
                -0.552,
                0.034,
                6.13,
                0.039,
            )
        for s in (3.35, 13.59, 23.83):
            part("Downpipes", 2, s, -0.22, -2.46, 0.111, 0.111, 4.22)
        for i in range(3):
            s = 0.14 + i * 8.82
            part("BayDoors", 18, s, -0.081, -3.26, 3.53, 0.18, 2.55)
            for j in range(13):
                part("Shutter", 25, s, -0.2, -4.319 + j * 0.171, 3.28, 0.082, 0.158)
            part("ShutterLip", 1, s, -0.20, -4.434, 3.34, 0.105, 0.096)
    for i in range(6):
        s = start + i * pitch * 2
        part("CanopyLegs", 18, s, -5.85, -2.68, 0.16, 0.16, 3.86)
        part("CanopyBearers", 17, s, -3.17, -0.89, 0.116, 6.34, 0.22)
        if level < 2:
            part("CanopyStrip", 31, s + 1.14, -5.84, -0.934, 1.25, 0.33, 0.12)
            part("CanopyLightCase", 2, s + 1.14, -5.84, -0.837, 1.34, 0.384, 0.096)
            part("UnderLight", 52, s + 1.14, -5.82, -0.806, 2.79, 1.04, 0.018)
    # Return at the cut edge to prevent sky leaking through the last bay.
    part("WestReturn", 4, end - 0.07, 4.9, 1.45, 0.14, 9.34, 2.90)
    part("EastReturn", 0, left + 0.07, 4.9, 1.45, 0.14, 9.34, 2.90)
    part("RoomBulkhead", 4, centre, 8.16, 2.73, span, 0.57, 0.45)
    for i in range(13):
        part("AirReturn", 7, -0.1 + i * 2.4, 7.86, 2.71, 0.24, 0.032, 0.077)
    # Tighten the portal up to the soffit, with a flush join at the floor.
    part("DoorReveal", 1, 0, 0, 2.434, 2.67, 0.46, 0.12)
    for k in (-1, 1):
        part("DoorJamb", 1, 1.275 * k, 0, 1.19, 0.095, 0.46, 2.38)
    if level < 3:
        part("CorridorFloor", 5, 0, -length / 2, -0.015, 2.8, length, 0.03)
        part("CorridorCeiling", 4, 0, -length / 2, 2.508, 2.8, length, 0.024)
        for k in (-1, 1):
            part("CorridorDado", 11, 1.364 * k, -length / 2, 1.22, 0.021, length, 2.45)
    part("LinkSlab", 0, 0, -length / 2, -0.17, 3.08, length, 0.28)
    part("LinkRoof", 2, 0, -length / 2, 2.61, 3.18, length, 0.18)
    for k in (-1, 1):
        part("LinkShell", 0, k * 1.45, -length / 2, 1.26, 0.16, length, 2.52)
        if level < 3:
            for z in (0.4, 1.4, 2.41):
                part("LinkSeam", 3, k * 1.535, -length / 2, z, 0.022, length, 0.024)
            for i in range(10):
                t = -(i + 0.5) * length / 10
                part("LinkJoint", 3, k * 1.535, t, 1.26, 0.021, 0.025, 2.52)
                part("LinkWindows", 1, k * 1.55, t, 1.65, 0.038, 0.47, 1.27)
                part("LinkLights", 15, k * 1.577, t, 1.65, 0.023, 0.36, 1.16)
            for i in range(6):
                part(
                    "LinkRail",
                    2,
                    k * 1.32,
                    -(i + 0.5) * length / 6,
                    0.88,
                    0.045,
                    length / 6,
                    0.05,
                )
    for i in range(3):
        t = -(length - 1.5 - i * 10.7)
        for k in (-1, 1):
            part("Trestle", 0, k * 1.07, t, -2.36, 0.2, 0.22, 4.34)
            part("Plinth", 14, k * 1.07, t, -floor + 0.08, 0.53, 0.54, 1.2)
            if level < 2:
                part("Brace", 0, 0, t + k * 0.128, -2.19, 0.117, 0.111, 4.03, k * 32)
        part("Headstock", 3, 0, t, -0.39, 3.06, 0.39, 0.22)
    if level < 2:
        for i in range(10):
            part(
                "CorridorLamps", 6, 0, -(i + 0.5) * length / 10, 2.50, 0.17, 1.22, 0.034
            )
    if level == 2:
        for i in range(8):
            for t in (2.38, 6.46):
                part("Benches", 8 + i % 2, 6 + i * 2.5, t, 0.59, 0.47, 2.45, 0.66)
    landside(level)
    sign(level)
    finish(level)


def sign(level):
    # Front is +Y. The reader's right runs towards -X.
    strokes = {
        "M": [(0, 0), (0, 1), (0.52, 0.22), (1.04, 1), (1.04, 0)],
        "I": [(0, 0), (0, 1)],
        "S": [
            (0.89, 0.87),
            (0.79, 1),
            (0.12, 1),
            (0, 0.89),
            (0, 0.62),
            (0.12, 0.51),
            (0.76, 0.49),
            (0.89, 0.38),
            (0.89, 0.12),
            (0.76, 0),
            (0.12, 0),
            (0, 0.13),
        ],
        "A": [(0, 0), (0.42, 1), (0.57, 1), (0.99, 0)],
        "W": [(0, 1), (0.26, 0), (0.61, 0.86), (0.96, 0), (1.22, 1)],
    }
    # Public deck photographs show the letters on the plant room wall.
    cursor = -4.57
    for i, ch in enumerate("MISAWA"):
        path = strokes[ch]
        label = f"Letters{i + 1}{ch}"
        letter_strip(label, cursor, path)
        if ch == "A":
            box(label, 10, -cursor - 0.648, 3.335, 10.806, 0.82, 0.222, 0.174)
        cursor += max(p[0] for p in path) * 1.31 + 0.394


def letter_strip(name, cursor, path):
    """Miter the sign strokes to avoid overlapping luminous faces."""
    points = [Vector((-cursor - 1.31 * x, 10.40 + 1.16 * z)) for x, z in path]
    normals = [Vector((a.y - b.y, b.x - a.x)).normalized() for a, b in pairwise(points)]
    verts, faces, cells = groups[name]
    bm = bmesh.new()
    prev = []
    for i, p in enumerate(points):
        n = normals[max(0, i - 1)]
        m = normals[min(i, len(normals) - 1)]
        offset = (n + m) * (0.087 / (1 + n.dot(m)))
        ring = [
            bm.verts.new((q.x, y, q.y))
            for q, y in (
                (p - offset, 3.23),
                (p + offset, 3.23),
                (p + offset, 3.45),
                (p - offset, 3.45),
            )
        ]
        if not prev:
            bm.faces.new(ring)
        else:
            for j in range(4):
                bm.faces.new([prev[j - 1], prev[j], ring[j], ring[j - 1]])
        prev = ring
    bm.faces.new(prev)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.verts.index_update()
    verts.extend(v.co.copy() for v in bm.verts)
    faces.extend(tuple(v.index for v in f.verts) for f in bm.faces)
    cells.extend([10] * len(bm.faces))
    bm.free()


def lettering(level):
    data = json.loads((dest / "lettering.json").read_text())
    for idx, (label, x, y, z, w, h, tile) in enumerate(
        [
            ("三沢空港", -2.55, -13.79, 10.46, 9.12, 1.49, 22),
            ("出発 DEPARTURE", -12.45, -20.48, 4.33, 9.58, 0.84, 20),
            ("到着 ARRIVAL", 17.41, -20.48, 4.33, 7.94, 0.84, 21),
        ]
    ):
        if level >= 2:
            box("CurbSigns", 33 + idx, x, y, z, w, 0.14, h)
            continue
        pieces = data[label]
        xv = [a for vs, _ in pieces for a, b, c in vs]
        zv = [b for vs, _ in pieces for a, b, c in vs]
        lo, hi = min(xv), max(xv)
        bottom, top = min(zv), max(zv)
        verts, faces, cells = groups[("AirportName", "Departure", "Arrival")[idx]]
        for vs, fs in pieces:
            offset = len(verts)
            verts.extend(
                Vector(
                    (
                        x + w * ((a - lo) / (hi - lo) - 0.5),
                        y + c * 0.164,
                        z + h * ((b - bottom) / (top - bottom) - 0.5),
                    )
                )
                for a, b, c in vs
            )
            faces.extend(tuple(i + offset for i in f) for f in fs)
            cells.extend([tile] * len(fs))
        if idx:
            for dz in (-0.29, 0.29):
                box("CurbSignRails", 2, x, y + 0.183, z + dz, w + 0.12, 0.065, 0.045)
            for j in range(6):
                box(
                    "CurbSignAnchors",
                    2,
                    x + (j - 2.5) * w * 0.185,
                    y + 0.183,
                    z - 0.206,
                    0.054,
                    0.054,
                    0.69,
                )


def sidewalk(level):
    # Ground F, CrossDeparture and CrossArrival. Four inset regions, no overlay.
    xs = [-33, -17.85, -16.8, -16.5, -15.45, 15.45, 16.5, 16.8, 17.85, 33]
    ys = [-20.864, -20.78, -20.18, -15.08, -14.94]
    if level < 3:
        xs = sorted(xs + [i * 2 for i in range(-16, 17) if abs(i) != 8])
        ys = sorted([*ys, -18.68, -17.18, -15.68])
    n = len(xs)
    verts, faces, cells = groups["Walk"]
    for y in ys:
        verts.extend(Vector((x, y, 0.13 - (y + 20.864) * 0.0165 / 5.924)) for x in xs)
    for row in range(len(ys) - 1):
        for col, (left, right) in enumerate(pairwise(xs)):
            a = row * n + col
            faces.append((a, a + 1, a + n + 1, a + n))
            dx = abs(abs((left + right) / 2) - 16.65)
            if row == 1 and dx < 1.2:
                cells.append(54)
            elif 2 <= row < len(ys) - 2 and dx < 0.15:
                cells.append(55)
            else:
                cells.append(14 if row == 0 else 23)
    k = len(verts)
    border = [
        *range(n),
        *range(2 * n - 1, k - n, n),
        *range(k - 1, k - n - 1, -1),
        *range(k - 2 * n, 0, -n),
    ]
    verts.append(Vector((0, -17.9, -0.044)))
    verts.extend(Vector((*verts[i].xy, -0.044)) for i in border)
    for i, a in enumerate(border):
        j = (i + 1) % len(border)
        faces.extend([(a, i + k + 1, j + k + 1, border[j]), (k, j + k + 1, i + k + 1)])
        cells.extend([14, 14])


def distance():
    box("DistantPlant", 0, 0, -0.31, 10.06, 11.14, 7.12, 3.82)
    box("Envelope", 0, 0, 0, 3.79, 50, 30, 9.18)
    box("West", 0, -26.48, -9.28, 5.69, 3.16, 9.1, 11.71)
    box("Penthouse", 0, -10.12, -8.72, 9.75, 26, 9.84, 2.88)
    box("Curb", 0, 0, -17.81, 3.49, 66, 5.86, 0.83)
    box("ApronCanopy", 3, 0, 18.2, 3.82, 50, 6.4, 0.23)
    box("Passage", 0, gx, gy + length / 2, 5.7, 3.1, length, 3.01)
    for y in (22.1, 32.8, 43.5):
        box("LinkPiers", 3, gx, y, 2.03, 1.38, 0.32, 4.32)
    sidewalk(3)
    box("North", 25, 9.69, 15.04, 6.27, 17.14, 0.12, 2.07)
    box("North", 15, -4.39, 15.04, 6.27, 9.46, 0.12, 2.07)
    for i in range(6):
        box("ApronPosts", 18, 18.65 - i * 5.12, 20.85, 1.82, 0.19, 0.19, 3.86)
    box("DistantBays", 18, 13.04, 15.04, 1.29, 21.17, 0.12, 2.55)
    box("DistantLink", 0, -23.6, -9.2, 9.71, 3.28, 8.82, 3.1)
    box("South", 37, -3, -15.09, 6.1, 37, 0.22, 2.76)
    box("WestWindows", 15, -17.34, 15.09, 6.23, 12.94, 0.22, 2.07)
    box("WestLighting", 25, -17.4, 15.08, 1.82, 13, 0.19, 2.58)
    box("DoorBand", 15, 0, -15.06, 1.52, 49, 0.18, 2.81)
    box("NameBoard", 32, 0, 3.36, 10.94, 11, 0.22, 1.53)
    for i in range(9):
        box("Piers", 0, -30 + i * 7.5, -20, 1.64, 0.31, 0.31, 3.5)
    lettering(3)


def landside(level):
    # Existing apron slice extends from x=-9.51 to 25 and from y=5.4 to 15.
    west = gx - end
    half = (west + 25) / 2
    cx = west - half
    box("RestaurantBase", 14, cx, 10.2, 1.85, half * 2, 9.6, 5.3)
    box("WestApron", 3, cx, 18.2, 3.82, half * 2, 6.4, 0.23)
    box("RestaurantRoof", 3, cx, 10.2, 7.69, half * 2, 9.6, 0.63)
    box("WestApronLip", 0, cx, 15, 7.84, half * 2, 0.47, 1.02)
    box("WestSill", 0, cx, 15, 4.836, half * 2, 0.41, 0.79)
    box("RestaurantWall", 0, -24.86, 10.2, 5.98, 0.28, 9.6, 3.0)
    box("RestaurantBack", 0, cx, 5.5, 5.92, half * 2, 0.17, 2.84)
    box("RestaurantFloor", 5, cx, 10.2, 4.51, half * 2, 9.6, 0.02)
    box("CornerEnd", 0, -24.61, 15, 6.28, 0.78, 0.412, 2.14)
    box("WestEdge", 2, cx, 21.392, 3.79, half * 2, 0.074, 0.31)
    box("WestRim", 2, cx, 15, 8.36, half * 2, 0.58, 0.082)
    box("WestEnd", 0, west - 1.01, 15, 6.28, 2.02, 0.41, 2.14)
    for j in range(3):
        x = -12.86 - j * 4.48
        box("DiningGlass", -1, x, 14.985, 6.28, 3.98, 0.025, 2.13)
        box("DiningPier", 0, x - 2.19, 15, 6.28, 0.52, 0.42, 2.17)
        if j == 0:
            box("DiningPier", 0, x + 2.09, 15, 6.28, 0.45, 0.42, 2.17)
        box("WestBay", 26, x, 15.02, 1.842, 3.96, 0.094, 2.6)
        box("WestLeg", 17, x + 1.94, 20.85, 1.72, 0.18, 0.18, 3.81)
        box("WestStrip", 31, x, 20.78, 3.55, 1.74, 0.32, 0.17)
        box("WestStripCase", 2, x, 20.78, 3.658, 1.91, 0.38, 0.104)
        if level == 0:
            for rib in range(7):
                box(
                    "WestRibs",
                    3,
                    x - 2.1 + rib * 0.64,
                    18.25,
                    3.947,
                    0.034,
                    6.18,
                    0.039,
                )
        if level < 2:
            for dz in (5.255, 7.295):
                box("DiningFrame", 1, x, 15.027, dz, 4.05, 0.18, 0.092)
            for dx in (-1.91, 0, 1.91):
                box("DiningFrame", 1, x + dx, 15.037, 6.29, 0.068, 0.145, 2.1)
            for k in (-1, 0, 1):
                box("WestWindowBars", 1, x + k * 1.31, 15.128, 1.84, 0.079, 0.145, 2.6)
            box("WestLintel", 1, x, 15.133, 2.52, 4.02, 0.147, 0.081)
            box("WestSoffit", 19, x, 18.31, 3.68, 4.45, 6.18, 0.08)
            for k in range(3):
                y = 13.62 - k * 2.89
                box("CafeTables", 11, x, y, 5.27, 1.36, 0.83, 0.075)
                box("CafeBases", 7, x, y, 4.9, 0.12, 0.12, 0.77)
                box("CafeLighting", 6, x, y, 7.35, 1.54, 0.17, 0.08)
                for m in (-1, 1):
                    for n in (-1, 1):
                        box(
                            "DiningChairs",
                            27,
                            x + m * 0.41,
                            y + n * 0.63,
                            4.78,
                            0.412,
                            0.43,
                            0.51,
                        )
                        box(
                            "DiningBack",
                            27,
                            x + m * 0.41,
                            y + n * 0.816,
                            5.15,
                            0.412,
                            0.065,
                            0.58,
                        )
    # Street elevation, check-in and baggage hall.
    box("CurbFoundation", 14, 0, -4.8, -0.339, 50, 20.4, 0.922)
    box("StreetReturn", 0, 24.896, -14.966, 1.619, 0.205, 0.206, 3.02)
    box("HallMezzanine", 0, 0, -4.8, 4.19, 50, 20.4, 0.62)
    box("HallRoof", 3, 0, -4.8, 7.84, 50, 20.4, 0.70)
    box("Soffit", 4, 0, -4.8, 7.45, 50, 20.4, 0.083)
    box("CurbFascia", 0, 0, -15, 8.05, 50.4, 1.48, 1.43)
    box("DepartureSill", 0, 0, -14.88, 4.56, 50, 0.36, 1.04)
    box("Spandrel", 0, 0, -14.927, 3.888, 50, 0.18, 0.43)
    box("CurbCap", 2, 0, -15, 8.796, 50.48, 1.57, 0.068)
    box("VisitorRoof", 0, -10.16, -8.72, 9.71, 26, 9.84, 3.12)
    box("StairHouse", 0, -26.48, -9.28, 5.56, 3.17, 9.1, 12.12)
    box("StairHead", 0, -23.35, -9.2, 9.87, 3.2, 8.81, 3.50)
    for k in (-1, 1):
        box("HallEnd", 0, 24.85 * k, -4.8, 3.86, 0.3, 20.4, 7.68)
        box("EndCap", 0, 24.87 * k, -4.45, 8.04, 0.49, 20.4, 0.76)
    box("CurbRoof", 0, 0, -17.89, 3.456, 66, 5.9, 0.89)
    box("StreetEdge", 2, 0, -20.846, 3.89, 66.13, 0.08, 0.076)
    sidewalk(level)
    box("TicketRear", 11, -8.39, -3.2, 2.02, 32.76, 0.18, 3.9)
    box("ReclaimRear", 11, 16.38, 3.29, 2.02, 16.78, 0.18, 3.88)
    box("LoungeRear", 11, 0, -6.75, 5.97, 49.54, 0.18, 3)
    for j in range(9):
        x = -30 + j * 7.5
        box("Portico", 17, x, -19.95, 1.54, 0.41, 0.41, 3.29)
        box("StreetLight", 31, x, -18.6, 2.89, 1.48, 0.35, 0.16)
        if level < 2:
            box("ColumnFoot", 67, x, -19.95, 0.315, 0.45, 0.45, 0.41)
            box("CrossBeam", 17, x, -17.77, 2.946, 0.31, 5.59, 0.184)
    startx = -21.67
    pitchx = 2.675
    right = startx + 13 * pitchx
    for j in range(14):
        x = startx + j * pitchx
        box("StreetGlass", -1, x, -14.864, 6.224, 1.92, 0.021, 2.37)
        if j:
            box(
                "StreetPier",
                0,
                x - pitchx / 2,
                -14.88,
                6.219,
                pitchx - 1.89,
                0.36,
                2.31,
            )
        if level < 2:
            for z in (5.11, 6.682, 7.32):
                box("StreetTransom", 1, x, -14.936, z, 1.92, 0.149, 0.081)
            for dx in (-0.922, 0.922):
                box("StreetJamb", 1, x + dx, -14.96, 6.225, 0.078, 0.226, 2.31)
            box("StreetMullion", 1, x, -14.935, 7, 0.069, 0.14, 0.586)
            box("StreetSill", 2, x, -15.023, 5.074, 2, 0.259, 0.086)
            box("Shade", 28, x, -14.573, 7.223, 1.89, 0.057, 0.29)
            box("HallLight", 6, x, -11.76, 7.38, 0.18, 1.67, 0.069)
            box("HallBench", 9, x, -12.417, 4.966, 1.86, 0.554, 0.18)
            box("HallBack", 9, x, -12.655, 5.218, 1.86, 0.09, 0.53)
            for dx in (-0.74, 0.74):
                box("HallFeet", 7, x + dx, -12.417, 4.718, 0.086, 0.43, 0.436)
    box(
        "CurbWest",
        0,
        (-25 + startx - 0.945) / 2,
        -14.88,
        6.219,
        startx - 0.945 + 25,
        0.36,
        2.31,
    )
    box(
        "CurbEast",
        0,
        (25 + right + 0.945) / 2,
        -14.88,
        6.219,
        25 - right - 0.945,
        0.36,
        2.31,
    )
    for j in range(10):
        x = -22.5 + 5 * j
        box("HallPillars", 17, x - 2.32, -14.94, 1.62, 0.36, 0.38, 3.04)
        is_door = j in (1, 8) and level < 2
        if is_door:
            door = -16.65 if j == 1 else 16.65
            for a, b in [(x - 2.14, door - 1.08), (door + 1.08, x + 2.50)]:
                box(
                    "LobbyEntrance", -1, (a + b) / 2, -14.916, 1.589, b - a, 0.019, 2.95
                )
                box("EntryRails", 1, (a + b) / 2, -14.99, 0.193, b - a, 0.135, 0.121)
            box("LobbyEntrance", -1, door, -14.916, 2.731, 2.16, 0.019, 0.666)
        else:
            box("LobbyEntrance", -1, x + 0.18, -14.916, 1.589, 4.64, 0.019, 2.95)
        if level < 2:
            for dx in (-2.11, 2.45) if is_door else (-2.11, -1.002, 0.181, 1.36, 2.45):
                box("DoorStiles", 1, x + dx, -15.014, 1.605, 0.084, 0.135, 2.98)
            for z in (2.42, 3.028) if is_door else (0.193, 2.42, 3.028):
                box("EntryRails", 1, x + 0.18, -14.99, z, 4.67, 0.135, 0.121)
            if is_door:
                box(
                    "Lightbox",
                    34 if j == 1 else 35,
                    door,
                    -17.43,
                    2.61,
                    2.7,
                    0.289,
                    0.436,
                )
                for dx in (-1, 1):
                    box("SignHangers", 1, door + dx, -17.43, 2.91, 0.026, 0.039, 0.23)
    if level < 2:
        detail_curb(level)
    public_spaces(level)
    lettering(level)


def street_detail():
    # Metal edge, compact foot collars and soffit trims. Keep the walk clear.
    for i in range(9):
        x = -30 + 7.5 * i
        box("FootJoint", 7, x, -19.95, 0.532, 0.424, 0.424, 0.022)
        box("FootCap", 2, x, -19.95, 0.518, 0.461, 0.461, 0.016)
        box("BeamSeat", 17, x, -19.95, 2.815, 0.481, 0.467, 0.144)
        for k in (-1, 1):
            box("BeamClip", 2, x + k * 0.188, -18.615, 2.85, 0.025, 0.477, 0.156)
        box("StripBezel", 2, x, -18.6, 2.905, 1.538, 0.409, 0.142)
    for i in range(14):
        x = -21.67 + 2.675 * i
        for k in (-1, 1):
            box("StreetGasket", 7, x + k * 0.864, -14.928, 6.226, 0.032, 0.205, 2.181)
            box("StreetFlange", 2, x + k * 0.937, -15.077, 6.226, 0.033, 0.018, 2.255)
        box("UpperDrip", 2, x, -15.024, 7.314, 1.932, 0.274, 0.042)
    for j in range(7):
        box("SideReveal", 14, -28.069, -9.28, 3.85 + j * 1.06, 0.014, 9.1, 0.014)
    for j in range(6):
        x = 18.65 - 5.12 * j
        box("PierBoot", 67, x, 20.85, 0.184, 0.238, 0.235, 0.389)
        box("PierRing", 2, x, 20.85, 0.382, 0.242, 0.237, 0.028)
        box("PierFlange", 2, x, 20.85, 3.491, 0.273, 0.331, 0.043)
        for dx in (-0.098, 0.098):
            box("FlangeBolt", 1, x + dx, 20.967, 3.459, 0.033, 0.034, 0.045)
    for j in range(2):
        box("TowerCoping", 2, -26.48, -9.28, 11.634 + j * 0.052, 3.253, 9.205, 0.046)
    box("HatchLip", 2, -18.93, -11.72, 11.892, 1.923, 1.409, 0.068)
    box("HatchGlazing", 15, -18.93, -12.398, 11.633, 1.588, 0.039, 0.361)
    for x in (-19.54, -18.32):
        box("HatchSupport", 2, x, -12.414, 11.576, 0.038, 0.058, 0.514)
    box("AntennaFoot", 3, -17.52, -10.79, 11.43, 0.447, 0.448, 0.21)
    for i in range(4):
        box("MastBand", 1, -17.52, -10.79, 11.6 + i * 0.594, 0.108, 0.102, 0.037)
    for j in range(3):
        box("FloodLens", 4, -27.45 + j * 0.98, -11.407, 12.05, 0.223, 0.026, 0.129)


def detail_curb(level):
    for j in range(68):
        box("CeilingBattens", 17, 0, -15.12 - j * 0.084, 2.991, 65.98, 0.046, 0.05)
    if not level:
        street_detail()
    for j in range(5):
        box("FasciaArms", 2, -4.8 + j * 3.09, -16.21, 8.31, 0.046, 1.04, 0.047)
        box("FasciaFloods", 7, -4.8 + j * 3.09, -16.72, 8.334, 0.238, 0.158, 0.092)
    # West stair block and the inset entrance.
    box("DeckVestibule", 0, -27.286, -14.47, 1.54, 1.532, 1.57, 3.14)
    box("DeckCeiling", 4, -25.69, -14.47, 2.79, 1.73, 1.57, 0.423)
    box("DeckDoorBack", 17, -25.69, -13.847, 1.29, 1.73, 0.024, 2.58)
    box("DeckDoors", -1, -25.71, -15.304, 1.341, 1.56, 0.02, 2.462)
    box("DeckEntrySign", 36, -25.64, -15.63, 2.733, 1.58, 0.31, 0.304)
    box("DeckWindow", 15, -27.277, -15.31, 1.615, 1.19, 0.149, 1.51)
    for dx in (-0.76, 0, 0.76):
        box("DeckFrames", 1, -25.71 + dx, -15.385, 1.341, 0.076, 0.099, 2.47)
    box("StairLight", 15, -26.33, -13.892, 6.79, 1.07, 0.145, 1.82)
    for i in range(7):
        box("TowerJoints", 14, -26.48, -13.838, 3.85 + i * 1.06, 3.17, 0.018, 0.019)
    for i in range(3):
        box("TowerLamps", 2, -27.45 + i * 0.98, -11.32, 11.81, 0.048, 0.048, 0.46)
        box("TowerFloods", 3, -27.45 + i * 0.98, -11.32, 12.05, 0.27, 0.152, 0.18)
    box("UpperCoping", 2, -10.16, -8.72, 11.30, 26.09, 9.97, 0.087)
    box("RoofHatch", 2, -18.93, -11.72, 11.59, 1.81, 1.34, 0.56)
    box("Aerial", 2, -17.52, -10.79, 12.65, 0.079, 0.079, 2.77)
    box("AerialFinial", 0, -17.52, -10.79, 13.78, 0.192, 0.18, 0.51)
    # Observation deck perimeter, with the set-back copied from the facility plan.
    box("DeckPaving", 14, 0, 4.22, 8.225, 36.9, 15.85, 0.096)
    box("DeckCurb", 3, 0, 8.78, 8.057, 36.9, 6.73, 0.252)
    box("StairReturn", 0, -25.021, -14.416, 5.842, 0.26, 1.424, 3.49)
    box("WestFlashing", 3, -25.045, -4.8, 7.796, 0.146, 20.4, 0.392)
    box("DeckStair", 0, -21.584, -3.57, 9.03, 6.27, 4.66, 2.32)
    box("DeckStairRoof", 3, -21.584, -3.57, 10.245, 6.49, 4.97, 0.118)
    box("DeckDoor", 15, -18.354, -2.68, 9.207, 0.168, 1.46, 1.98)
    box("DeckLanding", 14, -18.784, -2.66, 8.21, 1.5, 2.37, 0.14)
    for x in (-18.36, 18.36):
        for i in range(10):
            box("DeckEndPosts", 2, x, -3.52 + i * 1.72, 8.861, 0.082, 0.082, 1.216)
        for z in (8.38, 8.97, 9.423):
            box("DeckEndRails", 0, x, 4.22, z, 0.062, 15.58, 0.063)
    for j in range(25):
        box("DeckPosts", 2, -18.36 + j * 1.53, 11.96, 8.861, 0.076, 0.076, 1.216)
    for z in (8.38, 8.97, 9.423):
        box("DeckRails", 0, 0, 11.96, z, 36.81, 0.066, 0.061)
    if level == 0:
        for i in range(192):
            box(
                "DeckPickets",
                2,
                -18.265 + i * 0.19125,
                11.96,
                8.898,
                0.016,
                0.016,
                1.035,
            )
    for k in (-1, 1):
        box("RainPipe", 2, k * 24.44, -15.132, 5.22, 0.121, 0.126, 4.27)
        box("SideWindows", 15, k * 25.018, -6.1, 5.73, 0.061, 2.21, 0.76)
        for i in range(12):
            box(
                "SideJoints",
                14,
                k * 25.006,
                -4.83,
                0.451 + 0.611 * i,
                0.021,
                19.87,
                0.015,
            )


def upholstered(name, tile, x, y, z, w, d, h, angle):
    """Rounded pad with an inset seam, curved edge and flat central cushion."""
    verts, faces, cells = groups[name]
    back = name.endswith("Back")
    # Build in local XY; rotate the back to put thickness along X.
    width, depth, thick = (h, d, w) if back else (w, d, h)
    rot = Matrix.Rotation(radians(angle + (90 if back else 0)), 3, "Y")
    r = min(width, depth) * (0.21 if back else 0.16)
    b = thick * 0.37
    rings = []
    for dz, inset in (
        (-thick / 2, b),
        (-thick / 2 + b, 0),
        (thick / 2 - b, 0),
        (thick / 2, b),
    ):
        ring = []
        for k, (a, c) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for j in range(3):
                theta = radians(k * 90 + j * 45)
                vx = a * (width / 2 - r) + (r - inset) * cos(theta)
                vy = c * (depth / 2 - r) + (r - inset) * sin(theta)
                # Taper toward the top of the back. Bring the side bolsters forward.
                if back:
                    vy *= 1 + 0.062 * vx / width
                curve = (0.025 if back else 0.018) * (abs(vy) / (depth / 2)) ** 2
                if back and angle < 0:
                    curve = -curve
                ring.append(len(verts))
                verts.append(rot @ Vector((vx, vy, dz + curve)) + Vector((x, y, z)))
        rings.append(ring)
    for first, last in pairwise(rings):
        for i in range(12):
            faces.append((first[i - 1], first[i], last[i], last[i - 1]))
            cells.append(tile)
    for ring in (rings[0][::-1], rings[-1]):
        # Cap the rounded rectangle with a central quad and a bevel at each corner.
        faces.append(tuple(ring[i] for i in (1, 4, 7, 10)))
        cells.append(tile)
        for i in (1, 4, 7, 10):
            faces.append(tuple(ring[(i + j) % 12] for j in range(4)))
            cells.append(tile)


def public_spaces(level):
    # Raised housings stand on the deck. The fixed bridge coordinates do not move.
    box("PlantRoom", 0, 0, -0.29, 10.05, 11.14, 7.08, 3.82)
    box("MachinePlinth", 3, 0, -0.29, 8.419, 11.35, 7.19, 0.41)
    box("PlantCap", 2, 0, -0.29, 11.986, 11.27, 7.21, 0.081)
    box("VentStack", 0, -4.06, 2.57, 12.861, 1.14, 1.19, 1.73)
    box("VentMouth", 1, -4.651, 2.57, 12.96, 0.053, 0.92, 1.04)
    box("UpperFront", 11, -11.94, -5.91, 2.214, 16.91, 0.119, 3.42)
    box("CheckinBank", 11, -12.1, -7.25, 0.68, 15.4, 0.94, 1.09)
    box("ArrivalsWall", 4, 9.925, -5.535, 2.044, 6.03, 0.145, 3.91)
    box("ArrivalsWall", 4, 22.05, -5.535, 2.044, 5.26, 0.145, 3.91)
    box("ArrivalsWall", 4, 16.18, -5.535, 3.22, 6.48, 0.145, 1.56)
    box("GroundCeiling", 4, 0, -9.16, 3.483, 49.4, 11.3, 0.15)
    box("HireBooth", 11, 8.97, -12.519, 0.601, 5.89, 1.002, 0.953)
    for i in range(3):
        box("CounterSign", 40 + i, -17.21 + 5.1 * i, -6.438, 2.81, 5.07, 0.09, 0.47)
    for j in (1, 8):
        box("DoorHeader", 1, -22.32 + 5 * j, -15.047, 2.435, 4.627, 0.273, 0.214)
    if level == 2:
        return
    if level == 1:
        box("Terrazzo", 48, 0, -10.04, 0.137, 50, 9.80, 0.034)
    else:
        detailed_floor()
    lobby_details(level)
    lobby_furniture(level)


def detailed_floor():
    for i in range(18):
        for j in range(8):
            box(
                "TerracePavers",
                51,
                -17.425 + i * 2.05,
                -2.721 + j * 1.98,
                8.277,
                2.05,
                1.98,
                0.02,
            )
    for i in range(25):
        for j in range(6 if i < 16 else 5):
            box("Terrazzo", 48, -24 + 2 * i, -13.96 + j * 1.96, 0.137, 2, 1.96, 0.034)
    for i in range(8):
        for dx in (0, 0.41):
            for j in range(4):
                box(
                    "FloorBand",
                    49,
                    -22.46 + i * 6.2 + dx,
                    -13.96 + j * 1.96,
                    0.155,
                    0.204,
                    1.96,
                    0.006,
                )


def lobby_furniture(level):
    for i in range(12):
        x = -21.7 + i * 3.92
        for y in (-7.13, -10.14, -13.21):
            box("LampHousing", 2, x, y, 3.379, 0.244, 1.95, 0.058)
            box("LobbyStrip", 31, x, y, 3.337, 0.172, 1.84, 0.031)
    for x in (-20.6, -4.05, 5.64, 11.8, 20.54):
        box("LobbyColumns", 4, x, -8.04, 1.81, 0.64, 0.64, 3.34)
        box("LobbyPlinth", 7, x, -8.04, 0.264, 0.693, 0.693, 0.234)
    # Split the desk into service bays with a luminous fascia and dark recess.
    box("CheckinStack", 2, -12.1, -6.162, 3.041, 15.46, 0.481, 0.814)
    box("CheckinWhite", 31, -12.1, -6.516, 3.191, 15.42, 0.066, 0.275)
    box("CounterSkin", 63, -12.1, -6.048, 1.803, 15.49, 0.11, 1.59)
    for i in range(6):
        x = -18.41 + i * 2.54
        box("DeskEdge", 4, x, -7.57, 0.971, 2.41, 0.543, 0.489, 0, 0.034)
        box("DeskTrim", 2, x, -7.859, 0.74, 2.41, 0.035, 0.06)
        box("DeskKick", 7, x, -7.746, 0.248, 2.44, 0.073, 0.21)
        box("ReaderBody", 1, x + 0.74, -7.471, 1.395, 0.41, 0.25, 0.36)
        box("ReaderGlass", 15, x + 0.74, -7.606, 1.42, 0.359, 0.025, 0.21)
        box("QueueStand", 2, x, -9.31, 0.659, 0.053, 0.053, 1.01)
        if level:
            box("QueueStandFoot", 1, x, -9.31, 0.19, 0.312, 0.312, 0.061, 0, 0.023)
        box("QueueStand", 2, x, -10.94, 0.659, 0.053, 0.053, 1.01)
        if level:
            box("QueueStandFoot", 1, x, -10.94, 0.19, 0.312, 0.312, 0.061, 0, 0.023)
        if i % 2 == 0:
            box("QueueRibbon", 22, x, -10.121, 1.056, 0.019, 1.641, 0.071)
        else:
            box("QueueRibbon", 22, x - 1.27, -10.94, 1.056, 2.54, 0.019, 0.071)
    for x in (-13.1, -11.71):
        box("ScreenCase", 7, x, -7.13, 2.568, 1.374, 0.16, 0.827)
        box("Timetable", 53 if x < -12 else 64, x, -7.221, 2.568, 1.31, 0.039, 0.76)
        box("ScreenSupport", 2, x, -7.132, 3.185, 0.076, 0.076, 0.434)
    for i in range(2):
        x = -19.36 + i * 0.85
        box("Kiosks", 29, x, -8.013, 0.921, 0.743, 0.479, 1.54)
        box("TouchPanel", 15, x, -8.266, 1.394, 0.563, 0.038, 0.414)
        box("CardSlot", 1, x, -8.278, 1.061, 0.295, 0.042, 0.051)
    for x in (-5.41, 2.4):
        box("DepartBlade", 45, x, -10.73, 2.792, 0.179, 2.35, 0.322)
        for k in (-1, 1):
            box("BladeRods", 2, x, -10.73 + k * 0.946, 3.18, 0.029, 0.029, 0.482)
    # Arrival lobby with glazing toward the baggage room and rental counters opposite.
    box("ExitPortal", 1, 16.18, -5.736, 2.756, 6.48, 0.234, 0.544)
    for j in range(6):
        if j in (2, 3):
            continue
        box("ExitPortal", 1, 13.098 + j * 1.229, -5.736, 1.345, 0.082, 0.21, 2.406)
    box("ArrivalHeader", 43, 16.18, -5.89, 2.762, 4.712, 0.177, 0.393)
    for i in range(5):
        x = 13.712 + i * 1.229
        if i == 2:
            continue
        box("ReclaimGlass", -1, x, -5.774, 1.355, 1.154, 0.017, 2.312)
        box("ExitSafety", 2, x, -5.927, 1.004, 1.156, 0.045, 0.083)
    box("RentalBlade", 44, 12.005, -12.91, 2.51, 0.166, 2.666, 0.382)
    box("HireHeader", 44, 8.97, -11.915, 2.51, 5.957, 0.19, 0.382)
    box("HireSurface", 2, 8.97, -12.49, 1.123, 6.014, 1.2, 0.103)
    for i in range(4):
        x = 6.61 + i * 1.572
        box("HireRods", 2, x, -11.931, 3.036, 0.038, 0.038, 0.726)
        box("HireScreens", 7, x, -12.51, 1.48, 0.51, 0.077, 0.37)
        box("HireLiterature", 11, x, -11.981, 1.345, 0.317, 0.129, 0.34)
        box("RentalStools", 11, x, -11.541, 0.693, 0.433, 0.447, 0.088)
        box("RentalLegs", 2, x, -11.541, 0.435, 0.073, 0.073, 0.561)
    box("ToiletBlade", 46, 12.49, -7.583, 2.642, 0.212, 1.994, 0.408)
    for y in (-8.39, -6.8):
        box("BladeRods", 2, 12.49, y, 3.113, 0.033, 0.033, 0.584)
    for i in range(5):
        x = 18.681 + i * 0.895
        box("InfoPosters", 2, x, -5.712, 1.659, 0.81, 0.17, 1.27)
        box("PosterPrint", 8 + i % 2, x, -5.813, 1.66, 0.721, 0.041, 1.152)
        box("BenchBase", 7, x, -6.659, 0.417, 0.097, 0.101, 0.527)
        box("BenchSeat", 9, x, -6.659, 0.657, 0.83, 0.49, 0.121, 0, 0.04)
        box("BenchBack", 9, x, -6.451, 0.885, 0.83, 0.116, 0.544, 0, 0.04)
    for x in (-16.65, 16.65):
        for k in (-1, 1):
            box("SlidingFrames", 2, x + k * 1.086, -15.098, 1.248, 0.055, 0.102, 2.238)
            box("AutomaticGlass", -1, x + k * 0.56, -15.084, 1.23, 1.063, 0.013, 2.149)
            box("SlidingRail", 1, x + k * 0.034, -15.108, 1.23, 0.057, 0.072, 2.172)
            box("DoorDecals", 47, x + k * 0.56, -15.124, 1.198, 0.899, 0.018, 0.118)
            box("LobbySkids", 2, x + k * 0.56, -15.118, 0.248, 1.091, 0.042, 0.144)
        box("DoorSensor", 7, x, -15.208, 2.468, 0.346, 0.107, 0.071)
        for side in (-1, 1):
            box("Mat", 7, x + side * 0.8, -15.798, 0.122, 1.28, 1.41, 0.021)
        box("DoorStep", 2, x, -14.94, 0.14, 2.311, 0.28, 0.052)
    roof_features(level)


def disc(name, tile, x, y, z, r, h, steps=16):
    verts, faces, cells = groups[name]
    start = len(verts)
    for t in (-1, 1):
        verts.extend(
            Vector(
                (
                    x + r * cos(i * 2 * pi / steps),
                    y + r * sin(i * 2 * pi / steps),
                    z + t * h / 2,
                )
            )
            for i in range(steps)
        )
    for i in range(steps):
        a = start + i
        b = start + (i + 1) % steps
        faces.append((a, b, b + steps, a + steps))
        cells.append(tile)
    for off, reverse in [(0, True), (steps, False)]:
        a = start + off
        for i in range(1, steps - 1):
            faces.append((a, a + i + 1, a + i) if reverse else (a, a + i, a + i + 1))
            cells.append(tile)


def reclaim(level):
    # The curved run continues into the wall. Its concealed return is unspecified.
    box("ReclaimCeiling", 4, 16.28, -0.155, 3.473, 16.42, 6.71, 0.13)
    box("DeepFloor", 60, 16, -0.97, 0.132, 18, 8.34, 0.044)
    box("ExitLintel", 1, 16.18, -5.437, 2.443, 6.505, 0.178, 0.138)
    box("ExitSteel", 2, 16.18, -5.411, 2.343, 6.51, 0.173, 0.035)
    for i in range(4):
        for k in (-1, 1):
            x = 16.18 + k * (0.93 + 0.61 * i)
            box(
                "ExitDecals",
                47,
                x,
                -5.539 if i == 0 else -5.763,
                1.32,
                0.445,
                0.019,
                0.09,
            )
            box("ExitGlazingPost", 1, x, -5.631, 2.821, 0.041, 0.06, 0.503)
    box("ExitBeam", 4, 16.28, -4.575, 3.18, 16.42, 0.59, 0.488)
    box("ExitBoard", 56, 16.18, -5.385, 2.733, 2.51, 0.16, 0.331)
    for k in (-1, 1):
        box("ExitJamb", 1, 16.18 + k * 0.615, -5.726, 1.345, 0.082, 0.21, 2.406)
        box("ExitPane", -1, 16.18 + k * 0.989, -5.55, 1.349, 0.762, 0.014, 2.359)
        box("ExitLeading", 2, 16.18 + k * 0.592, -5.538, 1.349, 0.063, 0.063, 2.392)
    box("InnerPier", 4, 18.57, -4.223, 1.592, 0.874, 0.679, 2.886)
    box("InnerScreen", 1, 18.57, -3.834, 2.516, 1.286, 0.148, 0.668)
    box("InnerScreenBlue", 63, 18.57, -3.747, 2.516, 1.222, 0.046, 0.601)
    box("InnerSign", 57, 18.57, -3.841, 2.032, 1.167, 0.119, 0.16)
    if level:
        box("BeltDistant", 62, 17.6, -1.46, 0.411, 11.04, 1.01, 0.518)
        return
    # 1.08 m wide return, two tangent reverse curves.
    path = []

    def step(x, y, a):
        path.append((Vector((x, y, 0)), Vector((-sin(a), cos(a), 0))))

    for i in range(9):
        step(11.83, 3.26 - 0.3125 * i, -pi / 2)
    for j in range(1, 10):
        a = pi * j / 18
        step(13.12 - 1.29 * cos(a), 0.76 - 1.29 * sin(a), a - pi / 2)
    # First arc ends due east. Bend south then back east.
    for j in range(1, 7):
        a = pi * j / 18
        step(13.12 + 1.23 * sin(a), -0.53 - 1.23 * (1 - cos(a)), -a)
    for j in range(1, 7):
        a = (6 - j) * pi / 18
        step(13.12 + 1.23 * (2 * sin(pi / 3) - sin(a)), -1.76 + 1.23 * (1 - cos(a)), -a)
    for j in range(1, 33):
        step(13.12 + 2 * 1.23 * sin(pi / 3) + 0.30 * j, -1.76, 0)

    def strip(name, tile, lo, hi, z0, z1, sections):
        verts, faces, cells = groups[name]
        start = len(verts)
        for mid, normal in sections:
            for d, z in [(lo, z0), (hi, z0), (hi, z1), (lo, z1)]:
                verts.append(mid + d * normal + Vector((0, 0, z)))
        last = len(verts) - 4
        faces.extend(
            [(start + 3, start + 2, start + 1, start), tuple(range(last, last + 4))]
        )
        cells.extend([tile, tile])
        for a in range(start, last, 4):
            for i in range(4):
                b = a + (i + 1) % 4
                faces.append((a + i, b, b + 4, a + i + 4))
                cells.append(tile)

    strip("ReclaimToe", 7, -0.487, 0.487, 0.15, 0.261, path)
    strip("ReclaimSkirt", 68, -0.539, 0.539, 0.245, 0.597, path)
    strip("ReclaimBed", 7, -0.543, 0.543, 0.591, 0.636, path)
    for k in (-1, 1):
        strip("ReclaimRim", 2, 0.542 * k - 0.018, 0.542 * k + 0.018, 0.582, 0.661, path)
        strip("ReclaimLip", 2, 0.539 * k - 0.011, 0.539 * k + 0.011, 0.271, 0.292, path)
    for first, last in pairwise(path):
        seg = [
            tuple(a.lerp(b, t) for a, b in zip(first, last, strict=True))
            for t in (0.014, 0.986)
        ]
        strip("ReclaimFlaps", 62, -0.521, 0.521, 0.632, 0.665, seg)
    for offset in (-2.06, -1.69, 1.69, 2.06):
        box("LimeBand", 61, 16.18 + offset, -3.905, 0.1555, 0.245, 2.47, 0.003)
    for j in range(2):
        box("LimeBand", 61, 20.8, -2.51 - j * 0.372, 0.1555, 4.8, 0.244, 0.003)
    for x in (10.53, 13.72, 16.94, 20.12, 23.19):
        box("CeilingTrack", 31, x, -3.31, 3.368, 0.19, 1.82, 0.05)
    for i in range(17):
        box("CeilingSeam", 29, 8.56 + i * 0.96, -0.98, 3.404, 0.008, 8.72, 0.012)
    for j in range(3):
        x = 18.33 + j * 0.236
        box("Notice", 4, x, -3.866, 1.571, 0.225, 0.061, 0.643)
        for i in range(5):
            box(
                "NoticeRules",
                22 if i == 0 else 50,
                x,
                -3.829,
                1.805 - i * 0.101,
                0.185,
                0.019,
                0.025,
            )
    for x in (14.21, 19.63, 21.41):
        disc("ArrivalVent", 29, x, -3.267, 3.39, 0.153, 0.04)
        disc("ArrivalGrill", 7, x, -3.267, 3.365, 0.098, 0.018)
    box("BagLabel", 57, 20.14, -1.025, 1.536, 2.58, 0.087, 0.335)
    for x in (19.08, 21.21):
        box("LabelPosts", 2, x, -1.025, 0.786, 0.042, 0.042, 1.3)
    # Visible public side only. The roller opening is a shallow recess.
    box("BeltFrame", 2, 24.625, -1.76, 1.077, 0.114, 1.6, 1.26)
    for k in range(12):
        box("RubberCurtain", 7, 24.554, -2.398 + k * 0.116, 1.115, 0.062, 0.112, 0.899)
    box("BeltHeader", 1, 24.507, -1.76, 1.644, 0.17, 1.633, 0.125)
    box("SideCove", 4, 24.54, -0.76, 3.14, 0.61, 7.97, 0.571)
    for y in (-3.36, 1.06):
        box("ArrivalLight", 31, 22.65, y, 3.35, 1.742, 0.186, 0.061)
    for x in (14.28, 18.2, 21.83):
        box("SideWindow", -1, x, 3.043, 2.168, 2.48, 0.025, 1.33)
        box("ReclaimShade", 63, x, 3.132, 2.168, 2.48, 0.058, 1.33)
        for z in (1.5, 2.86):
            box("ReclaimFrame", 2, x, 3.018, z, 2.553, 0.157, 0.071)
        for dx in (-1.24, 0, 1.24):
            box("ReclaimFrame", 1, x + dx, 3.023, 2.179, 0.051, 0.08, 1.345)
    for x in (14.78, 18.08):
        box("ReclaimBeam", 7, x, 2.29, 0.426, 2.721, 0.157, 0.115)
        for sign in (-1, 1):
            box("ReclaimLeg", 2, x + sign * 0.946, 2.29, 0.305, 0.085, 0.194, 0.307)
        for j in range(5):
            c = x + (j - 2) * 0.553
            tile = 63 if x < 15 else 9
            box("ReclaimSeat", tile, c, 2.284, 0.526, 0.537, 0.493, 0.097, 0, 0.04)
            box("ReclaimBack", tile, c, 2.481, 0.771, 0.538, 0.093, 0.508, 0, 0.037)
    for i in range(4):
        x = 11.84 + i * 0.423
        box("Marker", 4, x, -3.352, 0.155, 0.304, 0.272, 0.002)
        for d in (-1, 1):
            box("MarkerSole", 22, x + d * 0.037, -3.361, 0.157, 0.041, 0.096, 0.003)
    for x in (15.20, 17.20):
        box("ExitCounter", 29, x, -5.014, 0.558, 0.61, 1.105, 0.814)
        box("ExitCounterRim", 2, x, -5.014, 0.974, 0.636, 1.126, 0.047)
        box("ExitTray", 22, x, -4.89, 1.008, 0.476, 0.689, 0.035)
        for side in (-1, 1):
            box("TrayRim", 22, x + side * 0.232, -4.89, 1.076, 0.014, 0.688, 0.158)
            box("TrayRim", 22, x, -4.89 + side * 0.338, 1.076, 0.45, 0.014, 0.158)
        box("DeskBase", 7, x, -5.014, 0.205, 0.613, 1.11, 0.106)
        box("DeskMetal", 2, x, -4.452, 0.361, 0.611, 0.029, 0.204)


def checkin_detail():
    for x in (-17.21, -12.11, -7.01):
        box("TicketHeader", 59 if x > -10 else 31, x, -6.562, 3.172, 3.36, 0.036, 0.228)
        box("DeskCove", 31, x, -6.38, 2.565, 4.95, 0.363, 0.052)
        for k in (-1, 1):
            box("BayReveal", 2, x + k * 2.511, -6.157, 1.925, 0.052, 0.178, 1.239)
    for j in range(6):
        x = -18.41 + j * 2.54
        box("DeskBoard", 63, x, -6.153, 1.887, 2.423, 0.048, 1.214)
        box("BoardTrim", 2, x, -6.207, 1.273, 2.419, 0.146, 0.047)
        if j in (0, 1):
            box("ScenicPanel", 64, x, -6.233, 1.89, 2.444, 0.091, 1.19)
        for k in (-1, 1):
            if j in (0, 1, 3) or (j == 2 and k == 1):
                continue
            q = x + k * 0.512
            box("Sheet", 4, q, -6.218, 1.958, 0.69, 0.025, 0.694)
            box("SheetHead", 22 if j % 2 else 50, q, -6.246, 2.207, 0.674, 0.037, 0.135)
            for i in range(5):
                box(
                    "SheetLines",
                    3,
                    q,
                    -6.252,
                    2.063 - i * 0.081,
                    0.52 - 0.038 * i,
                    0.021,
                    0.014,
                )
        box("DeskShield", -1, x - 0.304, -7.614, 1.703, 1.42, 0.012, 0.873)
        box("ShieldRail", 2, x - 0.304, -7.617, 2.143, 1.463, 0.039, 0.028)
        for y in (-9.31, -10.94):
            disc("QueueBase", 7, x, y, 0.189, 0.182, 0.061)
            disc("QueueCollar", 2, x, y, 0.259, 0.058, 0.106)
            disc("QueueHead", 1, x, y, 1.116, 0.052, 0.129)
    for x in (-18.48, -14.56, -10.64, -6.72, 2.13):
        for y in (-8.52, -12.32):
            disc("VentBezel", 2, x, y, 3.394, 0.195, 0.035)
            disc("VentBaffle", 7, x, y, 3.37, 0.168, 0.025)
            for k in range(3):
                disc(
                    "VentDisc",
                    29 if k % 2 == 0 else 7,
                    x,
                    y,
                    3.351 - k * 0.012,
                    0.136 - k * 0.041,
                    0.014,
                )
    box("TicketClockCase", 2, -9.01, -10.11, 3.109, 0.405, 0.176, 0.424)
    box("TicketDial", 4, -9.01, -10.208, 3.109, 0.367, 0.027, 0.374)
    box("TicketHour", 7, -8.965, -10.23, 3.109, 0.102, 0.023, 0.017)
    box("TicketMinute", 7, -9.01, -10.23, 3.179, 0.016, 0.023, 0.151)
    for x in (6.43, 11.55, 16.67):
        for y in (12.09, 8.72):
            disc("GateVent", 2, x, y, 7.378, 0.182, 0.046)
            disc("GateBaffle", 7, x, y, 7.346, 0.126, 0.023)
            disc("GateDisc", 29, x, y, 7.324, 0.091, 0.024)


def lobby_details(level):
    # The public arrivals photograph shows glazing into the baggage hall.
    reclaim(level)
    for x in (13.53, 16.18, 18.83):
        box("ReclaimLamp", 31, x, -1.17, 3.349, 0.167, 2.56, 0.071)
    for x in (13.267, 19.19):
        box("ArrivalPost", 4, x, -6.184, 1.796, 0.336, 0.451, 3.31)
        box("PostBase", 7, x, -6.184, 0.248, 0.366, 0.487, 0.195)
    for j in range(2):
        x = 8.43 + 1.58 * j
        box(
            "Ottoman",
            20 + j,
            x,
            -6.22,
            0.389,
            0.692,
            0.676,
            0.445,
            0,
            0.078 if not level else 0,
        )
    box("TouristCase", 3, 3.01, -6.932, 1.317, 3.18, 0.493, 2.357)
    for i in range(4):
        box(
            "TouristSheets",
            8 + i % 2,
            1.92 + i * 0.714,
            -7.184,
            1.516,
            0.66,
            0.039,
            1.272,
        )
    box("TourismHeader", 6, 3.01, -7.216, 2.379, 3.16, 0.121, 0.224)
    if level:
        return
    checkin_detail()
    for i in range(6):
        x = -18.41 + i * 2.54
        box("DeskNotes", 29, x - 0.44, -7.49, 1.38, 0.323, 0.09, 0.337)
        box("DeskCard", 20 + i % 2, x - 0.44, -7.546, 1.452, 0.273, 0.026, 0.084)
        box("DeskScreen", 7, x + 0.192, -7.185, 1.438, 0.615, 0.14, 0.453)
        box("DeskFeet", 1, x + 0.192, -7.185, 1.281, 0.078, 0.082, 0.175)
        box("BagTray", 2, x - 1.17, -7.755, 0.428, 0.44, 0.354, 0.528)
        box("TrayTop", 7, x - 1.17, -7.755, 0.72, 0.427, 0.349, 0.056)
    for i in range(4):
        x = 6.63 + i * 1.57
        box("RentalDecals", 8 + i % 2, x, -11.996, 0.752, 0.788, 0.064, 0.40)
        box("RentalLabels", 20 + i % 2, x, -11.952, 0.877, 0.725, 0.03, 0.071)
        box("RentalPad", 1, x, -11.996, 1.53, 0.319, 0.082, 0.302)
        box("RentalGlow", 31, x, -12.12, 2.292, 1.415, 0.246, 0.041)
    for x in (-18.17, -9.16, -6.89):
        box("WindowBanner", 50, x, -6.135, 1.9, 1.55, 0.061, 1.057)
        box("PosterBand", 11, x, -6.18, 1.672, 1.56, 0.045, 0.169)
    for x in (11.371, 20.851):
        box("Information", 7, x, -7.524, 1.012, 0.811, 0.112, 1.319)
        box("GuideSheet", 11, x, -7.596, 1.012, 0.733, 0.048, 1.172)
        box("GuideStripe", 20, x, -7.625, 1.391, 0.688, 0.016, 0.162)
        box("GuideFoot", 2, x, -7.524, 0.252, 0.748, 0.351, 0.219)


def roof_features(level):
    box("DuctCap", 2, -4.06, 2.57, 13.745, 1.32, 1.235, 0.114, -8)
    box("DuctCollar", 3, -4.06, 2.57, 12.154, 1.27, 1.31, 0.289)
    for i in range(7):
        box("IntakeSlats", 3, -4.692, 2.57, 12.552 + i * 0.129, 0.052, 0.869, 0.048)
    box("Grille", 3, 2.77, 3.315, 9.211, 2.66, 0.138, 1.025)
    for i in range(13):
        box("GrilleLouvres", 2, 2.77, 3.399, 8.76 + i * 0.074, 2.603, 0.112, 0.034)
    for z in (9.85, 10.66):
        box("PlantJoint", 14, 0, 3.263, z, 11.11, 0.035, 0.014)
        box("PlantJoint", 14, -5.577, -0.23, z, 0.018, 6.916, 0.014)
    for i in range(6):
        box("PlantJoint", 14, -5.208 + i * 2.084, 3.272, 10.305, 0.015, 0.027, 3.337)
    box("AccessDoor", 29, -5.611, 1.59, 9.421, 0.122, 1.162, 2.021)
    box("AccessDoorHandle", 1, -5.705, 1.141, 9.323, 0.078, 0.212, 0.052)
    box("AccessStep", 14, -5.941, 1.59, 8.37, 0.704, 1.373, 0.147)
    box("RoofAntenna", 1, -2.32, -2.049, 12.973, 0.033, 0.033, 2.2)
    box("RoofAntennaArm", 1, -2.32, -2.049, 13.863, 2.35, 0.027, 0.026)
    for i in range(9):
        box(
            "RoofAntennaTines",
            2,
            -3.244 + i * 0.23,
            -2.049,
            13.885,
            0.019,
            0.53 + i * 0.073,
            0.02,
        )
    for x in (-13, -7.8, 0, 7.8, 13):
        box("TerraceRail", 7, x, 8.19, 8.563, 2.36, 0.105, 0.092)
        for d in (-0.99, 0.99):
            box("TerraceSeatFoot", 2, x + d, 8.19, 8.442, 0.063, 0.33, 0.317)
        for i in range(4):
            box(
                "TerraceSeats",
                50,
                x + (i - 1.5) * 0.594,
                8.193,
                8.697,
                0.561,
                0.463,
                0.093,
                0,
                0.037 if not level else 0,
            )
            box(
                "TerraceBacks",
                50,
                x + (i - 1.5) * 0.594,
                7.989,
                8.928,
                0.561,
                0.09,
                0.451,
                0,
                0.035 if not level else 0,
            )
    for i in range(25):
        box("FenceBase", 14, -18.36 + i * 1.53, 11.96, 8.367, 0.172, 0.22, 0.214)
    if level == 0:
        for i in range(191):
            box(
                "DeckPickets",
                2,
                -18.17 + i * 0.19125,
                11.96,
                8.898,
                0.023,
                0.026,
                1.035,
            )
        for s in (-1, 1):
            for j in range(129):
                box(
                    "SidePickets",
                    2,
                    s * 18.36,
                    -3.52 + j * 0.12,
                    8.898,
                    0.024,
                    0.022,
                    1.035,
                )
        for i in range(count):
            x = gx - start - (i + 0.5) * pitch
            for side in (-1, 1):
                box(
                    "GlazingBead",
                    2,
                    x + side * 0.798,
                    14.878,
                    6.296,
                    0.017,
                    0.034,
                    2.033,
                )
                box(
                    "WeatherSeal",
                    7,
                    x + side * 0.794,
                    15.046,
                    6.299,
                    0.023,
                    0.031,
                    2.01,
                )
                box(
                    "DrainSlot", 7, x + side * 0.543, 15.309, 5.239, 0.121, 0.018, 0.019
                )
            box("WindowPull", 2, x, 14.801, 6.819, 0.217, 0.062, 0.031)
            box("InnerReveal", 29, x, 14.63, 5.26, 1.778, 0.298, 0.073)


if __name__ == "__main__":
    for level in range(4):
        build(level)
    bpy.ops.wm.save_as_mainfile(
        filepath=str(dest / "RJSM_Terminal.blend"), relative_remap=False
    )
