import bpy as b,numpy as np
from mathutils import Vector as V
g=next(o for o in b.context.scene.objects if o.name.startswith('整块岩床'))
def z(x,y):
 p=g.matrix_world.inverted()@V((x,y,2));h,q,_,_=g.ray_cast(p,V((0,0,-1)));return (g.matrix_world@q).z
for o in b.context.scene.objects:
 if o.type=='MESH' and o.users_collection[0].name[:2] in ['43','44','45']:
  c=o.matrix_world@(sum(map(V,o.bound_box),V())/8)
  if c.z>z(c.x,c.y)+.09:continue
  p=[o.matrix_world@v.co for v in o.data.vertices]
  print(o.name,*[round(i,3) for i in c],round(min(q.z-z(q.x,q.y) for q in p),4),round(z(c.x,c.y),3))
