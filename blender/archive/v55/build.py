import bpy as b,numpy as np,math,os,json
s=b.context.scene
s.frame_set(1)
marks=[(m.name,m.frame,m.camera.name if m.camera else '') for m in s.timeline_markers]
b.data.texts.new('VI55-cameras.json').write(json.dumps(marks,ensure_ascii=False))
for m in s.timeline_markers:m.camera=None
s.render.fps=24;s.render.fps_base=1;s.frame_start=1;s.frame_end=576
def key(obj,attr,k,base=0,amp=1,phase=0):
 for i in range(16*k+1):
  setattr(obj,attr,base+amp*math.sin(math.tau*i/16+phase))
  obj.keyframe_insert(data_path=attr,frame=1+i*36//k)
def wave(o,D,k,label):
 if not o.data.shape_keys:o.shape_key_add(name='Basis')
 for j,d in enumerate(D):
  a=o.shape_key_add(name=label+str(j),from_mix=False)
  a.slider_min=-1
  a.data.foreach_set('co',np.ascontiguousarray(p+d,dtype=np.float32).ravel())
  key(a,'value',k,phase=j*math.pi/2)
def coords(o):
 a=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',a);return a.reshape(-1,3)
weights=[]
for i,c in enumerate(list(b.data.collections)):
 for o in c.objects:
  if o.type!='MESH' or o.hide_render:continue
  if i in (50,108,109):
   p=coords(o);x,y,z=p.T
   phase=.098*x+.06*z+i*2
   strength={50:1.35,108:2.4,109:1.7}[i]
   wave(o,[strength*np.stack([np.cos(a)*.85+.32*t,.15*np.sin(a),.22*np.sin(a)],1) for a,t in [(phase,1),(phase-math.pi/2,0)]],1,'云流')
   print('CLOUD',o.name,flush=True)
  if i in (33,107) and o.name.startswith(('D02','D11','D12')):
   p=coords(o);x,y,z=p.T
   e=np.empty(2*len(o.data.edges),np.int32);o.data.edges.foreach_get('vertices',e)
   u,v=e.reshape(-1,2).T
   lo=z.copy()
   for _ in range(32):
    old=lo.copy();np.minimum.at(lo,u,old[v]);np.minimum.at(lo,v,old[u])
    if np.array_equal(old,lo):break
   w=np.minimum(.055,(z-lo)*.155)
   a=x*1.43+y*.87
   wave(o,[np.stack([np.cos(t),np.cos(t+.6)*.42,np.sin(t)*.16],1)*w[:,None] for t in (a,a-math.pi/2)],4,'蕨叶')
   M=np.array(o.matrix_world);weights.append(np.column_stack((p@M[:3,:3].T+M[:3,3],w)))
   print('LEAF',o.name,w.max(),flush=True)
np.save('v55/leaf.npy',np.vstack(weights))
for o in s.objects:
 if o.type=='LIGHT':key(o.data,'energy',1,o.data.energy,o.data.energy*.093)
rng=np.random.default_rng(55)
m=b.data.materials.new('55 · 日照浮尘');m.use_nodes=True
n=m.node_tree.nodes.new('ShaderNodeEmission');n.inputs[0].default_value=(1,.78,.36,1);n.inputs[1].default_value=2.7
m.node_tree.links.new(n.outputs[0],m.node_tree.nodes['Material Output'].inputs[0])
c=b.data.collections.new('55 · 天光里的孢子');s.collection.children.link(c)
q=np.vstack([rng.uniform(a,h,(count,3)) for a,h,count in [([-11,13,-6],[12,32,6],350),([-26,27,-16],[26,65,21],540),([4,15,-4],[10,22,-1],110)]])
r=rng.uniform(.002,.012,(len(q),1));r[350:890]*=2.6
p=(q[:,None,:]+r[:,:,None]*np.vstack((np.eye(3),-np.eye(3)))).reshape(-1,3)
me=b.data.meshes.new('孢子');me.from_pydata(p.tolist(),[],[(i+a,i+d,i+f) for i in range(0,len(p),6) for a in (0,3) for d in (1,4) for f in (2,5)])
import bmesh
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
o=b.data.objects.new('55 · 浮游',me);c.objects.link(o);me.materials.append(m);o.visible_shadow=False
np.save('v55/dust.npy',np.column_stack((q,r)))
a=q[:,0]*2.25+q[:,1]*.9
wave(o,[np.repeat(np.stack([.68*np.cos(t),.43*np.sin(t),.52*np.sin(t)],1),6,axis=0) for t in (a,a-math.pi/2)],2,'上升气流')
for act in b.data.actions:
 if act.users:
  for fc in act.fcurves:
   if len(fc.keyframe_points) in (17,33,65):
    for pt in fc.keyframe_points:pt.interpolation='LINEAR'
s.frame_set(1)
print('CAM',s.camera.name,flush=True)
from mathutils import Vector as V,Matrix
_,p,f,t,u=json.load(open('w55/dist/views.json'))['1']
cam=b.data.objects.new('55 · 画集全景',b.data.cameras.new('55 · 画集全景'))
s.collection.objects.link(cam);s.camera=cam;cam.data.clip_end=1600;cam.data.clip_start=.025
cam.matrix_world=Matrix([V(f).cross(V(u)),V(u),-V(f)]).transposed().to_4x4();cam.location=p;cam.data.lens=18/t
s.render.resolution_x=1909;s.render.resolution_y=1350;s.render.resolution_percentage=100
s.render.filepath='//frames/VI55_'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('VI-55.blend'),compress=True)
