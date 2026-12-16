import numpy as np,json,gzip,struct,sys
from pathlib import Path as P
root=P('v56');dist=P('v56')
mats=np.array([v for name,v in json.load(open(root/'raw/mats.json'))])**.4545*255
mats[40:48]=[[202,178,147],[118,99,85],[74,59,65],[186,173,177],[247,242,232],[177,156,158],[202,185,179],[254,249,243]]
def colors(p,n,m,c,idx):
 x,y,z=p.T
 q=mats[m]
 char=56<=idx<=101
 if char:q=c.clip(0,1)**.455*255
 d=n@np.array([-.49,-.21,.84])
 f=.72+.18*d+.19*(d>-.08)+.06*(d>.6)
 if char:f=.8+.13*d+.13*(d>-.1)
 if idx in [14,17,38,48,110]:f=.87+.07*d+.06*(d>0)
 lit=q*f[:,None]
 if idx in [41,54]:lit+=np.array([64,58,36])*np.clip(1-(x-9.3)*.7,0,1)[:,None]
 if idx==8:
  k=np.abs(y-.082*x+.49*z-17.37+.06+.53*((x-1)/6).clip(0,1))
  light=np.clip((.81-k)*2.6,0,1)*np.clip((x+1)/4,0,1)*np.clip((z+8)*.46,0,1)
  for xx,yy in [(7.15,19.24),(7.99,19.43),(8.83,19.83)]:
   r=((x-xx-.22)/.42)**2+((y-yy+.13+.34*(x-xx-.22))/.27)**2
   light*=np.clip(r-.42,0,1)
   lit*=np.clip(r+.52,.49,1)[:,None]
  lit+=light[:,None]*[148,131,96]
 if idx in (50,108,109):lit=(q*.86+32)*(.915+.088*d[:,None])
 return np.uint8(lit.clip(0,255))
for lod in sys.argv[1:]:
 stream=bytearray();count=tri=0
 for f in sorted((root/lod).glob('*.npz')):
  a=np.load(f);idx=int(f.stem)
  p,t,m,c,n=[a[k] for k in 'ptmcn']
  # share vertices within each material
  codes=t.astype(np.int64)*256+m[:,None]
  key,it=np.unique(codes.ravel(),return_inverse=True);t=it.reshape(-1,3)
  j=key//256;p=p[j];n=n[j];m=key%256;c=c[j]
  col=colors(p,n,m,c,idx)
  lo=p.min(0);span=(p.max(0)-lo).clip(.0001);t=t.astype(np.int32)
  quant=np.rint((p-lo)/span*65535).clip(0,65535).astype(np.uint16)
  stream+=struct.pack('<III6f',idx,len(p),t.size,*lo,*span)
  stream+=np.diff(quant,axis=0,prepend=np.zeros((1,3),np.uint16)).T.tobytes()
  stream+=col.T.tobytes()
  stream+=np.diff(t.ravel(),prepend=0).astype(np.int32).reshape(-1,3).T.tobytes()
  while len(stream)%4:stream.append(0)
  count+=len(p);tri+=len(t)
 res=gzip.compress(gzip.decompress(P('w55/dist/'+lod+'.bin').read_bytes())+stream,compresslevel=6,mtime=0)
 (dist/(lod+'.bin')).write_bytes(res)
 print(lod,count,tri,len(stream),len(res),flush=True)
