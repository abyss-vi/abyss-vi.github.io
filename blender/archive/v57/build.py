import bpy as b,numpy as np,os
from math import sin,cos
from mathutils import Vector as V
s=b.context.scene
g=next(o for o in s.objects if o.name.startswith('整块岩床'))
def z(x,y):
 p=g.matrix_world.inverted()@V((x,y,2));h,q,_,_=g.ray_cast(p,V((0,0,-1)));return (g.matrix_world@q).z
pairs=[]
for o in list(b.data.collections)[99].objects:
 M=o.matrix_world;I=M.inverted()
 for v in o.data.vertices:
  p=M@v.co;q=p.copy()
  if not o.name.startswith('83'):
   t=min(1,max(0,(p.x-8.89)/.33));a=.73*t*t*(3-2*t)
   x=p.x-8.89;h=p.z+3.355
   q.x=8.89+x*cos(a)-h*sin(a);q.z=-3.355+x*sin(a)+h*cos(a)
   v.co=I@q
  pairs.append([*p,*q])
 o.data.update()
 print(o.name,min(q.z-z(q.x,q.y) for q in [M@v.co for v in o.data.vertices]),flush=True)
np.save('v57/tail.npy',pairs)
# Local ambient occlusion mask, world XY on the sloping rock
w=1024
y,x=np.mgrid[0:w,0:w].astype('f');x=6+(x+.5)*4/w;y=18+(y+.5)*4/w
shadow=np.zeros_like(x)
for a,h in [(7.286,19.214),(7.105,19.269),(8.078,19.493),(7.952,19.333),(8.892,19.982),(8.796,19.797)]:
 dx=x-a;dy=y-h
 shadow+=.60*np.exp(-((dx+.33*dy)/.092)**2-(dy/.132)**2)+.20*np.exp(-((dx-.028)/.16)**2-(dy/.195)**2)
for a,h in [(7.20,19.23),(8.02,19.41),(8.85,19.9)]:
 shadow+=.18*np.exp(-((x-a-.19)/.38)**2-((y-h+.08+.32*(x-a))/.21)**2)
mask=b.data.images.new('57 | 六处落脚点 · 软影',width=w,height=w,alpha=True)
mask.colorspace_settings.name='Non-Color'
a=np.ones((w,w,4),'f');a[:,:,:3]=np.minimum(.78,shadow)[:,:,None];mask.pixels.foreach_set(a.ravel());mask.update();mask.pack()
nt=b.data.materials['岩径'].node_tree
def node(k,x,y):
 n=nt.nodes.new('ShaderNode'+k);n.location=(x,y);return n
geo=node('NewGeometry',-240,-650)
v=node('VectorMath',-20,-650);v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.25,.25,0);v.inputs[2].default_value=(-1.5,-4.5,0)
tex=node('TexImage',200,-650);tex.image=mask;tex.extension='CLIP'
e=nt.nodes['Emission'];src=e.inputs[0].links[0].from_socket
mix=node('MixRGB',e.location.x,e.location.y);mix.blend_type='MULTIPLY';mix.inputs[2].default_value=(.14,.12,.2,1)
e.location.x+=245
for a,h in [(geo.outputs[0],v.inputs[0]),(v.outputs[0],tex.inputs[0]),(tex.outputs[0],mix.inputs[0]),(src,mix.inputs[1]),(mix.outputs[0],e.inputs[0])]:nt.links.new(a,h)
for sc in b.data.scenes:
 t=sc.node_tree;n=t.nodes
 n['Map Range.001'].inputs[1].default_value=29;n['Map Range.001'].inputs[2].default_value=83;n['Map Range.001'].inputs[4].default_value=.085
 n['Map Range.002'].inputs[3].default_value=.24
 n['Map Range.002'].inputs[4].default_value=.78
 n['Map Range'].inputs[4].default_value=.54
 out=n['Composite'];src=out.inputs[0].links[0].from_socket
 for j,(lo,hi,f,color) in enumerate([(18,64,.185,(.54,.565,.645,1)),(60,135,.32,(.905,.838,.738,1))]):
  r=n.new('CompositorNodeMapRange');r.location=out.location+V((0,-330));r.use_clamp=True
  for i,k in enumerate([lo,hi,0,f]):r.inputs[i+1].default_value=k
  m=n.new('CompositorNodeMixRGB');m.location=out.location.copy();m.inputs[2].default_value=color;m.label=['中景 · 灰蓝','深处 · 晨霞'][j]
  t.links.new(n['Render Layers'].outputs['Depth'],r.inputs[0]);t.links.new(r.outputs[0],m.inputs[0]);t.links.new(src,m.inputs[1]);src=m.outputs[0];out.location.x+=245
 t.links.new(src,out.inputs[0])
 sc.cycles.use_animated_seed=False;sc.cycles.samples=16;sc.render.filepath='//frames/VI57_'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('VI-57.blend'),compress=True)
