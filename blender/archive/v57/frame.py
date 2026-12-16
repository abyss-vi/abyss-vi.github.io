import bpy as b, numpy as np
from mathutils import Vector as V
s=b.context.scene;c=b.data.objects['56 · 三人登岸']
for i in (1,289,577):
 s.frame_set(i)
 for name in ['43','44','45']:
  p=np.array([c.matrix_world.inverted()@(o.matrix_world@V(v)) for o in s.objects if o.type=='MESH' and o.users_collection[0].name.startswith(name) and not o.hide_render for v in o.bound_box])
  t=p[:,:2]/(-p[:,2:]*np.array([1,.5625]))
  print(i,name,t.min(0),t.max(0),c.data.lens,flush=True)
