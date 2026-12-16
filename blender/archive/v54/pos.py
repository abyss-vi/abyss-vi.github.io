import bpy as b
from mathutils import Vector as V
s=b.context.scene;s.frame_set(0);dg=b.context.evaluated_depsgraph_get()
for x in s.node_tree.nodes:
 print(x.name,getattr(x,'blend_type',''),[round(i.default_value,3) if type(i.default_value)==float else tuple(round(j,3) for j in i.default_value) if i.type=='RGBA' else '-' for i in x.inputs if not i.is_linked],x.outputs[0].default_value if x.type=='VALUE' else '')
for y in [120,280,395,510,670,780]:
 for x in [130,250,380,500,595,696,791,915,1010,1100]:
  h,p,n,i,o,_=s.ray_cast(dg,V(),V((x-600,960,424-y)).normalized())
  if h:print(x,y,*[round(f) for f in p],o.name[:9])
