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
import sys,pathlib
from mathutils import Vector as V
label,width,samples,*keys=sys.argv[sys.argv.index('--')+1:]
out=pathlib.Path("work/hero").resolve()
out.mkdir(exist_ok=True,parents=True)
s.render.resolution_x=int(width)
s.render.resolution_y=round(int(width)*9/16)
s.render.resolution_percentage=100
s.cycles.samples=int(samples)
s.cycles.adaptive_threshold=.008
s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=98
s.camera=c=bpy.data.objects['32_ApronLow']
sun=bpy.data.objects['Sun']
nodes=s.world.node_tree.nodes
grad=next(n.color_ramp for n in nodes if n.type=='VALTORGB' and len(n.color_ramp.elements)==3)
noise=next(n for n in nodes if n.type=='TEX_NOISE')
shots={
'a':((3,132,8),(0,10,8),42,1),
'b':((57,114,11),(-4,14,8),36,-1),
'c':((-49,112,8),(5,12,8),33,1),
'd':((76,109,16),(3,20,7),34,1),
'e':((-81,110,18),(-7,19,6),34,-1),
'f':((22,111,5),(0,19,8),32,-1),
'g':((-25,96,10),(0,20,8),29,-1),
'h':((41,145,23),(-1,17,6),39,1)}
exec((out/"angles.txt").read_text())
def node(kind):
 n=tree.nodes.new('ShaderNode'+kind)
 n.location=(-2600+220*(len(tree.nodes)%7),-2700-390*(len(tree.nodes)//7))
 n.label='Airside • '+kind
 return n
def feed(inp,val):
 if hasattr(val,'is_output'):tree.links.new(val,inp)
 else:
  if inp.is_linked:tree.links.remove(inp.links[0])
  inp.default_value=val
def calc(op,x,y=0):
 n=node('Math');n.operation=op;feed(n.inputs[0],x);feed(n.inputs[1],y);return n.outputs[0]
def pattern(scale,detail=4,stretch=None):
 vec=pos
 if stretch:
  v=node('VectorMath');v.operation='MULTIPLY';feed(v.inputs[0],pos);feed(v.inputs[1],stretch);vec=v.outputs[0]
 n=node('TexNoise');feed(n.inputs[0],vec);feed(n.inputs['Scale'],scale);feed(n.inputs['Detail'],detail);feed(n.inputs['Roughness'],.61);return n.outputs[0]
def ramp(x,a,b,lo=.28,hi=.72):
 n=node('ValToRGB');feed(n.inputs[0],x)
 for e,v,t in zip(n.color_ramp.elements,[a,b],[lo,hi]):
  e.position=t;e.color=(v,v,v,1) if isinstance(v,(int,float)) else (*v,1)
 return n.outputs[0]
def mul(x,f=1):
 global base
 n=node('MixRGB');n.blend_type='MULTIPLY';feed(n.inputs[0],f);feed(n.inputs[1],base);feed(n.inputs[2],x);base=n.outputs[0]
def relief(x,depth,amount):
 b=node('Bump');feed(b.inputs['Height'],x);feed(b.inputs['Strength'],amount);feed(b.inputs['Distance'],depth)
 feed(bs['Normal'],b.outputs[0])
def shade(d,f):
 ao=node('AmbientOcclusion');ao.samples=3;feed(ao.inputs['Distance'],d);mul(ao.outputs['AO'],f)
tiles={'aka','sienna','terracotta','burnished','peach','clay'}
paint={'iv','render','shell','chalk','enamel','ridge','shell lime','soffit'}
metal={'al','tin','metal','iron','slate','coal'}
for m in bpy.data.materials:
 name=m.name
 if not (name in tiles|paint|metal|{'smoke','glass','mark','blue','navy'} or name.startswith('concrete ')):continue
 tree=m.node_tree
 bs=tree.nodes.get('Principled BSDF').inputs
 pos=node('NewGeometry').outputs['Position']
 col=bs['Base Color']
 base=col.links[0].from_socket if col.is_linked else tuple(col.default_value)
 if name.startswith('concrete '):
  xy=node('SeparateXYZ');feed(xy.inputs[0],pos)
  def edge(axis,offset):
   return calc('ABSOLUTE',calc('PINGPONG',calc('ADD',axis,offset),2.5))
  seam=calc('MINIMUM',edge(xy.outputs[0],235),edge(xy.outputs[1],377.5))
  grain=pattern(5,5);weather=pattern(.42,6)
  mul(ramp(seam,.53,1,.012,.115),ramp(grain,.36,1))
  mul(ramp(weather,(.56,.54,.51),(.995,.995,.99),.32,.68))
  mul(ramp(pattern(1.1,4,(1.8,.18,1)),.49,1,.34,.53),.31)
  feed(bs['Roughness'],ramp(weather,.47,.8))
  relief(grain,.007,.32)
  shade(1.65,.64)
 elif name in tiles:
  kiln=pattern(.72,5)
  mul(ramp(kiln,(.38,.235,.18),(1.25,1.03,.9),.29,.71))
  feed(bs['Roughness'],ramp(kiln,.36,.74))
  relief(pattern(13,3),.004,.31)
  shade(.32,.65)
 elif name in ('glass','smoke'):
  base=(.023,.105,.121,1) if name=='glass' else (.007,.02,.033,1)
  feed(bs['Roughness'],ramp(pattern(1.4),.028,.092))
  feed(bs['Metallic'],.58)
  feed(bs['Coat Weight'],.64)
  feed(bs['Coat Roughness'],.045)
  relief(pattern(.47,2),.026,.48)
  mix=next(n for n in tree.nodes if n.type=='MIX_SHADER')
  fres=node('LayerWeight')
  feed(mix.inputs[0],ramp(fres.outputs['Facing'],.49 if name=='glass' else .21,.08,0,1))
 elif name in paint:
  plaster=name in ('shell','render','ridge','shell lime','soffit')
  mul(ramp(pattern(2,4,(1,1,.115)),(.62,.59,.56),(1.04,1.04,1.02),.3,.61),.50 if plaster else .28)
  feed(bs['Roughness'],ramp(pattern(2),.42,.78) if plaster else .295)
  if not plaster:feed(bs['Coat Weight'],.32)
  shade(1.3,.74)
 else:
  feed(bs['Roughness'],ramp(pattern(1.5),.19,.42) if name!='mark' else .62)
  if name in ('metal','al','tin'):feed(bs['Metallic'],.76)
  shade(.7,.58)
 feed(col,base)
print('Material pass complete',flush=True)
s.cycles.max_bounces=8
s.cycles.adaptive_threshold=.006
s.cycles.transparent_max_bounces=16
s.cycles.sample_clamp_indirect=8
s.cycles.blur_glossy=.45
s.cycles.film_exposure=1.0
for k in keys:
 pos,t,lens,side=shots[k]
 c=bpy.data.objects["32_ApronLow"].copy();c.data=c.data.copy();c.name="Hero_"+k;s.collection.objects.link(c);s.camera=c
 c.location=V(pos)+V((-148,-405,0))
 c.rotation_euler=(V(t)-V(pos)).to_track_quat('-Z','Y').to_euler()
 c.data.lens=lens
 sun.rotation_euler=V((-side*.85,-.49,-.43)).to_track_quat('-Z','Y').to_euler()
 sun.data.energy=6.6
 sun.data.color=(1,.765,.52)
 sun.data.angle=.025
 grad.elements[0].color=(.51,1.05,1.71,1)
 grad.elements[1].position=.18
 grad.elements[1].color=(.032,.304,.93,1)
 noise.inputs['Scale'].default_value=1.13
 s.view_settings.exposure=.03
 s.render.filepath=str(out/(label+k+'.jpg'))
 bpy.ops.render.render(write_still=True)
if label=="polished":
 s.camera=bpy.data.objects['Hero_A']
 s.render.filepath='//../work/hero/reprint_'
 s.render.use_persistent_data=False
 dest=pathlib.Path('model/ROMY-Airside-Cycles.blend').resolve()
 if not dest.exists():bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
