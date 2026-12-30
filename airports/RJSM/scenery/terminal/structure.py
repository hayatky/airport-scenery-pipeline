"""Summarize the editable scene independently of Blender file metadata."""

import hashlib
import json
import sys
from pathlib import Path

import bpy


def record(o):
    mesh = o.data
    digest = hashlib.sha256()
    for rows in (
        (tuple(v.co) for v in mesh.vertices),
        sorted(tuple(sorted(e.vertices)) for e in mesh.edges),
        ((tuple(p.vertices), p.material_index, p.use_smooth) for p in mesh.polygons),
        ((uv.name, tuple(v.uv)) for uv in mesh.uv_layers for v in uv.data),
    ):
        for row in rows:
            digest.update(repr(row).encode())
    return dict(
        mesh=mesh.name,
        geometry=digest.hexdigest(),
        transform=[tuple(row) for row in o.matrix_world],
        parent=o.parent.name if o.parent else None,
        collections=sorted(c.name for c in o.users_collection),
        materials=[m.name for m in mesh.materials],
        modifiers=[(m.name, m.type) for m in o.modifiers],
    )


scene = dict(
    objects={o.name: record(o) for o in bpy.data.objects if o.type == "MESH"},
    images={i.name: i.filepath for i in bpy.data.images if i.source == "FILE"},
    collections={
        c.name: sorted(o.name for o in c.objects) for c in bpy.data.collections
    },
)
Path(sys.argv[-1]).write_text(json.dumps(scene, sort_keys=True, indent=2))
