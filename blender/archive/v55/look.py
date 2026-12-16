import bpy
for c in bpy.data.collections:
 print(c.name,len(c.objects))
for o in bpy.context.scene.objects:
 if o.type=="LIGHT":print(o.name,o.data.energy)
