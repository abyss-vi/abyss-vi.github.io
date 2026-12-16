import bpy as b,os
s=b.context.scene;s.render.use_persistent_data=True;s.render.resolution_x=1280;s.render.resolution_y=720;s.render.resolution_percentage=100
s.cycles.samples=4
for k,f in [(1,241),(0,145),(2,481)]:
 s.camera=b.data.objects[['56 · 井心环绕','56 · 穿过内拱','56 · 三人登岸'][k]]
 s.frame_set(f)
 s.render.filepath=os.path.abspath('v59/hd%d.png'%k)
 b.ops.render.render(write_still=True)
