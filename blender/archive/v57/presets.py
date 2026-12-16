import bpy as b,json,os
from mathutils import Vector as V,Matrix
s=b.context.scene
s.render.use_persistent_data=True
s.render.resolution_x=1909;s.render.resolution_y=1350
obs=json.load(open('w57/dist/views.json'))
s.timeline_markers.clear()
s.frame_set(2)
cam=b.data.objects.new('Refresh',b.data.cameras.new('Refresh'))
s.collection.objects.link(cam);s.camera=cam;cam.data.clip_end=1600;cam.data.clip_start=.025
for i in [61,62,294,45,21,22,70,292,295,296,297,290,1]:
 name,p,f,t,u=obs[str(i)]
 cam.matrix_world=Matrix([V(f).cross(V(u)),V(u),-V(f)]).transposed().to_4x4();cam.location=p;cam.data.lens=18/t
 s.render.resolution_percentage=100 if i==1 else 67;s.cycles.samples=6 if i==1 else 3
 s.render.filepath=os.path.abspath('v57/art%d.png'%i);b.ops.render.render(write_still=True)
