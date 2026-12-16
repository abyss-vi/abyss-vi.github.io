import bpy as b,os,json,math
s=b.context.scene
for sc in b.data.scenes:print(sc.name,len(sc.objects),sc.camera.name)
c=b.data.objects['Orbit VI'];s.camera=c
data=[]
for i in range(1,290):
 s.frame_set(i);M=c.matrix_world
 data.append([list(M.translation),list(-M.col[2].xyz.normalized()),18/c.data.lens,list(M.col[1].xyz.normalized())])
 if i%24==1:print(i,*[round(v,2) for v in sum(data[-1][:2],[])],c.data.lens,flush=True)
json.dump(data,open('v56/orbit.json','w'))
s.render.resolution_x=480;s.render.resolution_y=270;s.render.resolution_percentage=100;s.cycles.samples=1;s.render.use_persistent_data=True
for i in range(1,289,24):
 s.frame_set(i);s.render.filepath=os.path.abspath('v56/a%03d.png'%i);b.ops.render.render(write_still=True)
