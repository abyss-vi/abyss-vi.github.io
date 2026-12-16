import bpy as b,json
from mathutils import Vector as V
s=b.context.scene;dg=b.context.evaluated_depsgraph_get()
routes=json.load(open('v57/routes.json'))[2]
targets=[]
for j in [43,44,45]:
 group=[o for o in s.objects if o.type=='MESH' and o.users_collection[0].name.startswith(str(j)) and not o.hide_render]
 for o in group:
  if o.name.startswith(('01 ·','80 · 厚底','84 · 靴底','78 · 足底','81 · 弯尾')) or any(n in o.name for n in ['帽顶','长耳','耳尖','耳根','脸颊','脚踝','前爪','指节','袖口','背包','皮带扣']):
   targets.append((o.name,o.matrix_world@(sum(map(V,o.bound_box),V())/8)))
print(len(targets),flush=True)
issues=[]
for i in range(385,577,2):
 p=V(routes[i-1][0])
 for name,q in targets:
  h,a,n,idx,o,_=s.ray_cast(dg,p,(q-p).normalized(),distance=(q-p).length)
  if h and o.users_collection[0].name[:2] not in ['43','44','45','55'] and (q-a).length>.06:
   issues.append((i,name,o.name,round((q-a).length,3)))
print(len(issues),issues[:3])
json.dump({'targets':[i[0] for i in targets],'frames':96,'hits':issues},open('v59/sight.json','w'),ensure_ascii=False)
