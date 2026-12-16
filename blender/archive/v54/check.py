import bpy as b
from pathlib import Path
from mathutils import Vector
import json
d=json.loads(Path('v54/metrics.json').read_text())
s=b.context.scene
assert len(b.data.scenes)==2
for sc in b.data.scenes:
 print(sc.name,len(sc.objects),sc.camera.name,sc.render.resolution_x,sc.render.resolution_y,len(sc.timeline_markers))
for i in [0,1,73,145,217,288,290,291,292,293,294,295,296,297]:
 s.frame_set(i);print(i,s.camera.name,tuple(round(v,3) for v in s.camera.location))
 if i in (1,73,145,217,288):assert s.camera.name=='Orbit VI'
 if i==0:assert s.camera.name.startswith('01')
assert not b.utils.blend_paths()
assert sum(len(o.data.polygons) for o in s.objects if o.type=='MESH' and not o.hide_render)==d['faces']
assert b.data.scenes[0].camera.name.startswith('01')
assert set(b.data.scenes[0].objects)==set(s.objects)
for o in s.objects:
 if o.type=='MESH' and any(c.name.startswith('53 ·') for c in o.users_collection):
  assert not o.data.validate(verbose=False),o.name
print('OK')
groups=[g for g in b.data.node_groups if g.name.startswith('54 |')]
assert len(groups)==2
for g in groups:
 print(g.name,g.users)
 assert g.users>0 and all(l.is_valid for l in g.links)
for m in b.data.materials:
 if m.use_nodes:assert all(l.is_valid for l in m.node_tree.links)
assert all(sc.node_tree.nodes['Kuwahara'].inputs[1].default_value==3 for sc in b.data.scenes)
print('SHADERS OK')
