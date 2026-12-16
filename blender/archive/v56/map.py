import bpy as b
from mathutils import Vector as V
s=b.context.scene
for co in b.data.collections:
 if co.name.startswith(('53 · B','52 · A','44 · A','43 · A','42 · A','50 · C')):
  for o in co.objects:
   if o.type=='MESH':print(co.name[:2],o.name,*[round(v,2) for v in (o.matrix_world@(sum(map(V,o.bound_box),V())/8))],*[round(v,2) for v in o.dimensions])
