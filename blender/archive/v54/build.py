import bpy as b,sys,os,json
from pathlib import Path
from mathutils import Vector as V
s=b.context.scene
base=Path('v54')
mode=sys.argv[sys.argv.index('--')+1]
g=b.data.node_groups.new('54 | 天光 · 云窗、矿色与散射','ShaderNodeTree')
g.interface.new_socket(name='原色',in_out='INPUT',socket_type='NodeSocketColor')
g.interface.new_socket(name='岩彩',in_out='OUTPUT',socket_type='NodeSocketColor')
depth={};col={}
def node(kind,params={}):
 t=g.nodes.new('ShaderNode'+kind);l=0
 for k,v in params.items():
  if hasattr(v,'node'):
   g.links.new(v,t.inputs[k]);l=max(l,depth[v.node]+1)
  else:t.inputs[k].default_value=v
 depth[t]=l;t.location=(l*223,col.get(l,0));col[l]=t.location.y-365
 return t
inp=g.nodes.new('NodeGroupInput');depth[inp]=0;inp.location=(0,530)
color=inp.outputs[0]
p=node('NewGeometry').outputs['Position']
x,y,z=node('SeparateXYZ',{0:p}).outputs[:3]
def op(k,a,h=0):
 t=node('Math',{0:a,1:h});t.operation=k;return t.outputs[0]
def add(a,h):return op('ADD',a,h)
def mul(*args):
 a=args[0]
 for h in args[1:]:a=op('MULTIPLY',a,h)
 return a
def rem(a,l,h,m=0,n=1):
 t=node('MapRange',{0:a,1:l,2:h,3:m,4:n});t.clamp=True;t.interpolation_type='SMOOTHSTEP';return t.outputs[0]
def fade(a,mid,lo,hi):return rem(op('ABSOLUTE',add(a,-mid)),lo,hi,1,0)
def mix(a,h,f,k='MIX'):
 t=node('MixRGB',{0:f,1:a,2:h});t.blend_type=k;return t.outputs[0]
def noise(l):
 t=node('VectorMath',{0:p,1:l});t.operation='MULTIPLY'
 return node('TexNoise',{0:t.outputs[0],'Scale':1,'Detail':3.3,'Roughness':.61}).outputs[0]
patch=noise((.43,.38,.65));grain=noise((4,3,12));air=noise((.085,.086,.191))
lum=node('RGBToBW',{0:color}).outputs[0]
# mineral shadow and interrupted dry-brush pigment
dark=rem(lum,.018,.28,1,0)
q=mix(color,(.85,.934,1.08,1),mul(.88,dark),'MULTIPLY')
q=mix(q,(.007,.006,.010,1),mul(.39,dark),'ADD')
strokes=add(mul(.65,patch),mul(.35,grain))
q=mix(q,(.71,.718,.78,1),mul(rem(strokes,.37,.62,1,0),.7,dark),'MULTIPLY')
q=mix(q,(1.28,1.22,1.1,1),mul(rem(strokes,.52,.68),.72),'MULTIPLY')
# shaded arch
arch=mul(fade(x,10.6,1.38,4.5),fade(y,25,3,11),rem(z,-.32,4))
q=mix(q,(.59,.62,.78,1),arch,'MULTIPLY')
# A world-space oblique opening crossing the suspended city
slant=add(add(x,mul(-.69,z)),mul(.14,add(y,-50)))
ripple=add(mul(air,6),-3)
beam=fade(add(slant,ripple),1.35,.88,6.4)
region=mul(fade(y,50,9,26),fade(z,6,7,20))
ray=mul(beam,region,rem(patch,.29,.68,.47,1))
q=mix(q,(1.,.829,.463,1),mul(ray,.37),'SCREEN')
q=mix(q,(1.,.954,.757,1),mul(region,fade(add(slant,ripple),-4.45,.1,.98),.116),'SCREEN')
cloud=mul(fade(x,-2,4,16),rem(y,48,80),fade(z,-3,7,21),rem(air,.29,.67,.12,1))
q=mix(q,(1.0,.937,.796,1),mul(cloud,.67),'SCREEN')
# reflected light along path and edge of lift
slot=add(add(x,mul(-.61,z)),mul(.29,add(y,-18)))
sun=mul(fade(slot,10.78,.39,1.47),fade(y,18.6,1,5),fade(z,-.65,3,7),rem(strokes,.3,.65,.4,1))
q=mix(q,(1.,.87,.47,1),mul(.235,sun),'SCREEN')
q=mix(q,(1.085,1.043,1.009,1),rem(lum,.27,.8),'MULTIPLY')
out=g.nodes.new('NodeGroupOutput');out.location=(depth[q.node]*223+280,0);g.links.new(q,out.inputs[0])
count=0
for m in b.data.materials:
 if not m.use_nodes or m.name.startswith(('Riko','Reg','Nanachi','47','Z52 ·','38 远景')):continue
 nt=m.node_tree
 for e in list(nt.nodes):
  if e.type!='EMISSION' or not e.inputs[0].is_linked:continue
  src=e.inputs[0].links[0].from_socket
  t=nt.nodes.new('ShaderNodeGroup');t.node_tree=g;t.location=e.location.copy();t.label='V5.4 · 天光'
  e.location.x+=265
  nt.links.new(src,t.inputs[0]);nt.links.new(t.outputs[0],e.inputs[0]);count+=1
