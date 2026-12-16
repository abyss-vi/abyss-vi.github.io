'use strict';
let liveOnly=false,phase=0,pollen=null;
const {sin,cos,sqrt,hypot,atan2,asin,abs,max,min,floor}=Math;
const add=(a,b,s=1)=>a.map((v,i)=>v+b[i]*s), sub=(a,b)=>add(a,b,-1),dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],clamp=(v,a=0,b=1)=>min(b,max(a,v)),unit=a=>a.map(v=>v/hypot(...a));
function makeCam(p,f,t,up=[0,0,1]){
 let r=unit(cross(f,up)),u=unit(cross(r,f));return {p,f,r,u,t}
}
function sceneData(buf){
 let a=[],off=0;
 while(off<buf.byteLength){
  let [id,num,m]=new Uint32Array(buf,off,3),v=new Float32Array(buf,off+12,6);off+=36;
  let q=new Uint16Array(buf,off,num*3);off+=num*6;
  let col=new Uint8Array(buf,off,num*3);off+=num*3;
  let idx=new Int32Array(buf.slice(off,off+m*4));off=(off+4*m+3)&~3;
  let xyz=new Float32Array(num*3),co=new Uint8Array(num*3),tri=new Uint32Array(m);
  for(let j=0;j<3;j++){
   let u=0;for(let i=0;i<num;i++){u=(u+q[i+j*num])&65535;xyz[3*i+j]=v[j]+v[3+j]*u/65535;co[3*i+j]=col[i+j*num]}
  }
  for(let i=0,h=0,k=0;i<m;i+=3,h++){tri[i]=k+=idx[h];tri[i+1]=k+=idx[h+m/3];tri[i+2]=k+=idx[h+2*m/3]}
  a.push({id,num,xyz,co,tri,o:[v[0]+v[3]/2,v[1]+v[4]/2,v[2]+v[5]/2],rad:hypot(v[3],v[4],v[5])/2,point:new Float32Array(num*3),cloud:id===50||id===108||id===109})
 }
 return a
}
const near=.022,far=560;
function visible(g,c,ratio){
 let d=sub(g.o,c.p),z=dot(d,c.f),w=c.t,h=w*ratio;
 return z+g.rad>near&&z<far+g.rad&&abs(dot(d,c.r))<=z*w+g.rad*sqrt(1+w*w)&&abs(dot(d,c.u))<=z*h+g.rad*sqrt(1+h*h)
}
// Inverse depth and Gouraud lighting. The same visibility buffer handles double-click picking.
function raster(mesh,c,w,h,shade){
 let dep=new Float32Array(w*h),rgb=shade?new Uint32Array(w*h):null;
 let fx=w*.5/c.t,cx=w*.5-.5,cy=h*.5-.5,px=c.p[0],py=c.p[1],pz=c.p[2],R=c.r,U=c.u,F=c.f;
 for(let g of mesh){
  if(!visible(g,c,h/w))continue;
  let P=g.xyz,V=g.point,C=g.co,I=g.tri;
  for(let k=0;k<P.length;k+=3){
   let x=P[k]-px,y=P[k+1]-py,z=P[k+2]-pz;
   if(shade&&g.cloud){
    let a=.098*P[k]+.06*P[k+2]+g.id*2-phase,A=g.id===50?1.35:g.id===108?2.4:1.7;
    x+=A*(.85*sin(a+2*phase)+.32*sin(phase));y-=A*.15*cos(a+2*phase);z-=A*.22*cos(a+2*phase)
   }else if(shade&&g.wind&&g.wind[k/3]){
    let a=P[k]*1.43+P[k+1]*.87+4*phase,B=g.wind[k/3]*.055/255;
    x+=B*sin(a);y+=B*.42*sin(a+.6);z-=B*.16*cos(a)
   }
   let t=x*F[0]+y*F[1]+z*F[2];
   let d=t>(c.clip||near)?1/t:0;V[k]=cx+fx*d*(x*R[0]+y*R[1]+z*R[2]);V[k+1]=cy-fx*d*(x*U[0]+y*U[1]+z*U[2]);V[k+2]=d
  }
  for(let i=0;i<I.length;i+=3){
   let a=3*I[i],b=3*I[i+1],e=3*I[i+2],ad=V[a+2],bd=V[b+2],ed=V[e+2];
   if(!ad||!bd||!ed)continue;
   let ax=V[a],ay=V[a+1],bx=V[b],by=V[b+1],ex=V[e],ey=V[e+1];
   let l=max(0,Math.ceil(min(ax,bx,ex))),r=min(w-1,floor(max(ax,bx,ex)));
   if(l>r)continue;
   let top=max(0,Math.ceil(min(ay,by,ey))),bot=min(h-1,floor(max(ay,by,ey)));
   if(top>bot)continue;
   let dx=bx-ax,dy=by-ay,ux=ex-ax,uy=ey-ay,det=dx*uy-dy*ux;
   if(abs(det)<.002)continue;
   let s=1/det,du=uy*s,dv=-dy*s,iu=-ux*s,iv=dx*s;
   for(let y=top;y<=bot;y++){
    let u=(l-ax)*du+(y-ay)*iu,v=(l-ax)*dv+(y-ay)*iv;
    let start=l,end=r;
    if(r-l>28){
     let l0=0,r0=r-l;
     if(du>0)l0=max(l0,-u/du);else if(du<0)r0=min(r0,-u/du);
     if(dv>0)l0=max(l0,-v/dv);else if(dv<0)r0=min(r0,-v/dv);
     if(du+dv<0)l0=max(l0,(1-u-v)/(du+dv));else if(du+dv>0)r0=min(r0,(1-u-v)/(du+dv));
     if(r0<l0)continue;
     start+=floor(l0);end=l+Math.ceil(r0);u+=(start-l)*du;v+=(start-l)*dv
    }
    for(let x=start,j=y*w+x;x<=end;x++,j++,u+=du,v+=dv){
     if(u<-.00001||v<-.00001||u+v>1.00001)continue;
     let A=(1-u-v)*ad,B=u*bd,E=v*ed,D=A+B+E;
     if(D<=dep[j])continue;
     dep[j]=D;if(!rgb)continue;
     let d=1/D;A*=d;B*=d;E*=d;
     rgb[j]=(A*C[a]+B*C[b]+E*C[e])|((A*C[a+1]+B*C[b+1]+E*C[e+1])<<8)|((A*C[a+2]+B*C[b+2]+E*C[e+2])<<16)|(g.id<<24);
    }
   }
  }
 }
 return {dep,rgb,w,h}
}
function imageData(img){
 let el=document.createElement('canvas'),w=el.width=img.naturalWidth,h=el.height=img.naturalHeight,ctx=el.getContext('2d');
 ctx.drawImage(img,0,0);return new Uint32Array(ctx.getImageData(0,0,w,h).data.buffer);
}
function reference(mesh,c,img){
 const w=img.naturalWidth,h=img.naturalHeight;
 return {c,w,h,img,pixels:imageData(img),dep:raster(mesh,c,w,h,false).dep}
}
function noise(x,y){
 let a=floor(x),b=floor(y);
 let k=Math.imul(a,32971)+Math.imul(b,89371);
 x-=a;y-=b;x*=x*(3-2*x);y*=y*(3-2*y);
 return ((1-x)*(pr(k)*(1-y)+pr(k+89371)*y)+x*(pr(k+32971)*(1-y)+pr(k+122342)*y))
}
function pr(j){return (Math.imul(j^(j>>>11),0x5bd1e995)>>>0)*2.32830643654e-10}
function paint(view,c,ref,output){
 const {dep,rgb,w,h}=view,{c:s,pixels:T,w:tw,h:th,dep:Z}=ref;
 const delta=sub(c.p,s.p),dist=hypot(...delta),base=tw*.5/s.t;
 const v=[s.r,s.u,s.f].map((b,j)=>{
  let sc=(j==2?1:j==0?base:-base),inc=2*c.t/w;
  return [sc*dot(delta,b),sc*dot(c.f,b),sc*dot(c.r,b)*inc,sc*dot(c.u,b)*inc]
 });
 let [m,n,o]=v;
 for(let y=0,k=0;y<h;y++){
  let Y=h*.5-y-.5,X=.5-w*.5;
  let a=m[1]+m[2]*X+m[3]*Y,b=n[1]+n[2]*X+n[3]*Y,e=o[1]+o[2]*X+o[3]*Y;
  for(let x=0;x<w;x++,k++,a+=m[2],b+=n[2],e+=o[2]){
   let D=dep[k],j=k*4;
   if(!D){output[j]=239-50*y/h;output[j+1]=234-57*y/h;output[j+2]=223-54*y/h;output[j+3]=255;continue}
   let col=rgb[k],r=col&255,g=(col>>8)&255,bl=(col>>16)&255,z=1/D;
   let fog=min(.72,max(0,(z-25)*.0058));
   let light=clamp(.32+.016*(c.p[2]+z*(c.f[2]+((x-w*.5)*c.r[2]+Y*c.u[2])*2*c.t/w)));
   let mist=0;
   if(z>44){
    let X=(x-w*.5)*(2*c.t/w),L=Y*(2*c.t/w);
    let ex=c.p[0]+z*(c.f[0]+X*c.r[0]+L*c.u[0]),ey=c.p[1]+z*(c.f[1]+X*c.r[1]+L*c.u[1]);
    let a=(ex+ey*.59)*.079,b=(c.p[2]+z*(c.f[2]+X*c.r[2]+L*c.u[2]))*.16;
    fog+=min(1,(z-44)/40)*(.052+.225*noise(a*.82,b*1.47));
    mist=(noise(a,b)*12+noise(a*4,b*4)*9+noise(a*13,b*13)*7+noise(a*53,b*53)*4-16)*min(1,(z-44)*.08)
   }
   let grain=0;
   let ink=(dep[k-1]>D*1.032||dep[k-w]>D*1.032||dep[k+1]>D*1.032||dep[k+w]>D*1.032)?.72:1;
   let f=(1-fog)*ink;
   r=r*f+fog*(185+73*light)+grain+mist;g=g*f+fog*(168+83*light)+grain+mist;bl=bl*f+fog*(158+85*light)+grain+mist;
   const dx=(x+.5-w*.5)*2*c.t/w,dy=Y*2*c.t/w;
   const wx=c.p[0]+z*(c.f[0]+dx*c.r[0]+dy*c.u[0]),wy=c.p[1]+z*(c.f[1]+dx*c.r[1]+dy*c.u[1]),wz=c.p[2]+z*(c.f[2]+dx*c.r[2]+dy*c.u[2]);
   const shade=clamp((135-(r*.21+g*.72+bl*.07))*.01);
   const arch=clamp((4.5-abs(wx-10.6))*.32)*clamp((11-abs(wy-25))*.125)*clamp((wz+.32)*.23);
   r+=(4.6-r*.09)*shade-r*.21*arch;g+=(3.6-g*.04)*shade-g*.186*arch;bl+=(6.5+bl*.04)*shade-bl*.097*arch;
   if(wy>13){
    const n0=noise(.067*wx+.068*wy,.235*wz);
    const shaft=clamp((6.4-abs(wx-.69*wz+.14*(wy-50)+6*n0-4.35))*.181)*clamp((26-abs(wy-50))*.059)*clamp((20-abs(wz-6))*.077);
    const gap=clamp((16-abs(wx+2))/12)*clamp((wy-48)/32)*clamp((21-abs(wz+3))/14);
    const halo=clamp((1.47-abs(wx-.61*wz+.29*(wy-18)-10.78))*.925)*clamp((5-abs(wy-18.6))*.25)*clamp((7-abs(wz+.65))*.25);
    const amt=.36*shaft+.56*gap*n0+.22*halo;
    r+=(255-r)*amt;g+=(255-g)*amt*.915;bl+=(255-bl)*amt*.67
   }
   if((col>>>24)===8&&abs(wx-8)<1.6&&abs(wy-19.6)<1){
    let oc=0;
    for(let i=0;i<12;i+=2){
     let x=wx-feet57[i],y=wy-feet57[i+1],s=(x+.33*y)/.092,t=y/.132;
     oc+=.35*Math.exp(-s*s-t*t)+.11*Math.exp(-((x-.028)**2/.0256+y*y/.038));
    }
    oc=min(.56,oc);r*=1-oc;g*=1-oc;bl*=1-.87*oc
   }
   let mt=clamp((z-18)/46)*.16,ft=clamp((z-60)/75)*.24;
   r+=(189-r)*mt;g+=(194-g)*mt;bl+=(207-bl)*mt;
   r+=(245-r)*ft;g+=(234-g)*ft;bl+=(220-bl)*ft;
   let pz=e+o[0]*D;
   if(pz>0 && !liveOnly){
    let u=(a+m[0]*D)/pz+tw*.5,vv=(b+n[0]*D)/pz+th*.5;
    if(u>=0&&vv>=0&&u<tw&&vv<th){
     let l=(vv|0)*tw+(u|0),error=abs(Z[l]*pz*z-1),d=dist*D;
     let weight=clamp(1.06-d*.69)*max(clamp(1-d*24),clamp(1.4-error*32))*clamp(min(u,tw-u,vv,th-vv)/68);
     let t=T[l];r+=weight*((t&255)-r);g+=weight*(((t>>8)&255)-g);bl+=weight*(((t>>16)&255)-bl)
    }
   }
   output[j]=r;output[j+1]=g;output[j+2]=bl;output[j+3]=255
  }
 }
}
function cpu(canvas){
 let ctx=canvas.getContext('2d',{alpha:false}),cache;
 return {draw(mesh,c,ref,w,h){
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
  cache=raster(mesh,c,w,h,true);let frame=ctx.createImageData(w,h);paint(cache,c,ref,frame.data);ctx.putImageData(frame,0,0);
  ctx.fillStyle=sin(phase)>0?'#ffe8ac':'#261e35';ctx.globalAlpha=.047*abs(sin(phase));ctx.fillRect(0,0,w,h);ctx.globalAlpha=1;
  if(pollen){
   ctx.fillStyle='#ffe6a5cc';
   for(let i=0;i<3000;i+=3){
    let p=pollen.xyz,a=p[i]*2.25+p[i+1]*.9+phase*2,d=sub([p[i]+.68*sin(a),p[i+1]-.43*cos(a),p[i+2]-.52*cos(a)],c.p),z=dot(d,c.f);
    if(z<.45)continue;
    let k=w*.5/c.t/z,x=w*.5+k*dot(d,c.r),y=h*.5-k*dot(d,c.u);
    if(x<0||y<0||x>=w||y>=h||cache.dep[floor(y)*w+floor(x)]>1/z)continue;
    ctx.beginPath();ctx.arc(x,y,clamp(k*pollen.co[i]/7500,.42,3.5),0,Math.PI*2);ctx.fill()
   }
  }
 },depth(x,y){return cache?.dep[floor(y*cache.h)*cache.w+floor(x*cache.w)]}}
}

const feet57=[7.286, 19.214, 7.105, 19.269, 8.078, 19.493, 7.952, 19.333, 8.892, 19.982, 8.796, 19.797];
