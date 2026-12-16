from pathlib import Path as P
import subprocess
d=P('w57/dist/art')
files=list(P('v57').glob('art*.png'))
assert len(files)==13
for f in files:
 n=f.stem[3:]
 subprocess.run(['convert',str(f),'-quality','95','-write',str(d/(n+'.jpg')),'-thumbnail','270x166^','-gravity','center','-extent','270x166','-quality','87',str(d/('t'+n+'.jpg'))],check=True)
