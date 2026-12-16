from pathlib import Path
d=Path('w55/dist')
def read(k):return (Path('w54/dist')/k).read_text()
h=read('index.html').replace('v=54','v=55').replace('5.4','5.5').replace('href="history.html"','href="history.html?v=55"').replace('<a class="journal"', '''<button id="wind" aria-label="环境动态" aria-pressed="true" title="暂停环境动态"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M3 8h10a3 3 0 1 0-3-3M2 12h17a2 2 0 1 0-2-2M5 16h9a3 3 0 1 1-3 3"/></svg></button><a class="journal"''').replace('探索指南</h2>','探索指南</h2><p>右侧风纹按钮可暂停或继续云流、孢子、叶片与光照。环境每 24 秒循环一次。</p>')
(d/'index.html').write_text(h)
(d/'style.css').write_text(read('style.css')+'\n#wind[aria-pressed=true]{color:#ffdf98;background:#efd29522}#wind[aria-pressed=false]{opacity:.58}#wind svg{pointer-events:none}\n')
j=read('viewer.js').replace('v=54','v=55').replace(' return sceneData(pack)', ''' let mesh=sceneData(pack),off=0;
 try{
 let a=new Uint8Array(await (await fetch(name+'.wind.bin?v=55')).arrayBuffer());
 for(let g of mesh)if(g.id===33||g.id===107){if(a.length>=off+g.num)g.wind=a.subarray(off,off+g.num);off+=g.num}
 }catch{}
 return mesh''')
j+="""
let running=!matchMedia('(prefers-reduced-motion: reduce)').matches;
let clock=performance.now(),prevDraw=0;
function windLabel(){
 $('wind').setAttribute('aria-pressed',running);
 $('wind').title=running?'暂停环境动态':'继续环境动态'
}
windLabel();
$('wind').onclick=()=>{running=!running;windLabel();clock=performance.now();schedule(false)};
fetch('dust.bin?v=55').then(r=>r.arrayBuffer()).then(a=>{
 if(a.byteLength!==16000)return;
 const p=new Float32Array(a),xyz=new Float32Array(3000),co=new Uint8Array(3000);
 for(let i=0;i<1000;i++){xyz.set(p.subarray(4*i,4*i+3),3*i);co[3*i]=Math.round(7500*p[4*i+3])}
 pollen={xyz,co,tri:new Uint32Array(0),num:1000};schedule(false)
}).catch(()=>{});
function breeze(t){
 requestAnimationFrame(breeze);
 let dt=t-clock;clock=t;
 if(!running||!current||document.hidden||document.querySelector('dialog[open]'))return;
 phase=(phase+clamp(dt,0,350)*Math.PI/12000)%(2*Math.PI);
 if(!busy&&!dirty&&t-prevDraw>(hardware?40:230)){prevDraw=t;refresh(false)}
}
requestAnimationFrame(breeze);
"""
(d/'viewer.js').write_text(j)
e=read('engine.js').replace("'use strict';","'use strict';\nlet phase=0,pollen=null;").replace('let x=P[k]-px,y=P[k+1]-py,z=P[k+2]-pz,t=', '''let x=P[k]-px,y=P[k+1]-py,z=P[k+2]-pz;
   if(shade&&g.cloud){
    let a=.098*P[k]+.06*P[k+2]+g.id*2-phase,A=g.id===50?1.35:g.id===108?2.4:1.7;
    x+=A*(.85*sin(a+2*phase)+.32*sin(phase));y-=A*.15*cos(a+2*phase);z-=A*.22*cos(a+2*phase)
   }else if(shade&&g.wind&&g.wind[k/3]){
    let a=P[k]*1.43+P[k+1]*.87+4*phase,B=g.wind[k/3]*.055/255;
    x+=B*sin(a);y+=B*.42*sin(a+.6);z-=B*.16*cos(a)
   }
   let t=''').replace('ctx.putImageData(frame,0,0);','''ctx.putImageData(frame,0,0);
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
  }''')
(d/'engine.js').write_text(e)
g=read('gpu.js').replace('uniform float clipN;', '''uniform float clipN;
layout(location=2) in float bend;
uniform float time55,group55,scale55;''').replace(' float z=dot(p,fw);',''' if(group55>0.){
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
 gl_PointSize=clamp(scale55*lens.x*color.r*.034/max(.45,z),1.,7.);''').replace('uniform float effect;', 'uniform float effect,time55,group55;').replace(' vec3 p=vPos,',''' if(group55<0.){
   float r=length(gl_PointCoord-.5);
   frag=vec4(1.,.91,.63,(1.-smoothstep(.15,.52,r))*.88*smoothstep(.3,1.2,length(vPos-eye)));return;
 }
 vec3 p=vPos,''').replace(' frag=vec4(col,1.);',''' col*=1.+vec3(.055,.046,.032)*sin(time55);
 frag=vec4(col,1.);''').replace('  G.bindBuffer(G.ELEMENT_ARRAY_BUFFER', '''  if(g.wind){
   G.bindBuffer(G.ARRAY_BUFFER,G.createBuffer());G.bufferData(G.ARRAY_BUFFER,g.wind,G.STATIC_DRAW);
   G.enableVertexAttribArray(2);G.vertexAttribPointer(2,1,G.UNSIGNED_BYTE,true,0,0)
  }
  G.bindBuffer(G.ELEMENT_ARRAY_BUFFER''').replace('  for(let g of mesh)if(visible(g,c,h/w)){','''  G.uniform1f(loc('time55'),phase);G.uniform1f(loc('scale55'),w);
  const group=loc('group55');
  for(let g of mesh)if(visible(g,c,h/w)){G.uniform1f(group,g.cloud?g.id:0);''').replace('  G.bindVertexArray(null);G.bindFramebuffer','''  if(pollen){
   G.uniform1f(group,-1);G.bindVertexArray(vao(pollen));G.enable(G.BLEND);G.blendFunc(G.SRC_ALPHA,G.ONE_MINUS_SRC_ALPHA);G.depthMask(false);
   G.drawArrays(G.POINTS,0,pollen.num);G.depthMask(true);G.disable(G.BLEND)
  }
  G.bindVertexArray(null);G.bindFramebuffer''')
(d/'gpu.js').write_text(g)
h=read('history.html').replace('"v54/out0.png", 2524, 3911039]]','"v54/out0.png", 2524, 3911039], ["V5.5", "云流、光照与孢子 · 循环第 6 秒", "log/wind.jpg", "v55/check145.png", 2525, 3919039]]')
(d/'history.html').write_text(h)
