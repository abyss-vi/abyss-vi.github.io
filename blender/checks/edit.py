import bpy as b,json
from pathlib import Path as P
d=P('v59/edit').resolve()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.name='V5.9 · 还来之都 / 试剪'
s.render.fps=24;s.frame_start=1;s.frame_end=1920;s.render.resolution_x=960;s.render.resolution_y=540;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard'
seq=s.sequence_editor_create()
rows=json.load(open(d/'shots.json'))
for i,r in enumerate(rows):
 s.timeline_markers.new('%02d · %s'%(i+1,r['name']),frame=r['start'])
 if i in [3,4,5,7,9]:continue
 n={2:'井心环绕 360°',6:'穿过内拱',8:'三人登岸'}.get(i,r['name'])
 if i in [2,6,8]:
  strip=seq.sequences.new_movie(n,str(d/'clip02.mp4'),1,193)
  assert strip.frame_duration==1056,strip.frame_duration
  strip.frame_offset_start=r['start']-193;strip.frame_offset_end=1248-{2:768,6:1056,8:1248}[i]
 else:strip=seq.sequences.new_movie(n,str(d/('clip%02d.mp4'%i)),1,r['start'])
 strip.color_tag=['COLOR_03','COLOR_04','COLOR_06','COLOR_02','COLOR_03'][sum(r['sec']>=x for x in [8,32,52,76])]
 strip.select=False
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.type='SEQUENCE_EDITOR';area.spaces.active.view_type='SEQUENCER_PREVIEW'
s.frame_set(1);s.render.filepath='//check/'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(d/'VI-59.blend'),relative_remap=True,compress=True)
