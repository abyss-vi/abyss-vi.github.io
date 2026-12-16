import bpy as b
from mathutils import Vector as V
s=b.context.scene
for o in s.objects:
 if o.type!='MESH':continue
 if any(k in o.name for k in ['整块岩床','脚','靴','鞋','足','投影','阴影','影子']):
  q=o.matrix_world@(sum(map(V,o.bound_box),V())/8)
  print(o.users_collection[0].name[:2],o.name,*[round(x,3) for x in q],*[round(x,2) for x in o.dimensions],[m.name for m in o.data.materials][:6])
for sc in b.data.scenes:
 print(sc.name,sc.cycles.samples,sc.cycles.use_denoising,sc.use_nodes)
 if sc.use_nodes:print([(n.name,n.type) for n in sc.node_tree.nodes])
