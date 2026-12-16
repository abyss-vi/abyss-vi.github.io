import os,random,math,bpy as b
from math import *
from mathutils import Vector as V
s=b.context.scene;random.seed(444)
R=random.uniform;C=random.choice
X,Y,Z=[V(p) for p in [(1,0,0),(0,1,0),(0,0,1)]]
def P(x,y,z):return V(((x-954.5)*z/1527.2,z,(675-y)*z/1527.2))
def group(n):
 global co
 co=b.data.collections.new(n);s.collection.children.link(co)
def obj(n,data):
 o=b.data.objects.new(n,data);co.objects.link(o);return o
iron=None
def reset():
 global vs,fs,ms
 vs=[];fs=[];ms=[]
reset()
def flush(n,bev=0):
 if not vs:return
 me=b.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=obj(n,me)
 mats=list(dict.fromkeys(ms))
 for m in mats:me.materials.append(m)
 me.polygons.foreach_set('material_index',[mats.index(q) for q in ms])
 if bev:
  mod=o.modifiers.new('磨边','BEVEL');mod.width=bev;mod.segments=2
 reset();return o
def face(ids,m):fs.append(ids);ms.append(m)
def layers(a,m,cap=True,loop=False):
 k=len(vs);N=len(a[0])
 for row in a:vs.extend(row)
 for j in range(len(a)-1+int(loop)):
  p=k+j*N;q=k+((j+1)%len(a))*N
  for i in range(N):
   h=(i+1)%N;face((p+i,p+h,q+h,q+i),m)
 if cap:face(tuple(reversed(range(k,k+N))),m);face(tuple(range(q,q+N)),m)
def basis(d):
 d=V(d).normalized();u=d.cross(Z if abs(d.z)<.92 else Y).normalized();return u,d.cross(u)
