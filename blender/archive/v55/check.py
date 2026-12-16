import bpy as b,os,numpy as np
s=b.context.scene
s.render.resolution_percentage=48;s.cycles.samples=3;s.render.use_persistent_data=True
def read(i):
 s.frame_set(i)
 print(i,s.camera.name,flush=True)
 assert s.camera.name.startswith('55')
 return np.array([a.value for o in s.objects if o.type=='MESH' and o.data.shape_keys for a in o.data.shape_keys.key_blocks]+[o.data.energy for o in s.objects if o.type=='LIGHT'])
a=read(1);assert np.allclose(a,read(577),atol=.00001);assert np.max(abs(a-read(145)))>.5
for i in [1,145]:
 read(i);s.render.filepath=os.path.abspath('v55/check%d.png'%i);b.ops.render.render(write_still=True)
