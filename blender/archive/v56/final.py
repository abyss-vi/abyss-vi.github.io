import bpy as b,json,os
from mathutils import Vector as V
s=b.context.scene;dg=b.context.evaluated_depsgraph_get()
routes=json.load(open('v56/routes.json'))
for j,route in enumerate(routes):
 hits=[]
 for i,(p,f,l,u) in enumerate(route):
  p,f,u=map(V,(p,f,u));r=f.cross(u)
  for x,y in [(0,0),(-1,1),(1,1),(-1,-1),(1,-1),(1,0),(-1,0),(0,1),(0,-1)]:
   h,q,n,idx,o,_=s.ray_cast(dg,p,(f+l*(x*r+y*.5625*u)).normalized(),distance=1.5)
   if h:hits.append((round((q-p).length,3),i,o.name))
 print('CHECK',j,len(hits),min(hits,default=None),flush=True)
 json.dump(hits,open('v56/hit%d.json'%j,'w'),ensure_ascii=False)
print('stats',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH' and not o.hide_render),sum(o.type=='MESH' and not o.hide_render for o in s.objects),flush=True)
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.cycles.samples=2;s.render.use_persistent_data=True
for j,times in [(2,[1,289,577]),(1,[1,145,289,433,577]),(0,[1,145,289,385,433,529])]:
 s.camera=b.data.objects[['56 · 井心环绕','56 · 穿过内拱','56 · 三人登岸'][j]]
 for i in times:
  s.frame_set(i);s.render.filepath=os.path.abspath('v56/f%d_%03d.png'%(j,i));b.ops.render.render(write_still=True)
