(()=>{
const panel=$('cinema'),movie=$('movie'),seek=$('seek'),shots=[[1,'初见深渊'],[22,'石阶与苔坡'],[45,'黄金升降机'],[61,'三人登岸'],[62,'循光而行'],[14,'西柱金环'],[16,'倒悬之城'],[35,'云海之上'],[1,'回望还来之都']];
let idle,wasFull=false;
const index=()=>Math.min(shots.length-1,Math.floor(movie.currentTime/4.5));
function reveal(){
 panel.classList.remove('quiet');clearTimeout(idle);
 if(!movie.paused)idle=setTimeout(()=>panel.classList.add('quiet'),2100)
}
function update(){
 let i=index(),time=Math.floor(movie.currentTime);
 $('shot').textContent=shots[i][1];$('clock').textContent='0:'+String(time).padStart(2,'0')+' / 0:40';
 seek.value=movie.currentTime;
}
function status(){
 $('play').innerHTML=icon(movie.paused?'movie':'pause');
 $('play').setAttribute('aria-label',movie.paused?'播放':'暂停');
 reveal()
}
function play(){movie.play().catch(()=>{if(panel.open)status()})}
function toggle(){if(movie.paused)play();else movie.pause()}
function go(i){movie.currentTime=((i+9)%9)*4.5+.33;update();reveal()}
function startTour(){
 if(panel.open||document.querySelector('dialog[open]'))return;
 stop();wasFull=!!document.fullscreenElement;
 panel.showModal();movie.currentTime=0;update();status();play()
}
function end(){
 movie.pause();panel.close();clearTimeout(idle);
 if(!wasFull&&document.fullscreenElement)document.exitFullscreen().catch(()=>{})
}
movie.loop=true;movie.ontimeupdate=update;movie.onplay=movie.onpause=status;
movie.onerror=()=>{$('shot').textContent='影片载入失败，请刷新重试'};
panel.addEventListener('archive',startTour);
$('leave').onclick=end;
panel.oncancel=e=>{e.preventDefault();end()};
$('enterScene').onclick=()=>{const id=shots[index()][0];end();mode(false);jump(id)};
$('prev').onclick=()=>go(index()-1);$('next').onclick=()=>go(index()+1);
$('play').onclick=toggle;
movie.onclick=e=>{if(e.pointerType==='touch'||panel.classList.contains('quiet'))reveal();else toggle()};
seek.oninput=()=>{movie.currentTime=+seek.value;update();reveal()};
$('loop').onclick=()=>{$('loop').setAttribute('aria-pressed',movie.loop=!movie.loop);reveal()};
$('screen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{movie.webkitEnterFullscreen?.()}};
panel.onpointermove=panel.onpointerdown=panel.onfocusin=reveal;
window.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey)return;
 if(!panel.open){if(e.code==='KeyT'&&!e.repeat){e.preventDefault();startTour()}return}
 let fn={Space:toggle,KeyF:$('screen').onclick,KeyT:end,ArrowLeft:()=>go(index()-1),ArrowRight:()=>go(index()+1)}[e.code];
 if(fn){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)fn();reveal()}
},true);

})();
