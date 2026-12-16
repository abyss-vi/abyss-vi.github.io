import json,subprocess
from pathlib import Path
d=Path('w57/dist')
h=Path('w56/dist/history.html').read_text()
a,s=h.split('const frames=')
f,end=s.split(',g=id=>',1);f=json.loads(f)
for i,(key,name) in enumerate([('0_145','西岸群塔'),('1_145','内拱'),('2_577','三人登岸')]):
 for version in ['5.6','5.7']:
  file='v57/'+('old' if version=='5.6' else 'final' if i==2 else 'new')+key+'.png'
  img='log/'+Path(file).stem+'-57.jpg'
  subprocess.run(['convert',file,'-quality','96',d/img],check=True)
  f[1].append([version,name+' · '+version,img,file])
f[0].append(['V5.7','三人登岸 · 全身构图与脚底软影',img,file,2528,3932743])
h=a+'const frames='+json.dumps(f,ensure_ascii=False)+',g=id=>'+end
h=h.replace("if(location.hash==='#compare')", """if(['#trio','#west','#arch'].includes(location.hash)){chapter(1);update(frames[1].length-1-({'#west':4,'#arch':2,'#trio':0})[location.hash]);g('diff').click()}
if(location.hash==='#compare')""")
(d/'history.html').write_text(h)
