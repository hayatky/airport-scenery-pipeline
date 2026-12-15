"""Run with Blender -b --factory-startup --python-exit-code 1 -P this_file."""

import sys
from pathlib import Path

import bmesh
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from airports.RJNW.scenery._common.geometry import Parts, rebuild_glyph


def topology(bm):
    assert all(e.is_manifold for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    remaining = set(bm.verts)
    components = 0
    while remaining:
        components += 1
        stack = [remaining.pop()]
        while stack:
            v = stack.pop()
            for e in v.link_edges:
                other = e.other_vert(v)
                if other in remaining:
                    stack.append(other)
                    remaining.remove(other)
    chi = len(bm.verts) - len(bm.edges) + len(bm.faces)
    return components, chi, components - chi // 2


def check(label, bm):
    result = topology(bm)
    print(label, result)
    if label == "NOTO AIRPORT":
        assert result == (11, 8, 7)
    elif label == "のと里山空港":
        assert result[2] >= 6  # The number of enclosed areas in 港 varies by font.
    else:
        assert result[2] == {"の": 1, "里": 4}[label]


for label in ("NOTO AIRPORT", "のと里山空港", "の", "里"):
    for resolution in (1, 3):
        part = Parts()
        part.extrude_text(label, 0, 0, 0, 14.6, 1.38, 0.235, resolution=resolution)
        mesh = bpy.data.meshes.new("Test")
        mesh.from_pydata(part.points, [], part.faces)
        bm = bmesh.new()
        bm.from_mesh(mesh)
        check(label, bm)
        # Recover Blender's XY outline and remove caps to exercise the fallback.
        for v in bm.verts:
            v.co = (v.co.x, v.co.z, -v.co.y)
        bmesh.ops.delete(
            bm,
            geom=[f for f in bm.faces if len({v.co.z for v in f.verts}) == 1],
            context="FACES",
        )
        rebuild_glyph(bm, 0.235)
        check(label, bm)
        bm.free()
        bpy.data.meshes.remove(mesh)
