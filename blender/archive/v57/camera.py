import bpy as b,numpy as np,json,os
from mathutils import Quaternion as Q,Vector as V
s=b.context.scene;c=b.data.objects['56 · 三人登岸']
routes=json.load(open('v56/routes.json'));c.data.lens=24
p=np.array([o.matrix_world@V(v) for o in s.objects if o.type=='MESH' and o.users_collection[0].name[:2] in ('43','44','45') and not o.hide_render for v in o.bound_box])
worst=0
for i,row in enumerate(routes[2]):
 q=V(row[1]).to_track_quat('-Z','Y')@Q((1,0,0),-.077+.017*i/576)
 if i%4==0:
  c.rotation_quaternion=q;c.keyframe_insert(data_path='rotation_quaternion',frame=i+1)
 row[1]=list(q@V((0,0,-1)));row[2]=.75;row[3]=list(q@V((0,1,0)))
 t=(p-row[0])@np.array(q.to_matrix());worst=max(worst,np.max(abs(t[:,:2]/t[:,2:]/[.75,.75*.5625])))
print('FRAMING',worst,flush=True)
json.dump(routes,open('v57/routes.json','w'))
s.frame_set(1);b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('VI-57.blend'),compress=True)
