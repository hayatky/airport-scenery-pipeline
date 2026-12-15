"""Cycles donors for one repeat of the folded metal sections (metres)."""

import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from airports.RJNW.scenery._common.pbr import bake_relief


def donor(name, profile, width):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.cycles.samples = 1
    mesh = bpy.data.meshes.new(name)
    points = [(x, y, z + 0.006) for x, z in profile for y in (-0.6, 0.6)]
    mesh.from_pydata(
        points, [], [(i, i + 2, i + 3, i + 1) for i in range(0, len(points) - 2, 2)]
    )
    high = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(high)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(width / 2, 0, 0))
    low = bpy.context.object
    for v in low.data.vertices:
        v.co.x *= width
    mat = bpy.data.materials.new("Bake")
    if mat.node_tree is None:
        mat.use_nodes = True
    low.data.materials.append(mat)
    im = bpy.data.images.new(name, 1024, 64, alpha=False)
    bake_relief([high], low, im, distance=0.10, margin=0)
    im.filepath_raw = str(Path(sys.argv[-1]) / f"{name}.png")
    im.file_format = "PNG"
    im.save()


donor(
    "roof",
    [
        (0, 0),
        (0.19, 0),
        (0.196, 0.003),
        (0.204, 0.003),
        (0.21, 0),
        (0.276, 0),
        (0.285, 0.039),
        (0.29, 0.044),
        (0.309, 0.044),
        (0.315, 0.039),
        (0.324, 0),
        (0.39, 0),
        (0.396, 0.003),
        (0.404, 0.003),
        (0.41, 0),
        (0.6, 0),
    ],
    0.6,
)
donor(
    "band",
    [(0, 0), (0.039, 0), (0.043, 0.006), (0.057, 0.006), (0.061, 0), (0.1, 0)],
    0.1,
)
donor(
    "cap",
    [(0, 0), (0.035, 0.009), (0.04, 0.012), (0.26, 0.012), (0.265, 0.009), (0.30, 0)],
    0.30,
)
