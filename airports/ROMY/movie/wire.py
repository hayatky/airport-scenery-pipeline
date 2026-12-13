import bpy,numpy as np
from mathutils import Vector
from pathlib import Path
cam=bpy.data.objects['01_Terminal']
S=bpy.context.scene
P=np.array(cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1920,y=1080) @ cam.matrix_world.inverted())
lines={}
for section in ['10','11','12','13','14']:
 chunks=[]
 for ob in S.objects:
  if ob.type!='MESH' or ob.get("ROMY_section")!=section: continue
  me=ob.data
  v=np.zeros(len(me.vertices)*3,dtype='f')
  me.vertices.foreach_get('co',v)
  v=v.reshape(-1,3)
  q=np.empty(len(me.edges)*2,dtype='i')
  me.edges.foreach_get('vertices',q)
  e=q.reshape(-1,2)
  sel=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1)>.84
  M=P@np.array(ob.matrix_world)
  X=v@M[:,:3].T+M[:,3]
  xy=X[:,:2]/X[:,3,None]*[960,-540]+[960,540]
  chunks.append(xy[e[sel]])
 lines[section]=np.vstack(chunks)
 print(section,len(lines[section]))
np.savez("work/film/geometry.npz",**lines)
