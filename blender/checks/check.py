import bpy as b,os
s=b.context.scene;ss=s.sequence_editor.sequences
assert len(ss)==14
for x in ss:
 assert x.filepath.startswith('//') and os.path.isfile(b.path.abspath(x.filepath))
for i in range(1,1921):assert sum(x.frame_final_start<=i<x.frame_final_end for x in ss)==1
print('OK 1920 frames',flush=True)
s.render.resolution_percentage=33
for i in [1,193,769,1057,1249,1873]:
 s.frame_set(i);s.render.filepath=os.path.abspath('v59/test%d.png'%i);b.ops.render.render(write_still=True)
