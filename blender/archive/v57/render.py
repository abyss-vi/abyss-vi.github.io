import bpy as b,sys,os
s=b.context.scene;tag=sys.argv[-1];s.render.use_persistent_data=True;s.render.resolution_percentage=100;s.render.resolution_x=960;s.render.resolution_y=540;s.cycles.samples=4
for k,i in [(2,577),(0,145),(1,145),(0,1),(2,289),(0,385)]:
 s.camera=b.data.objects[['56 · 井心环绕','56 · 穿过内拱','56 · 三人登岸'][k]]
 s.frame_set(i);s.render.filepath=os.path.abspath('v57/%s%d_%03d.png'%(tag,k,i));b.ops.render.render(write_still=True)
