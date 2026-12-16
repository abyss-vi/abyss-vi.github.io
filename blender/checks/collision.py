import bpy as b,json
from mathutils import Vector as V
s=b.context.scene;dg=b.context.evaluated_depsgraph_get()
routes=json.load(open('v57/routes.json'))
result=[]
for j,(lo,hi) in enumerate([(1,576),(97,384),(385,576)]):
 hits=[];samples=0
 for i in range(lo,hi+1,2):
  p,f,l,u=routes[j][i-1]
  p,f,u=map(V,(p,f,u));r=f.cross(u)
  for x in [-1,-.5,0,.5,1]:
   for y in [-1,-.5,0,.5,1]:
    h,q,n,idx,o,_=s.ray_cast(dg,p,(f+l*(x*r+y*.5625*u)).normalized(),distance=1.5)
    samples+=1
    if h:hits.append((round((q-p).length,3),i,x,y,o.name))
 print('CHECK',j,samples,len(hits),min(hits,default=None),flush=True)
 result.append(dict(segment=j,samples=samples,hits=hits))
json.dump(result,open('v59/clearance.json','w'),ensure_ascii=False)
