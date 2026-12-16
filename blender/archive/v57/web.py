import json
from pathlib import Path
d=Path('w57/dist')
def read(k):return Path('w56/dist',k).read_text()
def write(k,s):(d/k).write_text(s)
write('routes.json',json.dumps(json.load(open('v57/routes.json'),parse_float=lambda x:round(float(x),7)),separators=(',',':')))
write('index.html',read('index.html').replace('v=56','v=57').replace('5.6','5.7'))
j=read('viewer.js').replace('v=56','v=57').replace('active=i;current=ref;', 'active=i;current=ref;liveOnly=false;').replace('railPath=path;', 'liveOnly=true;railPath=path;').replace('if(asp<1)span=state.t*(.53+.33*asp);','if(asp<1)span=state.t*(.53+.33*asp);\n if(railPath&&railIndex===2)span=state.t*max(.7,asp*9/16);').replace('!flying&&[61,62]', '!liveOnly&&!flying&&[61,62]')
write('viewer.js',j)
pairs=[(7.286,19.214),(7.105,19.269),(8.078,19.493),(7.952,19.333),(8.892,19.982),(8.796,19.797)]
g=read('gpu.js').replace('group55>0.','group55>10.').replace('g.cloud?g.id:0','g.cloud||g.id===8?g.id:0').replace('railPath?0:1','liveOnly?0:1')
g=g.replace('float hash(vec3 p)', '''float sole(vec2 xy,vec2 center){
 vec2 d=xy-center;
 vec2 s=vec2((d.x+.33*d.y)/.092,d.y/.132);
 vec2 f=(d-vec2(.028,0.))/vec2(.16,.195);
 return .35*exp(-dot(s,s))+.11*exp(-dot(f,f));
}
float hash(vec3 p)''').replace('float a=grain(q),b=grain(q*5.),g=grain(q*24.);','''float footprint=max(length(dFdx(q)),length(dFdy(q)));
 float a=grain(q),b=mix(grain(q*5.),.5,smoothstep(.06,.25,footprint)),g=mix(grain(q*24.),.5,smoothstep(.013,.059,footprint));''')
g=g.replace(' float dep=dot(h,f);',''' if(group55==8. && abs(p.x-8.)<1.6 && abs(p.y-19.6)<1.){
  float shade='''+'+'.join('sole(p.xy,vec2(%s,%s))'%xy for xy in pairs)+''';
  col*=1.-vec3(1.,1.,.87)*min(shade,.56);
 }
 col=mix(col,vec3(.74,.76,.81),.16*smoothstep(18.,64.,z));
 col=mix(col,vec3(.96,.915,.86),.24*smoothstep(60.,135.,z));
 float dep=dot(h,f);''').replace('c*=1.-.208*e-.041*a;', 'c*=1.-(.19*e+.037*a)*mix(.45,1.,smoothstep(.00032,.0012,d));').replace('.021*(paper-.5)', '.011*(paper-.5)')
write('gpu.js',g)
e=read('engine.js').replace('let phase=0','let liveOnly=false,phase=0').replace("!(typeof railPath!=='undefined' && railPath)",'!liveOnly').replace('<<16);','<<16)|(g.id<<24);',1)
e=e.replace('let grain=((Math.imul(k,1376312589)>>>24)/255-.5)*7;', 'let grain=0;').replace('   let pz=e+o[0]*D;', '''   if((col>>>24)===8&&abs(wx-8)<1.6&&abs(wy-19.6)<1){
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
   let pz=e+o[0]*D;''')
write('engine.js',e+'\nconst feet57='+json.dumps(sum(map(list,pairs),[]))+';\n')