# World-space wash for distant structures with heavy existing shaders
g=b.data.node_groups.new('54 | 远景薄染 · 窄光带','ShaderNodeTree')
g.interface.new_socket(name='原色',in_out='INPUT',socket_type='NodeSocketColor')
g.interface.new_socket(name='透光',in_out='OUTPUT',socket_type='NodeSocketColor')
depth={};col={}
inp=g.nodes.new('NodeGroupInput');depth[inp]=0;inp.location=(0,530)
color=inp.outputs[0]
pos=node('NewGeometry').outputs[0]
m=node('VectorMath',{0:pos,1:(1,.14,-.69)});m.operation='DOT_PRODUCT'
slant=m.outputs[1]
ramp=fade(slant,8.35,1.05,6.6)
y=node('SeparateXYZ',{0:pos}).outputs[1]
result=mix(color,(1,.826,.50,1),mul(ramp,fade(y,50,9,22),.31),"SCREEN")
out=g.nodes.new('NodeGroupOutput');out.location=(depth[result.node]*223+240,0);g.links.new(result,out.inputs[0])
for m in b.data.materials:
 if not m.use_nodes or not m.name.startswith('38 远景'):continue
 nt=m.node_tree
 for e in list(nt.nodes):
  if e.type!='EMISSION' or not e.inputs[0].is_linked:continue
  src=e.inputs[0].links[0].from_socket
  t=nt.nodes.new('ShaderNodeGroup');t.node_tree=g;t.location=e.location.copy();t.label='V5.4 · 远景'
  e.location.x+=265
  nt.links.new(src,t.inputs[0]);nt.links.new(t.outputs[0],e.inputs[0]);count+=1
print('materials',count,flush=True)
for sc in b.data.scenes:
 t=sc.node_tree;n=t.nodes
 n['Map Range.002'].inputs[3].default_value=.34
 n['Map Range.002'].inputs[4].default_value=.73
 n['Map Range'].inputs[4].default_value=.628
 n['Map Range.001'].inputs[4].default_value=.16
 n['Mix.002'].inputs[2].default_value=(.074,.068,.092,1)
 n['Math.001'].inputs[1].default_value=.126
 n['Math.002'].inputs[1].default_value=.153
 n['Kuwahara'].inputs[1].default_value=3
s.frame_set(1)
if mode=='out':
 s.render.filepath='//VI54-'
 note=b.data.texts.new("00 · V5.4 美术说明");note.write("两个场景共用 54 | 天光 与 54 | 远景薄染 节点组。光带依据世界坐标，不绑定主镜头。人物使用原有着色。两场景的合成器分别处理线条、透光和色块。")
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=os.path.abspath('VI-54.blend'),compress=True)
s.render.use_persistent_data=True
for j in sys.argv[sys.argv.index('--')+2:]:
 s.frame_set(int(j));s.render.resolution_y=1131 if j=='0' else 900;s.render.resolution_percentage=(75 if int(j)<289 else 58) if mode=='out' else 47;s.cycles.samples=(5 if int(j)<289 else 3) if mode=='out' else 2
 s.render.filepath=os.path.abspath('v54/'+mode+j+'.png');b.ops.render.render(write_still=True)
