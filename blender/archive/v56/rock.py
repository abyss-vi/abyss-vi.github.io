import bpy as b,math,json
from mathutils import Vector as V
s=b.context.scene;dg=b.context.evaluated_depsgraph_get()
def hit(p,d,D=160):
 h,q,n,_,o,_=s.ray_cast(dg,V(p),V(d).normalized(),distance=D)
 if h:return o.name,tuple(round(i,2) for i in q),tuple(round(i,2) for i in n)
 return '-'
for z in range(1,11,2):
 for y in range(32,42,2):print(y,z,hit((0,y,z),(1,0,0),20))
for y in range(22,49,2):print('roof',y,hit((4,y,3),(0,0,1),18))
for i,m in enumerate(b.data.materials):
 if i in [21,25,29,30,32,33,34,37,38,53,55] or any(k in m.name for k in ['青苔','岩皮','铜绿','苔垫','页岩']):print(i,m.name)
