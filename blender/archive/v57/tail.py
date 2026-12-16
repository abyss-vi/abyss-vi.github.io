import bpy as b,numpy as np
from mathutils import Vector as V
g=next(o for o in b.context.scene.objects if o.name.startswith('整块岩床'))
def z(x,y):
 p=g.matrix_world.inverted()@V((x,y,2));h,q,_,_=g.ray_cast(p,V((0,0,-1)));return (g.matrix_world@q).z
for o in list(b.data.collections)[99].objects:
 p=[o.matrix_world@v.co for v in o.data.vertices]
 print(o.name,np.min(p,0),np.max(p,0),min(q.z-z(q.x,q.y) for q in p),flush=True)
