'use strict';
const $=id=>document.getElementById(id),icons={
 movie:'<path d="M6 4l14 8-14 8Z" fill="currentColor"/>',
 pause:'<path d="M8 5v14M16 5v14" stroke-width="4"/>',
 prev:'<path d="M5 5v14M19 5 9 12l10 7Z" fill="currentColor"/>',
 next:'<path d="M19 5v14M5 5l10 7-10 7Z" fill="currentColor"/>',
 repeat:'<path d="M3 11V9q0-4 4-4h13m-3-3 3 3-3 3M21 13v2q0 4-4 4H4m3-3-3 3 3 3"/>',
 orbit:'<circle cx="12" cy="12" r="7.8"/><ellipse cx="12" cy="12" rx="11.2" ry="3.9" transform="rotate(-30 12 12)"/>',
 fly:'<path d="M4 3 22 11 14 14 11 22Z" transform="rotate(90 12 12)"/>',
 home:'<path d="m3 11 9-8 9 8M5 10v10h5v-6h4v6h5V10"/>',
 help:'<circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 5 2.2c-1.5 1-2 1.4-2 2.8M12 17h.01"/>',
 eye:'<path d="M2 12Q12-3 22 12 12 27 2 12Z"/><circle cx="12" cy="12" r="3"/>',
 full:'<path d="M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5"/>',
 normal:'<path d="M9 4v5H4m11-5v5h5m0 6h-5v5m-6 0v-5H4"/>',
 plus:'<path d="M5 12h14M12 5v14"/>', minus:'<path d="M5 12h14"/>', x:'<path d="m6 6 12 12M6 18 18 6"/>',
 grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
 mouse:'<rect x="5" y="2" width="14" height="20" rx="7"/><path d="M12 6v4"/>'
},icon=n=>'<svg viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" fill="none" aria-hidden="true">'+icons[n]+'</svg>';
document.querySelectorAll('[data-i]').forEach(el=>el.innerHTML=icon(el.dataset.i));
const presets=[[1,'画集全景',22],[295,'南壁环窗',15],[297,'东岸双拱',13],[290,'西岸铜轮',18],[292,'回望登岸路',15],[294,'黄金球舱',6],[61,'三人登岸',3.27],[70,'回望台地',34],[71,'崖下街区',21],[14,'西柱金环',10.7],[16,'倒悬之城',13.1],[66,'回声石庭',25],[68,'升降机背坡',21],[69,'天井仰望',53],[73,'吊城背梁',41],[72,'深井内侧',60],[67,'西岸群塔',38],[74,'西岸远望',29],[75,'南侧旧路',24],[45,'升降机',6.1],[39,'断崖下方',11],[64,'弓上云海',53],[62,'循光而行',2.48],[21,'回望西岸',10],[22,'石阶与苔坡',9],[3,'高空俯瞰',44],[26,'谷底仰望',30],[35,'越过断墙',36],[65,'穿过西弓',32],[296,'西岸轮庭',10],[291,'南拱悬廊',27],[293,'崩口边坡',22]];
let canvas=$('world'),views,lite,fine,draft,driver,hardware=false,active=1,stamp=0,current=null;
let state={p:[0,0,0],yaw:0,tilt:0,dist:22,t:.625},flying=false,busy=false,dirty=false,sleep=0,last=0;
let keys=new Set(),pointers=new Map(),joy=[0,0],rise=0,coarse=matchMedia('(pointer:coarse)').matches;
const forward=()=>[sin(state.yaw)*cos(state.tilt),cos(state.yaw)*cos(state.tilt),sin(state.tilt)];
function cam(){
 let asp=innerWidth/innerHeight, span=state.t*clamp(asp/1.5,.86,1.04);
 if(asp<1)span=state.t*(.53+.33*asp);
 if(railPath&&railIndex===2)span=state.t*max(.7,asp*9/16);
 let c=makeCam(state.p,forward(),span);c.clip=!liveOnly&&!flying&&[61,62].includes(active)?clamp((state.dist-1.2)*.43,.025,1.3):near;
 return c
}
async function loadMesh(name){
 let r=await fetch(name+'.bin?v=57');if(!r.ok)throw Error('模型读取失败');
 let pack=await r.arrayBuffer();
 if(new Uint8Array(pack)[0]===31)pack=await new Response(new Blob([pack]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 let mesh=sceneData(pack),off=0;
 try{
 let a=new Uint8Array(await (await fetch(name+'.wind.bin?v=57')).arrayBuffer());
 for(let g of mesh)if(g.id===33||g.id===107){if(a.length>=off+g.num)g.wind=a.subarray(off,off+g.num);off+=g.num}
 }catch{}
 return mesh
}
async function viewTexture(i){
 let img=new Image();img.src='art/'+i+'.jpg?v=57';await img.decode();
 let [,p,f,t,u]=views[i];return reference(lite,makeCam(p,f,t,u),img)
}
let lastRef;
async function jump(i){leaveRail();
 if(!lite||!views)return;
 let j=++stamp;
 let ref=current?.id===i?current:lastRef?.id===i?lastRef:null;
 if(!ref){
  $('wait').hidden=false;
  try{ref=await viewTexture(i)}catch(e){if(j===stamp)failure(e);return}
  if(j!==stamp)return;
  ref.id=i
 }
 if(current!==ref)lastRef=current;
 active=i;current=ref;liveOnly=false;
 try{history.replaceState(null,'',location.pathname+location.search+(i===1?'':'#view='+i))}catch{}
 const [,p,f,t]=views[i];
 state={p:[...p],yaw:atan2(f[0],f[1]),tilt:asin(clamp(f[2],-1,1)),dist:presets.find(x=>x[0]===i)[2],t};
 document.querySelectorAll('.thumb').forEach(b=>b.setAttribute('aria-current',+b.dataset.cam===i));
 $('wait').hidden=true;$('backdrop').style.opacity=0;stop();schedule(false)
}
function mode(v){leaveRail();
 flying=v;document.body.classList.toggle('flying',v);$('fly').setAttribute('aria-pressed',v);$('orbit').setAttribute('aria-pressed',!v);
 let h=coarse?(v?['拖动转头','摇杆移动']:['拖动旋转','双指缩放','双击聚焦']):(v?['拖动转头','WASD 移动','Q / E 升降','Shift 加速']:['左键旋转','右键平移','滚轮缩放','双击聚焦']);
 $('hint').innerHTML='<i>'+icon(v?'fly':'mouse')+'</i>'+h.join('<em></em>')
}
function controls(){
 for(let [i,title] of presets){
  let b=document.createElement('button');b.className='thumb';b.dataset.cam=i;b.innerHTML='<img alt="" src="art/t'+i+'.jpg?v=57"><span>'+title+'</span>';
  b.onclick=()=>{$('album').close();jump(i)};
  if($('spots').childElementCount<7)$('spots').appendChild(b);
  let copy=b.cloneNode(true);copy.onclick=b.onclick;$('all').appendChild(copy)
 }
 let more=document.createElement('button');more.id='more';more.innerHTML='<i>'+icon('grid')+'</i>全部';more.onclick=()=>$('album').showModal();$('spots').appendChild(more);
 $('guide').onclick=()=>$('help').showModal();
 document.querySelectorAll('dialog.sheet').forEach(d=>{d.querySelector('.close').onclick=()=>d.close();d.onclick=e=>{if(e.target===d&&!(e.clientX>=d.offsetLeft&&e.clientX<=d.offsetLeft+d.offsetWidth&&e.clientY>=d.offsetTop&&e.clientY<=d.offsetTop+d.offsetHeight))d.close()}});
 $('speed').oninput=()=>$('rate').value=$('speed').value+' m/s';
 $('full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{document.body.classList.add('hide')}};
 document.onfullscreenchange=()=>{$('full').innerHTML='<i>'+icon(document.fullscreenElement?'normal':'full')+'</i>';schedule(false)};
 $('home').onclick=()=>{mode(false);jump(1)};$('clean').onclick=$('restore').onclick=()=>document.body.classList.toggle('hide');
 $('fly').onclick=()=>mode(true);$('orbit').onclick=()=>mode(false);mode(false);
 $('plus').onclick=()=>zoom(-.22);$('minus').onclick=()=>zoom(.22)
}
function refresh(activeInput){
 if(!current)return;
 let w=innerWidth,h=innerHeight,scale=min(devicePixelRatio||1,sqrt((hardware?(railPath&&railPlaying?1280000:activeInput?1460000:3300000):(activeInput?181000:1740000))/(w*h)));
 driver.draw(hardware&&fine&&!activeInput?fine:(!hardware&&activeInput&&draft?draft:lite),cam(),current,max(1,Math.round(w*scale)),max(1,Math.round(h*scale)))
}
function schedule(interacting=true){
 dirty=interacting;clearTimeout(sleep);
 if(interacting)sleep=setTimeout(()=>schedule(false),175);
 if(!busy){busy=true;requestAnimationFrame(tick)}
}
function tick(t){
 busy=false;let dt=clamp((t-last)/1000,.001,.12);last=t;
 let k=a=>+keys.has(a),dx=k('KeyD')-k('KeyA')+joy[0],dy=k('KeyW')-k('KeyS')-joy[1],dz=k('KeyE')-k('KeyQ')+rise;
 if(dx||dy||dz){
  let speed=+$('speed').value*(k('ShiftLeft')||k('ShiftRight')?3.8:1)*dt,c=cam();
  state.p=add(add(add(state.p,c.r,speed*dx),c.f,speed*dy),[0,0,1],speed*dz);schedule()
 }
 refresh(dirty)
}
function stop(){keys.clear();joy=[0,0];rise=0;pointers.clear();$('joystick').firstChild.style.transform='none'}
function zoom(d){leaveRail();
 if(flying)state.p=add(state.p,forward(),-d*+$('speed').value*.85);
 else{let prev=state.dist;state.dist=clamp(prev*Math.exp(d),.12,170);state.p=add(state.p,forward(),prev-state.dist)}
 schedule()
}
function turn(dx,dy){
 let pivot=add(state.p,forward(),state.dist);
 let k=cam().t*2.5/innerWidth;
 state.yaw-=dx*k;state.tilt=clamp(state.tilt+dy*k,-1.526,1.526);
 if(!flying)state.p=add(pivot,forward(),-state.dist);
 schedule()
}
function pan(dx,dy){
 let c=cam(),a=state.dist*2*c.t/innerWidth;
 state.p=add(add(state.p,c.r,-dx*a),c.u,dy*a);schedule()
}
function focusAt(x,y){
 if(!current)return;
 let c=cam(),u=x/innerWidth,v=y/innerHeight;
 let D=driver.depth?.(u,v);
 if(!D){let q=raster(lite,c,420,Math.round(420*innerHeight/innerWidth),false);D=q.dep[floor(q.h*v)*420+floor(420*u)]}
 if(!D)return;
 let pos=add(add(c.f,c.r,(2*u-1)*c.t),c.u,(1-2*v)*c.t*innerHeight/innerWidth);
 let vdir=unit(pos);state.yaw=atan2(vdir[0],vdir[1]);state.tilt=asin(vdir[2]);state.dist=clamp(hypot(...pos)/D,.12,170);
 let el=$('focus');el.style.left=x+'px';el.style.top=y+'px';el.animate([{opacity:1,width:'40px',height:'40px'},{opacity:0,width:'12px',height:'12px'}],{duration:480});mode(false);schedule()
}
function input(){
 canvas.oncontextmenu=e=>e.preventDefault();canvas.onwheel=e=>{e.preventDefault();zoom(clamp(e.deltaY*(e.deltaMode?.045:.0013),-.45,.45))};
 let tap=null;
 canvas.onpointerdown=e=>{
  canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY,e.button||e.shiftKey,performance.now(),0]);
  if(pointers.size>1){tap=null;for(let p of pointers.values())p[4]=50}
 };
 canvas.onpointermove=e=>{
  let a=pointers.get(e.pointerId);if(!a)return;
  let dx=e.clientX-a[0],dy=e.clientY-a[1];a[4]+=abs(dx)+abs(dy);
  if(pointers.size===2){
   let p=[...pointers.values()].find(q=>q!==a),b=hypot(a[0]-p[0],a[1]-p[1]),d=hypot(e.clientX-p[0],e.clientY-p[1]);
   if(b>1&&d>1)zoom(Math.log(b/d));pan(dx*.5,dy*.5)
  }else if(a[2])pan(dx,dy);else turn(dx,dy);
  a[0]=e.clientX;a[1]=e.clientY
 };
 canvas.onpointerup=e=>{
  let a=pointers.get(e.pointerId);pointers.delete(e.pointerId);let t=performance.now();
  if(a&&a[4]<7&&t-a[3]<400&&!a[2]){
   if(tap&&t-tap[2]<360&&hypot(a[0]-tap[0],a[1]-tap[1])<30){focusAt(a[0],a[1]);tap=null}else tap=[a[0],a[1],t]
  }
 };
 canvas.onpointercancel=canvas.onlostpointercapture=e=>pointers.delete(e.pointerId);
 window.onblur=stop;window.onresize=()=>schedule(false);
 window.onkeydown=e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||document.querySelector('dialog[open]'))return;
  let k=e.code;
  if(['KeyW','KeyS','KeyA','KeyD','KeyQ','KeyE','ShiftLeft','ShiftRight'].includes(k)){
   if(!flying&&!k.startsWith('Shift'))mode(true);
   if(!keys.has(k)){keys.add(k);schedule()}return
  }
  if(e.repeat)return;
  let fn={Digit1:()=>mode(false),Digit2:()=>mode(true),KeyR:$('home').onclick,KeyH:$('clean').onclick,KeyF:$('full').onclick,Equal:$('plus').onclick,Minus:$('minus').onclick,Escape:()=>document.body.classList.remove('hide')}[k];if(fn)fn()
 };
 window.onkeyup=e=>keys.delete(e.code);
 let stick=$('joystick');
 stick.onpointerdown=e=>{stick.setPointerCapture(e.pointerId);stick.onpointermove(e)};
 stick.onpointermove=e=>{if(!stick.hasPointerCapture(e.pointerId))return;let b=stick.getBoundingClientRect(),x=e.clientX-b.left-47,y=e.clientY-b.top-47,a=max(32,hypot(x,y));joy=[x/a,y/a];stick.firstChild.style.transform='translate('+joy[0]*29+'px,'+joy[1]*29+'px)';schedule()};
 stick.onlostpointercapture=()=>{joy=[0,0];stick.firstChild.style.transform='none'};
 for(let name of ['rise','sink']){let el=$(name);el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);rise=name==='rise'?1:-1;schedule()};el.onlostpointercapture=()=>rise=0}
}
function fallback(){
 let next=canvas.cloneNode(false);canvas.replaceWith(next);canvas=next;hardware=false;driver=cpu(canvas);$('renderer').textContent='兼容模式 · 轻量网格';input();schedule(false)
}
function failure(err){console.error(err);$('wait').hidden=false;$('wait').innerHTML='加载未完成　<button onclick="location.reload()">重新加载</button>'}
async function start(){
 controls();
 try{
  let gl=canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:true});
  if(!gl)throw Error('WebGL 2');
  driver=gpu(canvas,gl);hardware=true;input();$('renderer').textContent='WebGL 2 · 轻量网格';
  canvas.addEventListener('webglcontextlost',fallback,{once:true})
 }catch(e){fallback()}
 [lite,views]=await Promise.all([loadMesh('lite'),fetch('views.json?v=57').then(r=>r.json())]);
 const target=()=>{const i=Number(new URLSearchParams(location.hash.slice(1)).get('view'));return presets.some(item=>item[0]===i)?i:1};
 window.addEventListener('hashchange',()=>{mode(false);jump(target())});
 await jump(target());
 if(hardware)loadMesh('fine').then(m=>{if(!hardware)return;fine=m;$('renderer').textContent='WebGL 2 · 精细网格';schedule(false)}).catch(()=>{})
 else loadMesh("draft").then(m=>draft=m).catch(()=>{})
}