def box(p,a,h,d,m):
 p=V(p);a=V(a)/2;h=V(h)/2;d=V(d)/2
 layers([[p+a*i+h*j+d*k for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in (-1,1)],m)
def dirs(d,n):
 u,v=basis(d);return [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
def rod(a,h,r,m,t=None,n=9):
 a=V(a);h=V(h);w=dirs(h-a,n);layers([[p+v*l for v in w] for p,l in [(a,r),(h,r if t==None else t)]],m)
def band(p,d,r,w,h,m,n=48):
 D=dirs(d,n);layers([[p+v*l+d*z for v in D] for l,z in [(r,-h/2),(r,h/2),(r-w,h/2),(r-w,-h/2)]],m,False,True)
def boulder(p,r,m,rough=.27):
 D=dirs(Z,8);layers([[V(p)+V((v.x*r[0]*l,v.y*r[1]*l,r[2]*z))*R(1-rough,1+rough) for v in D] for z,l in [(-.85,.56),(-.22,1),(.48,.88),(.85,.4)]],m)
def vine(p,l,w,m=iron):
 for i in range(6):
  h=p+V((R(-1,1)*w*2,R(-1,1)*w,-l/6));rod(p,h,w,m,w*.75,5);w*=.75;p=h
from mathutils.noise import noise as ns,fractal
def N(p):return ns(p,noise_basis='PERLIN_NEW')
def sm(o):
 for f in o.data.polygons:f.use_smooth=True
 return o
def gr(p,rx,ry,rz,m,n=10,k=6,rough=.16,shear=0):
 D=dirs(Z,n);ar=[]
 for j in range(k+1):
  a=-1.52+3.04*j/k;z=sin(a);w=cos(a)**.67
  row=[]
  for e in D:
   h=e*w+Z*z;q=h*(1+rough*(N(h*2+p)+.5*N(h*4+p)))
   row.append(p+V((q.x*rx+shear*q.z,q.y*ry,q.z*rz)))
  ar.append(row)
 layers(ar,m)
def tube(points,r,m,n=6,end=.12):
 rows=[];u=None
 for i,p in enumerate(points):
  d=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
  if u==None:u=basis(d)[0]
  v=d.cross(u).normalized();u=v.cross(d)
  w=r*(1-(1-end)*i/(len(points)-1))
  rows.append([p+w*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
 layers(rows,m)
def tendril(p,l,r,m,lean=0):
 a=R(0,tau);e=X*cos(a)+Y*sin(a);q=[]
 for i in range(13):
  t=i/12
  q.append(p-Z*l*t+e*l*(.053*sin(t*7+a)*sin(t*pi)+lean*t)+Z.cross(e)*l*.027*sin(t*12))
 tube(q,r,m,5)
import json
group('56 · 内拱 | 潮痕与旧测井台')
m=list(b.data.materials)
dark,cu,au,blue=m[21],m[37],m[34],m[38]
rock=[m[70],m[76],m[133],m[70]]
p=V((10.16,36.6,6.25));N0=-X
def disk(q,r,h,M):
 rod(q+X*h,q,r,M,r*.986,56)
disk(p,2.08,2.48,rock[1])
for r,dx,w,h,M in [(2.09,.02,.24,.27,blue),(1.94,.18,.062,.11,au),(1.78,.045,.24,.15,cu),(1.55,.075,.08,.14,au),(1.42,.12,.12,.29,blue),(.89,.15,.062,.19,cu),(.68,.18,.1,.17,au)]:
 band(p-X*dx,X,r,w,h,M,64)
disk(p-X*.08,1.48,.15,dark)
disk(p-X*.26,.58,.28,blue)
for j in range(48):
 a=tau*j/48;d=Y*cos(a)+Z*sin(a);t=X.cross(d)
 q=p+d*1.675-X*.145
 box(q,X*.096,d*.175,t*.178,C([cu,blue,m[55]]))
 if j%3==0:
  rod(q,q-X*.15,.052,au,.035,8)
  box(p+d*1.09-X*.135,X*.13,d*.372,t*.064,cu)
 if j%8==0:
  tube([p-X*.22+d*(.27+t1*.77)+t*.18*sin(t1*pi) for t1 in [i/12 for i in range(13)]],.071,au,7,.4)
gr(p-X*.32,.22,.29,.29,m[25],16,10,.025)
flush('A · 六瓣仪盘和分度刻环')
for j in range(32):
 y=32.7+j*.25;h=3.76+.14*sin(j*.32)
 if j in (2,3,27):continue
 x=9.1+.84*cos(j*.19)
 box(V(((x+13.7)/2,y,h)),X*(13.7-x),Y*.247,Z*R(.21,.41),C(rock))
 box(V((x,y,h)),X*.18,Y*.24,Z*.32,cu if j%4 else au)
 if j%4==0:
  q=V((x,y,h))
  rod(q,q+Z*.69,.047,blue,n=7);band(q+Z*.63,Z,.073,.024,.074,au,10)
  rod(q,q+X*3-Z*1.54,.14,blue,.25)
  if j>4 and j<24:
   q0=V((9.1+.84*cos((j-4)*.19),y-1,3.76+.14*sin((j-4)*.32)))
   tube([q.lerp(q0,k/10)+Z*(.62-.15*sin(k*pi/10)) for k in range(11)],.021,cu,6,1)
 for i in range(3):
  q=V((x+R(0,.42),y+R(-.14,.14),h+.14))
  gr(q,.23,.16,.12,m[86],7,4)
  if random.random()<.54:tendril(q-X*.21,R(.32,1.68),R(.024,.054),m[86],.18)
flush('B · 风蚀台沿、链栏和垂根')
for j in range(3):
 pts=[V((9.95+.42*sin(i*.21)+j*.18,34.9+j*.29-.055*i,7.36+.27*i)) for i in range(26)]
 tube(pts,.073 if j else .135,cu if j else blue,9,1)
 for k in range(2,26,5):
  rod(pts[k],pts[k]+X*2,.124,blue,.18)
  band(pts[k],(pts[k]-pts[k-1]).normalized(),.18,.06,.08,au,12)
for j in range(150):
 y=R(31.4,39.8);z=R(2,10.8)
 if (y-36.6)**2+(z-6.25)**2<5.7:continue
 h,q,n,_,o,_=s.ray_cast(b.context.evaluated_depsgraph_get(),V((6,y,z)),X,distance=8)
 if not h or o.name.startswith(('A · 六','B · 风')):continue
 boulder(q,[R(.09,.31),R(.14,.63),R(.12,.39)],C(rock))
flush('C · 归岩的管束和剥落石片')
for sc in b.data.scenes:
 if co.name not in sc.collection.children:sc.collection.children.link(co)
routes=[]
for j,name in enumerate(['井心环绕','穿过内拱','三人登岸']):
 route=[];last=None
 d=b.data.cameras.new(name);c=obj('56 · '+name,d);d.clip_start=.024;d.clip_end=1600;c.rotation_mode='QUATERNION'
 for i in range(577):
  u=i/576;a=tau*u
  if j==0:q=V((-2+6*sin(a),42-6*cos(a),1+2*cos(2*a)));target=V((-2,42,3));lens=17
  if j==1:
   q=V((3+2.5*sin(pi*u),23+26*u,2.2+3*u));a=.36+1.13*exp(-((u-.51)/.258)**2)-.69*u**3;target=q+V((sin(a),cos(a),.26+.13*sin(pi*u)));lens=19
  if j==2:
   a=.15+.78*u;q=V((7.9-3.52*cos(a),19.55+3.12*sin(a),-2.37-.59*sin(.64*pi*u)));target=V((7.88,19.55,-3.08));lens=32
  f=(target-q).normalized();r=f.to_track_quat('-Z','Y')
  if last and last.dot(r)<0:r.negate()
  last=r;c.location=q;c.rotation_quaternion=r;d.lens=lens
  route.append([list(q),list(f),18/lens,list(r@Z)])
  if i%4==0:
   for k in ['location','rotation_quaternion']:c.keyframe_insert(data_path=k,frame=i+1)
 routes.append(route)
json.dump(routes,open('v56/routes.json','w'))
s.camera=b.data.objects['56 · 井心环绕'];s.render.resolution_x=1920;s.render.resolution_y=1080;s.frame_set(1)
s.render.filepath='//frames/VI56_'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('VI-56.blend'),compress=True)
