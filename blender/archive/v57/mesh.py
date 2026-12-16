import numpy as np,gzip,struct
from scipy.spatial import cKDTree
from pathlib import Path as P
a=np.load('v57/tail.npy');tree=cKDTree(a[:,:3])
for level in ['draft','lite','fine']:
 name=level+'.bin';raw=bytearray(gzip.decompress((P('w56/dist')/name).read_bytes()));i=0
 while i<len(raw):
  no,n,m,*v=struct.unpack_from('<III6f',raw,i);i+=36
  if no==99:
   p=(np.frombuffer(raw,'<u2',3*n,i).reshape(3,n).cumsum(1)%65536).T/65535*np.array(v[3:])+v[:3]
   r,j=tree.query(p);p+=a[j,3:]-a[j,:3];print(level,n,r.max())
   lo=p.min(0);span=p.max(0)-lo
   struct.pack_into('<6f',raw,i-24,*lo,*span)
   q=np.rint((p-lo)/span*65535).astype('<u2')
   raw[i:i+6*n]=np.diff(q,axis=0,prepend=np.zeros((1,3),'<u2')).T.tobytes()
  i=(i+n*9+m*4+3)&~3
 (P('w57/dist')/name).write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
