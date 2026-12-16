import json,subprocess
from pathlib import Path as P
for n in json.load(open('w54/dist/views.json')):
 f=P('v54/'+('out0' if n=='1' else ('out' if int(n)>289 else 'art')+n)+'.png')
 if not f.exists():continue
 d=P('w54/dist/art')
 subprocess.run(['convert',str(f),'-quality','94','-write',str(d/(n+'.jpg')),'-thumbnail','270x166^','-gravity','center','-extent','270x166','-quality','87',str(d/('t'+n+'.jpg'))],check=True)
