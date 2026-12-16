import numpy as np,gzip,struct
from scipy.spatial import cKDTree
from pathlib import Path
d=Path('w55/dist')
leaf=np.load('v55/leaf.npy')
tree=cKDTree(leaf[:,:3])
for name in ['fine','draft','lite']:
 raw=gzip.decompress((d/(name+'.bin')).read_bytes());i=0;mask=bytearray()
 while i<len(raw):
  no,n,m,*v=struct.unpack_from('<III6f',raw,i);i+=36
  if no in [33,107]:
   p=(np.frombuffer(raw,'<u2',3*n,i).reshape(3,n).cumsum(1)%65536).T/65535*np.array(v[3:])+v[:3]
   r,ix=tree.query(p)
   a=np.where(r<.0025,leaf[ix,3],0)
   mask.extend(np.round(a/.055*255).astype('u1').tobytes());print(name,no,n,(a>0).sum())
  i=(i+n*9+m*4+3)&~3
 (d/(name+'.wind.bin')).write_bytes(mask)
np.load('v55/dust.npy').astype('<f4').tofile(d/'dust.bin')
