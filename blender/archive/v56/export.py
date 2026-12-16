import bpy as b,json, numpy as np
from mathutils import Vector
from pathlib import Path
s=b.context.scene
d=Path('v56/raw');d.mkdir(exist_ok=True)
cams={}
for m in sorted(s.timeline_markers,key=lambda m:m.frame):
 c=m.camera
 if not c:continue
 M=c.matrix_world
 cams[m.frame]=[m.name,list(M.translation),list(-M.col[2].xyz.normalized()),float(c.data.sensor_width/c.data.lens*.5),list(M.col[1].xyz.normalized())]
s.frame_set(1);b.context.view_layer.update()
(d/'cams.json').write_text(json.dumps(cams,ensure_ascii=False))
mats=list(b.data.materials)
(d/'mats.json').write_text(json.dumps([[m.name,list(m.diffuse_color)[:3]] for m in mats],ensure_ascii=False))
def read(arr,prop,n=3,dtype=np.float32):
 a=np.empty(len(arr)*n,dtype=dtype);arr.foreach_get(prop,a);return a.reshape(-1,n) if n>1 else a
for no,co in enumerate(b.data.collections):
 if not co.name.startswith("56 ·"):continue
 print(no,co.name,flush=True)
 ps=[];ts=[];mn=[];cl=[];norm=[];off=0
 for o in co.objects:
  if o.type!='MESH' or o.hide_render:continue
  me=o.data
  if not len(me.polygons):continue
  p=read(me.vertices,'co')
  M=np.array(o.matrix_world,dtype=np.float32);p=p@M[:3,:3].T+M[:3,3]
  t=read(me.loop_triangles,'vertices',3,np.int32)
  attrs=me.color_attributes
  mm=np.array([mats.index(m) if m else 0 for m in me.materials],np.uint8)[read(me.loop_triangles,'material_index',1,np.int32)]
  colors=np.zeros((len(p),3),np.float32)
  if attrs:
   a=attrs[0];col=read(a.data,'color',4)[:,:3]
   if a.domain=='POINT':colors=col
   else:colors[read(me.loops,'vertex_index',1,np.int32)]=col
   if not ps:print(co.name,len(attrs),a.name,a.domain,colors.min(0),colors.max(0))
  nm=read(me.vertices,'normal')@np.linalg.inv(M[:3,:3]);nm/=np.linalg.norm(nm,axis=1,keepdims=True).clip(1e-6)
  ps.append(p);ts.append(t+off);mn.append(mm);cl.append(colors);norm.append(nm);off+=len(p)
 if ps:np.savez(d/('%03d.npz'%no),p=np.concatenate(ps),t=np.concatenate(ts),m=np.concatenate(mn),c=np.concatenate(cl),n=np.concatenate(norm),name=co.name)
