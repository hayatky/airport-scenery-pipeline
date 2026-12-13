"""Hash ordered mesh topology, vertex positions, face materials and world transforms."""
import bpy, sys, hashlib, json
import numpy as np
from pathlib import Path
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def mesh(me):
    h=hashlib.sha256()
    for data,field,size,dtype in [(me.vertices,'co',3,'<f4'),(me.loops,'vertex_index',1,'<i4'),(me.polygons,'loop_start',1,'<i4'),(me.polygons,'material_index',1,'<i4')]:
        arr=np.empty(len(data)*size,dtype=dtype)
        data.foreach_get(field,arr)
        h.update(arr.tobytes())
    h.update(digest([m.name if m else None for m in me.materials]).encode())
    return h.hexdigest()
bpy.context.view_layer.update()
geo={me.name:mesh(me) for me in bpy.data.meshes}
layout={ob.name:[ob.type,ob.data.name if ob.data else None,sorted(c.name for c in ob.users_collection),[list(row) for row in ob.matrix_world]] for ob in bpy.context.scene.objects}
record={'geometry':geo,'placement':layout,'mesh_hash':digest(geo),'layout_hash':digest(layout),'external_files':[p for p in bpy.utils.blend_paths(absolute=True) if p],'blender':bpy.app.version_string}
with Path(sys.argv[-1]).open('x') as f:json.dump(record,f,ensure_ascii=False,sort_keys=True)
print('3D SHA256',record['mesh_hash'],record['layout_hash'],len(geo),len(layout))
