from pathlib import Path
import json
D=Path('w56/dist')
def read(name):return (Path('w55/dist')/name).read_text()
def write(name,s):(D/name).write_text(s)
routes=json.load(open('v56/routes.json'),parse_float=lambda x:round(float(x),6))
write('routes.json',json.dumps(routes,separators=(',',':')))
h=read('index.html').replace('v=55','v=56').replace('5.5','5.6').replace('观赏模式 · T','实时运镜 · T').replace('<footer>','''<footer>
<div hidden id="rail56" class="glass">
<div><select id="choice56" aria-label="拍摄路线"><option value="0">井心环绕 · 360°</option><option value="1">穿过内拱</option><option value="2">三人登岸</option></select>
<button id="hold56">暂停</button><button id="take56">接手飞行</button><button id="archive56">旧版短片</button></div>
<div><input id="position56" type="range" min="0" max="24" step="0.01" value="0" aria-label="镜头位置"><output id="degree56">0°</output></div></div>''').replace('探索指南</h2>','探索指南</h2><p>按 T 开启或退出实时运镜。拖动进度条定格，点击「接手飞行」从当前镜头继续探索。</p>')
write('index.html',h)
write('style.css',read('style.css')+"""
.riding #spots,.riding #hint,#rail56[hidden]{display:none}
#rail56{border-radius:19px;padding:10px 14px;width:min(460px,94vw);color:#f8edd5;font-size:14px}
#rail56>div{display:flex;align-items:center;justify-content:space-between;gap:6px}
#rail56 button,#choice56{color:inherit;font:inherit;padding:6px 8px;background:transparent;border:none;cursor:pointer;white-space:nowrap;border-radius:9px}
#choice56,#hold56{background:#f6ce8321!important;color:#ffe1a3!important}
#choice56 option{background:#242620}
#position56{flex:1;min-width:0;accent-color:#e4b66c;cursor:pointer;touch-action:none}
#degree56{font-variant-numeric:tabular-nums;min-width:52px;text-align:right}
#rail56 button:hover{background:#ffffff20}
#rail56>div+div{margin-top:8px}
@media(max-width:440px){#rail56{padding:8px}#rail56 button,#choice56{padding:6px 3px}#rail56>div{gap:2px}}
@media(max-width:365px){#archive56{display:none}}
""")
write('tour.js',read('tour.js').replace("$('watch').onclick=startTour;","panel.addEventListener('archive',startTour);").replace("if(location.hash==='#tour')startTour()",""))
j=read('viewer.js').replace('v=55','v=56').replace('start().catch(failure);','').replace('function zoom(d){','function zoom(d){leaveRail();').replace('function mode(v){','function mode(v){leaveRail();').replace('async function jump(i){','async function jump(i){leaveRail();').replace('if(!busy&&!dirty&&','if(!railPath&&!busy&&!dirty&&').replace('if(!current)return;\n let w','if(!current)return;\n let w')
j=j.replace('activeInput?1460000:3300000','railPath&&railPlaying?1280000:activeInput?1460000:3300000')
j+='\n'+Path('v56/live.js').read_text()+"""
start().then(()=>{if(location.hash==='#tour'||location.search.includes('tour=360'))beginRail()}).catch(failure);
"""
j=j.replace("start().then(()=>{if(location.hash==='#tour'||location.search.includes('tour=360'))beginRail()})","const autoTour=location.hash==='#tour'||location.search.includes('tour=360');start().then(()=>{if(autoTour)beginRail()})")
write('viewer.js',j)
write('gpu.js',read('gpu.js').replace("G.uniform1f(loc('effect'),1)","G.uniform1f(loc('effect'),railPath?0:1)"))
write('engine.js',read('engine.js').replace('if(pz>0){',"if(pz>0 && !(typeof railPath!=='undefined' && railPath)){"))
write('history.html',read('history.html').replace('"v55/check145.png", 2525, 3919039]]','"v55/check145.png", 2525, 3919039], ["V5.6", "内拱背面 · 仪盘与检修台", "log/inner56.jpg", "v56/f1_145.png", 2528, 3932743]]'))
