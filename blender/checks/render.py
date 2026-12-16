import bpy as b,os,sys
from mathutils import Vector as V
s=b.context.scene
s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.cycles.samples=1
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=8
s.render.image_settings.color_depth='8';s.render.image_settings.color_mode='RGB'
s.render.use_compositing=False
s.cycles.use_animated_seed=False
s.cycles.max_bounces=1
from pathlib import Path
s.render.use_overwrite=False
s.frame_step=2
s.render.image_settings.compression=12
for k,(name,lo,hi) in enumerate([('56 · 井心环绕',1,576),('56 · 穿过内拱',97,384),('56 · 三人登岸',385,576)]):
 s.camera=b.data.objects[name]
 s.frame_start=lo;s.frame_end=hi
 s.render.filepath=os.path.abspath('v59/frames/%d_'%k)
 b.ops.render.render(animation=True)
 print('DONE',name,flush=True)
