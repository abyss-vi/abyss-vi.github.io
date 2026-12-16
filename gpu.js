'use strict';
const surfaceVS=`#version 300 es
layout(location=0) in vec3 pos;
layout(location=1) in vec3 color;
uniform vec3 eye, fw, rt, up;
uniform vec2 lens;
uniform float clipN;
layout(location=2) in float bend;
uniform float time55,group55,scale55;
out vec3 vColor;
out vec3 vPos;
void main(){
 vec3 p=pos-eye;
 if(group55>10.){
  float a=.098*pos.x+.06*pos.z+group55*2.+time55;
  float A=group55==50.?1.35:group55==108.?2.4:1.7;
  p+=A*vec3(.85*sin(a)+.32*sin(time55),-.15*cos(a),-.22*cos(a));
 }else if(group55<0.){
  float a=pos.x*2.25+pos.y*.9+2.*time55;
  p+=vec3(.68*sin(a),-.43*cos(a),-.52*cos(a));
 }else if(bend>0.){
  float a=pos.x*1.43+pos.y*.87+4.*time55;
  p+=bend*.055*vec3(sin(a),.42*sin(a+.6),-.16*cos(a));
 }
 float z=dot(p,fw);
 gl_PointSize=clamp(scale55*lens.x*color.r*.034/max(.45,z),1.,7.);
 gl_Position=vec4(vec2(dot(p,rt),dot(p,up))*lens,(560.+clipN)/(560.-clipN)*z-1120.*clipN/(560.-clipN),z);
 vColor=color;vPos=pos;
}`;
const surfaceFS=`#version 300 es
precision highp float;
in vec3 vColor;
in vec3 vPos;
uniform vec3 eye, src, u, v, f;
uniform vec2 lens2;
uniform sampler2D art;
uniform highp sampler2D shadow;
uniform float effect,time55,group55;
out vec4 frag;
float sole(vec2 xy,vec2 center){
 vec2 d=xy-center;
 vec2 s=vec2((d.x+.33*d.y)/.092,d.y/.132);
 vec2 f=(d-vec2(.028,0.))/vec2(.16,.195);
 return .35*exp(-dot(s,s))+.11*exp(-dot(f,f));
}
float hash(vec3 p){
 p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);
}
float grain(vec3 p){
 vec3 i=floor(p),a=fract(p);a=a*a*(3.-2.*a);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),a.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),a.x),a.y),
 mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),a.x),mix(hash(i+vec3(0,1,1)),hash(i+1.),a.x),a.y),a.z);
}
void main(){
 if(group55<0.){
   float r=length(gl_PointCoord-.5);
   frag=vec4(1.,.91,.63,(1.-smoothstep(.15,.52,r))*.88*smoothstep(.3,1.2,length(vPos-eye)));return;
 }
 vec3 p=vPos, d=p-eye;float z=length(d);
 vec3 n=normalize(cross(dFdx(p),dFdy(p)));
 vec3 h=p-src;
 vec3 q=p*vec3(1.7,2.,2.5);
 float footprint=max(length(dFdx(q)),length(dFdy(q)));
 float a=grain(q),b=mix(grain(q*5.),.5,smoothstep(.06,.25,footprint)),g=mix(grain(q*24.),.5,smoothstep(.013,.059,footprint));
 float soft=mix(.78,1.,smoothstep(0.,.32,abs(dot(n,normalize(d)))));
 vec3 col=vColor*(1.+.105*(a+b-1.)+.09*(g-.5))*soft;
 float fog=clamp((z-25.)*.0058,0.,.72);
 float light=smoothstep(-10.,28.,p.z);
 vec3 haze=mix(vec3(.72,.65,.66),vec3(1.,.972,.915),light);
 float mist=grain(p*.19);
 float valley=(1.-smoothstep(8.,28.,abs(p.x)))*(1.-smoothstep(1.,15.,p.z))*smoothstep(34.,70.,p.y);
 float veil=grain(p*vec3(.067,.067,.235));
 fog+=smoothstep(22.,84.,z)*(.044+.25*smoothstep(.39,.72,veil));
 fog+=valley*.36*mist;
 col=mix(col,haze+(.17*mist+.072*a+.044*b-.135),min(.94,fog));
 col+=vec3(.20,.17,.10)*smoothstep(20.,58.,z)*(1.-smoothstep(0.,9.,abs(p.z-.74*p.x+.115*p.y-8.)))*a;
 col=mix(col,vec3(1.,.961,.919),valley*mist*.59);
 // VI 5.4 | sunlight stays anchored to the ruins as the camera moves.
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
 if(group55==8. && abs(p.x-8.)<1.6 && abs(p.y-19.6)<1.){
  float shade=sole(p.xy,vec2(7.286,19.214))+sole(p.xy,vec2(7.105,19.269))+sole(p.xy,vec2(8.078,19.493))+sole(p.xy,vec2(7.952,19.333))+sole(p.xy,vec2(8.892,19.982))+sole(p.xy,vec2(8.796,19.797));
  col*=1.-vec3(1.,1.,.87)*min(shade,.56);
 }
 col=mix(col,vec3(.74,.76,.81),.16*smoothstep(18.,64.,z));
 col=mix(col,vec3(.96,.915,.86),.24*smoothstep(60.,135.,z));
 float dep=dot(h,f);vec2 uv=.5+vec2(dot(h,u),-dot(h,v))*lens2/max(dep,.00001);
 vec2 edge=min(uv,1.-uv);
 float dist=length(eye-src)/max(z,.1);
 vec3 paint=texture(art,uv).rgb;
 float err=abs(texture(shadow,uv).r*dep-1.);
 float wt=smoothstep(.0,.057,min(edge.x,edge.y))*clamp(1.06-dist*.7,0.,1.)*max(clamp(1.-dist*24.,0.,1.),clamp(1.4-err*33.,0.,1.));
 if(dep>.0) col=mix(col,paint,wt*effect);
 col*=1.+vec3(.055,.046,.032)*sin(time55);
 frag=vec4(col,1.);
}`;
const inkVS=`#version 300 es
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}`;
const inkFS=`#version 300 es
precision highp float;
in vec2 uv;
uniform vec2 stepUV;
uniform sampler2D frame;
uniform highp sampler2D depths;
out vec4 frag;
void main(){
 vec3 c=texture(frame,uv).rgb;
 float d=1.-texture(depths,uv).r;
 float e=0.,a=0.;
 for(int i=0;i<4;i++){
  vec2 v=i==0?vec2(1.,0.):i==1?vec2(-1.,0.):i==2?vec2(0.,1.):vec2(0.,-1.);
  float diff=(1.-texture(depths,uv+v*stepUV).r-d)/max(d,.00004);
  e=max(e,smoothstep(.008,.08,diff));a+=smoothstep(.014,.19,(1.-texture(depths,uv+v*stepUV*4.).r-d)/max(d,.00004));
 }
 float paper=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711,.005837))));
 c*=1.-(.19*e+.037*a)*mix(.45,1.,smoothstep(.00032,.0012,d));
 frag=vec4(c+.011*(paper-.5),1.);
}`;
function gpu(canvas,gl){
 const G=gl,tex=(unit,filt=G.NEAREST)=>{
  const t=G.createTexture();G.activeTexture(G.TEXTURE0+unit);G.bindTexture(G.TEXTURE_2D,t);
  for(let p of [G.TEXTURE_MIN_FILTER,G.TEXTURE_MAG_FILTER])G.texParameteri(G.TEXTURE_2D,p,filt);
  for(let p of [G.TEXTURE_WRAP_S,G.TEXTURE_WRAP_T])G.texParameteri(G.TEXTURE_2D,p,G.CLAMP_TO_EDGE);
  return t
 };
 function program(v,f){
  const p=G.createProgram();
  for(let [type,src] of [[G.VERTEX_SHADER,v],[G.FRAGMENT_SHADER,f]]){
   let shader=G.createShader(type);G.shaderSource(shader,src);G.compileShader(shader);
   if(!G.getShaderParameter(shader,G.COMPILE_STATUS))throw new Error(G.getShaderInfoLog(shader));G.attachShader(p,shader)
  }
  G.linkProgram(p);if(!G.getProgramParameter(p,G.LINK_STATUS))throw new Error(G.getProgramInfoLog(p));return p
 }
 let pass=program(surfaceVS,surfaceFS),ink=program(inkVS,inkFS),cache=new WeakMap(),last=null;
 const loc=k=>G.getUniformLocation(pass,k),surface=tex(2,G.LINEAR),depth=tex(3),img=tex(0,G.LINEAR),map=tex(1);
 const fb=G.createFramebuffer();
 G.useProgram(pass);G.uniform1i(loc('art'),0);G.uniform1i(loc('shadow'),1);
 G.useProgram(ink);G.uniform1i(G.getUniformLocation(ink,'frame'),2);G.uniform1i(G.getUniformLocation(ink,'depths'),3);
 let width=0,height=0;
 function resize(w,h){
  width=canvas.width=w;height=canvas.height=h;
  G.activeTexture(G.TEXTURE2);G.texImage2D(G.TEXTURE_2D,0,G.RGBA8,w,h,0,G.RGBA,G.UNSIGNED_BYTE,null);
  G.activeTexture(G.TEXTURE3);G.texImage2D(G.TEXTURE_2D,0,G.DEPTH_COMPONENT24,w,h,0,G.DEPTH_COMPONENT,G.UNSIGNED_INT,null);
  G.bindFramebuffer(G.FRAMEBUFFER,fb);
  G.framebufferTexture2D(G.FRAMEBUFFER,G.COLOR_ATTACHMENT0,G.TEXTURE_2D,surface,0);
  G.framebufferTexture2D(G.FRAMEBUFFER,G.DEPTH_ATTACHMENT,G.TEXTURE_2D,depth,0);
  if(G.checkFramebufferStatus(G.FRAMEBUFFER)!==G.FRAMEBUFFER_COMPLETE)throw Error('framebuffer');
 }
 function vao(g){
  let e=cache.get(g);if(e)return e;e=G.createVertexArray();G.bindVertexArray(e);
  for(let [i,v] of [g.xyz,g.co].entries()){
   G.bindBuffer(G.ARRAY_BUFFER,G.createBuffer());G.bufferData(G.ARRAY_BUFFER,v,G.STATIC_DRAW);
   G.enableVertexAttribArray(i);G.vertexAttribPointer(i,3,i?G.UNSIGNED_BYTE:G.FLOAT,!!i,0,0)
  }
  if(g.wind){
   G.bindBuffer(G.ARRAY_BUFFER,G.createBuffer());G.bufferData(G.ARRAY_BUFFER,g.wind,G.STATIC_DRAW);
   G.enableVertexAttribArray(2);G.vertexAttribPointer(2,1,G.UNSIGNED_BYTE,true,0,0)
  }
  G.bindBuffer(G.ELEMENT_ARRAY_BUFFER,G.createBuffer());G.bufferData(G.ELEMENT_ARRAY_BUFFER,g.tri,G.STATIC_DRAW);cache.set(g,e);return e
 }
 return {draw(mesh,c,ref,w,h){
  if(width!==w||height!==h)resize(w,h);
  if(last!==ref){
   G.activeTexture(G.TEXTURE0);G.texImage2D(G.TEXTURE_2D,0,G.RGBA,G.RGBA,G.UNSIGNED_BYTE,ref.img);
   G.activeTexture(G.TEXTURE1);G.texImage2D(G.TEXTURE_2D,0,G.R32F,ref.w,ref.h,0,G.RED,G.FLOAT,ref.dep);last=ref;
  }
  G.useProgram(pass);G.bindFramebuffer(G.FRAMEBUFFER,fb);
  G.viewport(0,0,w,h);G.enable(G.DEPTH_TEST);G.clearColor(.90,.862,.81,1);G.clear(G.COLOR_BUFFER_BIT|G.DEPTH_BUFFER_BIT);
  for(let [name,vec] of Object.entries({eye:c.p,fw:c.f,rt:c.r,up:c.u,src:ref.c.p,u:ref.c.r,v:ref.c.u,f:ref.c.f}))G.uniform3fv(loc(name),vec);
  G.uniform2f(loc('lens'),1/c.t,w/h/c.t);G.uniform2f(loc('lens2'),.5/ref.c.t,.5/ref.c.t*ref.w/ref.h);
  G.uniform1f(loc('clipN'),c.clip||near);G.uniform1f(loc('effect'),liveOnly?0:1);
  G.uniform1f(loc('time55'),phase);G.uniform1f(loc('scale55'),w);
  const group=loc('group55');
  for(let g of mesh)if(visible(g,c,h/w)){G.uniform1f(group,g.cloud||g.id===8?g.id:0);G.bindVertexArray(vao(g));G.drawElements(G.TRIANGLES,g.tri.length,G.UNSIGNED_INT,0)}
  if(pollen){
   G.uniform1f(group,-1);G.bindVertexArray(vao(pollen));G.enable(G.BLEND);G.blendFunc(G.SRC_ALPHA,G.ONE_MINUS_SRC_ALPHA);G.depthMask(false);
   G.drawArrays(G.POINTS,0,pollen.num);G.depthMask(true);G.disable(G.BLEND)
  }
  G.bindVertexArray(null);G.bindFramebuffer(G.FRAMEBUFFER,null);G.disable(G.DEPTH_TEST);G.useProgram(ink);G.uniform2f(G.getUniformLocation(ink,'stepUV'),1/w,1/h);G.drawArrays(G.TRIANGLES,0,3);
 }}
}