let running=!matchMedia('(prefers-reduced-motion: reduce)').matches;
let clock=performance.now(),prevDraw=0;
function windLabel(){
 $('wind').setAttribute('aria-pressed',running);
 $('wind').title=running?'暂停环境动态':'继续环境动态'
}
windLabel();
$('wind').onclick=()=>{running=!running;windLabel();clock=performance.now();schedule(false)};
fetch('dust.bin?v=57').then(r=>r.arrayBuffer()).then(a=>{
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
 if(!railPath&&!busy&&!dirty&&t-prevDraw>(hardware?40:230)){prevDraw=t;refresh(false)}
}
requestAnimationFrame(breeze);

let railPath=null,railPlaying=false,railIndex=0,railTime=0,railLast=0,railDraw=0,railRequest=0;
function leaveRail(){
 ++railRequest;
 if(!railPath)return;
 railPath=null;railPlaying=false;document.body.classList.remove('riding');
 $('rail56').hidden=true;$('watch').setAttribute('aria-pressed','false');schedule(false)
}
function railSample(){
 const seq=railPath[railIndex],at=railTime*24,i=min(575,floor(at)),frac=at-i;
 const interp=k=>add(seq[i][k],sub(seq[i+1][k],seq[i][k]),frac);
 const f=unit(interp(1));
 state={p:interp(0),yaw:atan2(f[0],f[1]),tilt:asin(clamp(f[2],-1,1)),t:seq[i][2],dist:[6,6,3.3][railIndex]};
 $('position56').value=railTime;
 $('degree56').textContent=railIndex===0?Math.round(railTime*15)+'°':railTime.toFixed(1)+' s';
 $('hold56').textContent=railPlaying?'暂停':'播放'
}
function railTick(t){
 if(!railPath)return;
 requestAnimationFrame(railTick);
 let dt=clamp(t-railLast,0,500);railLast=t;
 if(!railPlaying||document.hidden||document.querySelector('dialog[open]'))return;
 railTime+=dt*.001;
 if(railTime>=24){
  if(!railIndex)railTime%=24;
  else {railTime=24;railPlaying=false}
 }
 railSample();
 if(!railPlaying||t-railDraw>(hardware?32:115)){railDraw=t;refresh(!railPlaying?false:!hardware)}
}
function railSelect(i){
 railIndex=i;railTime=0;railPlaying=true;railLast=performance.now();$('choice56').value=i;railSample();schedule(false)
}
async function beginRail(i=0){
 if(railPath){leaveRail();return}
 if(!current||document.querySelector('dialog[open]'))return;
 const id=++railRequest;
 try{
  const path=await fetch('routes.json?v=57').then(r=>r.json());
  if(id!==railRequest)return;
  stop();mode(false);stamp++;$('wait').hidden=true;
  liveOnly=true;railPath=path;document.body.classList.add('riding');$('rail56').hidden=false;$('watch').setAttribute('aria-pressed','true');
  railSelect(i);requestAnimationFrame(railTick)
 }catch(e){$('watch').textContent='重试'}
}
$('watch').onclick=()=>beginRail();
$('choice56').onchange=e=>railSelect(+e.target.value);
$('position56').oninput=e=>{railPlaying=false;railTime=+e.target.value;railSample();schedule(false)};
$('hold56').onclick=()=>{if(railTime>=24)railTime=0;railPlaying=!railPlaying;railSample();schedule(false)};
$('take56').onclick=()=>{leaveRail();mode(true)};
$('archive56').onclick=()=>{leaveRail();$('cinema').dispatchEvent(new Event('archive'))};
window.addEventListener('pointerdown',e=>{if(railPath&&e.target===canvas)leaveRail()},true);
window.addEventListener('keydown',e=>{
 if(document.querySelector('dialog[open]')||e.ctrlKey||e.metaKey||e.altKey)return;
 if(e.code==='KeyT'){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)beginRail();return}
 if(!railPath)return;
 if(e.code==='Space'&&!e.target.closest('button,select,input')){e.preventDefault();$('hold56').click()}
 if(['Escape','KeyW','KeyS','KeyA','KeyD','KeyQ','KeyE'].includes(e.code))leaveRail()
},true);

const autoTour=location.hash==='#tour'||location.search.includes('tour=360');start().then(()=>{if(autoTour)beginRail()}).catch(failure);
