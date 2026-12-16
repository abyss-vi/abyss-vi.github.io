from pathlib import Path as P
import csv,base64,subprocess,json,hashlib
def read(n):return list(csv.reader(P('log48/'+n+'.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
a,b=[],[]
def img(fn):
 if not P(fn).exists():fn='Renders/'+fn
 q=subprocess.check_output(['convert',fn,'-thumbnail','1560x1104>','-quality','91','jpg:-'])
 return 'data:image/jpeg;base64,'+base64.b64encode(q).decode()
a,_=json.JSONDecoder().raw_decode(P('VI-53-History.html').read_text().split('const frames=',1)[1])[0]
d=json.loads(P('v54/metrics.json').read_text())
cap='吊城斜光、冷暖分区和远景笔触'
a.append(['V5.4',cap,img('v54/out0.png'),'v54/out0.png',d['meshes'],d['faces']])
for j,title in [(0,'画集全景'),(297,'东岸双拱'),(295,'南壁环窗'),(291,'南拱悬廊'),(73,'环绕 90°'),(145,'环绕 180°'),(217,'环绕 270°')]:
 for tag,fn in [('5.3','v53/out'),('5.4','v54/out')]:
  f=fn+str(j)+'.png'
  b.append([tag,title+(' · 调整前' if tag=='5.3' else ' · 调整后'),img(f),f])
P('VI-54-History.html').write_text(P('log48/history.html').read_text().replace('__STILLS__',json.dumps([a,b],ensure_ascii=False)))
print(len(a),len(b))
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
P('v54/Timeline.csv').write_bytes(P('v53/Timeline.csv').read_bytes())
with open('v54/Timeline.csv','a',newline='') as f:csv.writer(f).writerow(['V5.4',cap,'VI-54.blend','v54/out0.png','v54/build.py',*[d[k] for k in ('meshes','faces','cameras','markers','materials')],0,sha('VI-54.blend'),sha('v54/out0.png')])
web=P('w54/dist')
folder=web/'log';folder.mkdir(exist_ok=True)
for j,r in enumerate(a+b):
 name=f'log/{j}.jpg'
 (web/name).write_bytes(base64.b64decode(r[2].split(',')[1]));r[2]=name+'?v=54'
s=P('log48/history.html').read_text().replace('__STILLS__',json.dumps([a,b],ensure_ascii=False))
s=s.replace('<h1>还来之都</h1>','<a href="./" style="text-decoration:none;color:#e6d3a4;font-size:14px;white-space:nowrap">返回场景</a>').replace('>←<','>上张<').replace('>→<','>下张<').replace('padding:7px 10px','padding:7px 6px')
s=s.replace("chapter(0);\n</script>", """chapter(0);
if(location.hash==='#compare')g('diff').click();
</script>""")
(web/'history.html').write_text(s)
