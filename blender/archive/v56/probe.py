import bpy as b,math,json
from mathutils import Vector as V
s=b.context.scene;dg=b.context.evaluated_depsgraph_get()
def hit(p,d,D=160):
 h,q,n,_,o,_=s.ray_cast(dg,V(p),V(d).normalized(),distance=D)
 if h:return o.name,tuple(round(i,2) for i in q),tuple(round(i,2) for i in n)
 return '-'
for x in range(3,15,2):
 for z in range(0,13,3):print(x,z,hit((x,42,z),(0,-1,0)))
for x in [-16,-14,-12,-10,-8,-6,-4]:
 for y in [8,12,16,20]:
  print('span',x,y,hit((x,y,2),(0,0,1),25))
