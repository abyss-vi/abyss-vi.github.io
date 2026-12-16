import numpy as np,json,csv,sys
from pathlib import Path
from PIL import Image
from hashlib import sha256
root=Path('v59')
routes=json.loads(Path('v57/routes.json').read_text())
for j,(lo,hi) in enumerate([(1,576),(97,384),(385,576)]):
 if len(sys.argv)>1 and j!=int(sys.argv[1]):continue
 rows=[];seen=set();prev=None
 for f in range(lo,hi+1,2):
  src=root/'frames'/('%d_%04d.png'%(j,f))
  img=Image.open(src);img.load();assert img.size==(640,360)
  key=sha256(img.tobytes()).hexdigest();assert key not in seen;seen.add(key)
  y=np.asarray(img.convert('L'),np.float32)
  p,d,t,u=routes[j][f-1]
  p1,d1,_,_=routes[j][f+1]
  omega=12*np.rad2deg(np.arccos(np.clip(np.dot(d,d1),-1,1)))
  small=y.reshape(45,8,80,8).mean((1,3))
  rows.append([f,(f-lo)/24,y.mean(),y.std(),0 if prev is None else abs(small-prev).mean(),omega,12*np.linalg.norm(np.subtract(p1,p)),key])
  prev=small
 with open(root/('audit%d.csv'%j),'w') as h:
  w=csv.writer(h);w.writerow(['frame','seconds','luma','contrast','adjacent_mae_80x45','angular_deg_s','travel_m_s','rgb_sha256']);w.writerows(rows)
 a=np.array([r[:-1] for r in rows]);delta=np.abs(np.diff(a[:,2]))
 print(j,len(seen),'max luma step',delta.max().round(2),'at',a[delta.argmax()+1,0],'min contrast',a[:,3].min().round(2),'top MAE',[(int(i[0]),round(i[4],2)) for i in sorted(a,key=lambda r:-r[4])[:3]],'angular range',a[:,5].min().round(2),a[:,5].max().round(2),'peak time',a[a[:,5].argmax(),1].round(2))
 if j==0:
  print('restart',a[261:264,:5].round(2))
  print('yaw',np.rad2deg(np.ptp(np.unwrap([np.arctan2(q[1][0],q[1][1]) for q in routes[0]]))))
