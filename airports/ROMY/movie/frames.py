import bpy,time
s=bpy.context.scene
p=bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type="METAL"
p.refresh_devices()
for d in p.devices:
 print(d.name,d.type,flush=True)
 d.use=d.type=='METAL'
assert any(d.use for d in p.devices)
s.cycles.device="GPU"
import sys,pathlib,json
from mathutils import Vector
out=pathlib.Path(sys.argv[-1]).resolve()
out.mkdir(exist_ok=True)
s.cycles.max_bounces=4
s.cycles.samples=5
s.render.use_persistent_data=True
s.render.resolution_x=1600
s.render.resolution_y=900
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=98
s.view_layers[0].use_pass_z=True
g=bpy.data.node_groups.new("film","CompositorNodeTree")
s.compositing_node_group=g
g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
render=g.nodes.new('CompositorNodeRLayers')
main=g.nodes.new('NodeGroupOutput')
g.links.new(render.outputs['Image'],main.inputs[0])
n=g.nodes.new('CompositorNodeOutputFile')
n.directory=str(out)
n.format.color_depth='32'
n.format.exr_codec='NONE'
n.save_as_render=False
n.file_output_items.new('FLOAT','z')
g.links.new(render.outputs['Depth'],n.inputs[0])
# Five seconds per shot. Vectors in terminal metres unless the camera is world-relative.
shots=[
(1,(-12,-14,7),(12,13,-6),12),
None,None,None,
(60,(-4,-3,1),(3,3,0),12),
(3,(-.35,-.7,0),(.25,3,0),12),
(34,(-2,0,0),(3.2,0,0),14),
(19,(.3,-.72,0),(-1.29,.89,0),15),
(54,(-.32,-.15,0),(.65,.48,.03),12),
(11,(-1.7,0,0),(2.4,0,0),12),
(0,(0,-18.25,3.13),(0,-12.27,6.52),22),
(13,(-.54,-.45,0),(-4.46,-.68,0),17),
(37,(0,0,.31),(4.63,0,.32),14),
(12,(-1.4,0,0),(2.53,0,0),13),
(20,(-1,0,0),(5,0,0),15),
(55,(0,-.5,0),(.36,-5.9,0),18),
(15,(2,1.6,0),(-2.8,-1,0),12),
(171,(-1.2,0,0),(1.21,-.43,0),12),
(8,(-6,-3,0),(7,1,3),11),
(132,(-1,0,0),(2,0,0),12),
(168,(1.8,-1.3,0),(-1.1,1.4,.06),12),
(126,(70,0,5),(-276,0,-17),16),
(2,(14,6,4),(-15,-3,0),13),
(5,(-109,132,-112),(80,-107,84),10)]
s.render.resolution_x=1920
s.render.resolution_y=1080
s.cycles.samples=6
s.cycles.use_animated_seed=False
cams={int(o.name.split('_')[0]):o for o in s.objects if o.type=='CAMERA'}
data={}
for i,item in enumerate(shots):
 if not item: continue
 j,a,b,count=item
 c=cams[j or 70]
 if not j:
  c.location=(-148,-405,0)
  c.rotation_euler=Vector((0,1,.338)).to_track_quat('-Z','Y').to_euler()
  c.data.lens=20
 delta=c.rotation_euler.to_matrix().transposed()@(Vector(b)-Vector(a))
 data[str(i)]=[count,c.data.lens*1920/36,*list(delta/count),*list(c.location)]
(out/'paths.json').write_text(json.dumps(data))
def shoot(i,k):
 j,a,b,count=shots[i]
 tag=f"{i:02}_{k:03}"
 if (out/(tag+'.jpg')).exists() and (out/(tag+'.exr')).exists():return
 c=cams[j or 70]
 s.camera=c
 s.view_settings.exposure=c["EV"]
 c.location=Vector(data[str(i)][5:])+Vector(a).lerp(Vector(b),k/count)
 n.file_name=tag
 s.render.filepath=str(out/(tag+'.jpg'))
 print('SHOT',tag,time.strftime('%H:%M:%S'),flush=True)
 bpy.ops.render.render(write_still=True)
for i,item in enumerate(shots):
 if item:
  shoot(i,0);shoot(i,item[3])
for i,item in enumerate(shots):
 if item:
  for k in range(1,item[3]):shoot(i,k)
