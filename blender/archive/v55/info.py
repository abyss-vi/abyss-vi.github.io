import bpy
for c in bpy.data.collections:
 if c.name[:6] in ['37 · D','41 · D','46 · D','47 · A','47 · B','51 · C']:
  for o in c.objects:print(c.name[:2],o.name,o.type,len(o.data.vertices) if o.type=='MESH' else 0,tuple(round(a,1) for a in o.dimensions),[m.name for m in o.data.materials][:4])
