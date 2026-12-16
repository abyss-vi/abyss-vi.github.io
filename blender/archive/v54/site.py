from pathlib import Path as P
root=P('w54/dist')
def edit(n,src,new):
 p=root/n;s=p.read_text();assert src in s,src;p.write_text(s.replace(src,new))
for f in ['viewer.js','index.html']:edit(f,'?v=53','?v=54')
edit('index.html','5.3','5.4')
edit('gpu.js',' float dep=dot(h,f);',''' // VI 5.4 | sunlight stays anchored to the ruins as the camera moves.
 float pigment=grain(p*vec3(.43,.38,.65))*.65+b*.35;
 float low=1.-smoothstep(.14,.53,dot(col,vec3(.2126,.7152,.0722)));
 col*=mix(vec3(1),vec3(.91,.96,1.04),low);
 col+=low*vec3(.018,.014,.026);
 col*=1.+.098*(smoothstep(.36,.65,pigment)-.5);
 float archShade=(1.-smoothstep(1.38,4.5,abs(p.x-10.6)))*(1.-smoothstep(3.,11.,abs(p.y-25.)))*smoothstep(-.32,4.,p.z);
 col*=mix(vec3(1),vec3(.79,.814,.903),archShade);
 float streak=p.x-.69*p.z+.14*(p.y-50.)+6.*(veil-.5)-1.35;
 float ray=(1.-smoothstep(.88,6.4,abs(streak)))*(1.-smoothstep(9.,26.,abs(p.y-50.)))*(1.-smoothstep(7.,20.,abs(p.z-6.)));
 float gap=(1.-smoothstep(4.,16.,abs(p.x+2.)))*smoothstep(48.,80.,p.y)*(1.-smoothstep(7.,21.,abs(p.z+3.)));
 float shaft=p.x-.61*p.z+.29*(p.y-18.)-10.78;
 float halo=(1.-smoothstep(.39,1.47,abs(shaft)))*(1.-smoothstep(1.,5.,abs(p.y-18.6)))*(1.-smoothstep(3.,7.,abs(p.z+.65)));
 col+=(1.-col)*vec3(1.,.915,.67)*(.36*ray*(.5+pigment)+.56*gap*veil+.22*halo);
 float dep=dot(h,f);''')
edit('gpu.js','1.-.19*e-.038*a','1.-.208*e-.041*a')
edit('engine.js','   let pz=e+o[0]*D;', '''   const dx=(x+.5-w*.5)*2*c.t/w,dy=Y*2*c.t/w;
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
   let pz=e+o[0]*D;''')
