"""Blender 5.1 port of pipeline.py (VSE strips API, video media_type). Working directory independent."""
import bpy as b
import argparse, time, sys, os, hashlib, json, struct, zlib, math, mathutils
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCENE=ROOT/'scene/VI-57.blend'
MUSIC=ROOT/'music'
P=argparse.ArgumentParser()
P.add_argument('mode',choices=['check','bench','render','build','encode','all','music-test'])
P.add_argument('--device',choices=['AUTO','OPTIX','CUDA','CPU'],default='AUTO')
P.add_argument('--width',type=int,default=1920)
P.add_argument('--samples',type=int,default=8)
P.add_argument('--take',default='b51')
P.add_argument('--shot',choices=['all','orbit','arch','team','bridge'],default='all')
P.add_argument('--limit',type=int,default=0)
P.add_argument('--offset',type=float,default=0,help='BGM start in seconds')
P.add_argument('--volume',type=float,default=.68)
P.add_argument('--silent',action='store_true')
A=P.parse_args(sys.argv[sys.argv.index('--')+1:])
assert A.take.isalnum() and A.width%32==0 and A.samples>0 and A.width>=320 and A.offset>=0 and 0<=A.volume<=1
W=A.width;H=W*9//16;FPS=24
PLAN=[('orbit','56 · 井心环绕',1,576,145),('arch','56 · 穿过内拱',97,384,241),('team','56 · 三人登岸',385,576,481)]
# b51: push-in from the art-book camera to the orbit start; rendered at scene frames 481-576 so the
# 576-frame environment loop (clouds, ferns, spores, lights) continues seamlessly into orbit frame 1
BRIDGE=('bridge','VI · 画集推进',1,96,60)
def ease(x):x=min(1,max(0,x));return x*x*x*(x*(6*x-15)+10)
def make_bridge(s):
 art=s.objects['01 · 还来之都'];orb=s.objects['56 · 井心环绕']
 s.frame_set(1);mb=orb.matrix_world.copy();lb=orb.data.lens;ma=art.matrix_world.copy();la=art.data.lens
 assert art.data.sensor_width==orb.data.sensor_width and art.data.shift_x==0 and art.data.shift_y==0
 cd=orb.data.copy();cd.name=BRIDGE[1];cam=b.data.objects.new(BRIDGE[1],cd);s.collection.objects.link(cam)
 fa=2*math.atan(cd.sensor_width/2/la);fb=2*math.atan(cd.sensor_width/2/lb)
 (pa,qa,_),(pb,qb,_)=ma.decompose(),mb.decompose()
 def pose(j):
  e=ease((j-20)/36);cd.lens=cd.sensor_width/2/math.tan((fa+(fb-fa)*e)/2)
  e=ease((j-36)/61);cam.matrix_world=mathutils.Matrix.LocRotScale(pa.lerp(pb,e),qa.slerp(qb,e),None)
 return pose
D=ROOT/'output'/('%s_%dx%d_s%d'%(A.take,W,H,A.samples))
D.mkdir(exist_ok=True,parents=True)
def log(*a):
 msg=' '.join(map(str,a));print('[VI]',msg,flush=True)
 with (D/'run.log').open('a',encoding='utf-8') as f:f.write(time.strftime('%Y-%m-%d %H:%M:%S ')+msg+'\n')
def frames(key,i):return D/key/('%04d.png'%i)
def valid(p):
 if not p.is_file():return False
 try:
  with p.open('rb') as f:
   if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
   while True:
    n,typ=struct.unpack('>I4s',f.read(8))
    if n>100000000:return False
    buf=f.read(n)
    if len(buf)!=n or struct.unpack('>I',f.read(4))[0]!=zlib.crc32(typ+buf):return False
    if typ==b'IHDR' and struct.unpack('>II',buf[:8])!=(W,H):return False
    if typ==b'IEND':return True
 except (OSError,struct.error):return False
def device(s):
 if A.device=='CPU':s.cycles.device='CPU';log('CPU explicitly enabled');return
 pref=b.context.preferences.addons['cycles'].preferences
 for backend in (('OPTIX','CUDA') if A.device=='AUTO' else [A.device]):
  try:
   pref.compute_device_type=backend;pref.refresh_devices()
   gpu=[d for d in pref.devices if d.type==backend]
   if gpu:
    for d in pref.devices:d.use=d.type==backend
    s.cycles.device='GPU';log('GPU',backend,[d.name for d in gpu]);return
  except Exception as e:log('Device query',backend,str(e))
 raise RuntimeError('No supported NVIDIA GPU. Check the Blender and NVIDIA driver versions. Use --device CPU only for intentional CPU renders.')
def guard():
 stamp=D/'source.sha256'
 sig=hashlib.sha256(SCENE.read_bytes()).hexdigest()
 if stamp.exists() and stamp.read_text().strip()!=sig:raise RuntimeError('Scene changed. Choose a new --take to avoid mixing frames.')
 stamp.write_text(sig)
def render():
 guard()
 b.ops.wm.open_mainfile(filepath=str(SCENE),load_ui=False)
 s=next(sc for sc in b.data.scenes if sc.name.startswith('02'))
 b.context.window.scene=s
 assert not b.utils.blend_paths(),b.utils.blend_paths()
 pose=make_bridge(s)
 assert all(cam in s.objects for _,cam,*_ in PLAN+[BRIDGE])
 log('Blender',b.app.version_string,s.name,'frames',sum(h-l+1 for _,_,l,h,_ in PLAN+[BRIDGE]))
 if A.mode=='check':return
 device(s)
 s.render.engine='CYCLES';s.render.use_persistent_data=True
 s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100
 s.render.use_border=False;s.render.use_compositing=True;s.render.use_sequencer=False
 s.render.image_settings.media_type='IMAGE';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.render.image_settings.color_depth='8';s.render.image_settings.compression=15
 s.render.use_file_extension=True;s.cycles.samples=A.samples;s.cycles.use_animated_seed=False
 s.render.fps=24;s.render.fps_base=1
 done=0;est=0;bench=A.mode=='bench'
 for key,cam,l,h,hero in PLAN+[BRIDGE]:
  if not bench and A.shot not in ('all',key):continue
  s.camera=s.objects[cam];(D/key).mkdir(exist_ok=True)
  for i in ([hero] if bench else range(l,h+1)):
   dst=frames(key,i)
   if not bench and valid(dst):continue
   start=time.perf_counter()
   if key=='bridge':s.frame_set(480+i);pose(i)
   else:s.frame_set(i)
   assert s.camera.name==cam,(s.camera.name,cam)
   tmp=dst.with_name(dst.stem+'.part.png')
   s.render.filepath=str(tmp)
   result=b.ops.render.render(scene=s.name,write_still=True)
   if 'FINISHED' not in result or not valid(tmp):raise RuntimeError('Bad render: '+str(tmp))
   os.replace(tmp,dst)
   elapsed=time.perf_counter()-start
   log(key,i,round(elapsed,2),'seconds');done+=1
   if bench:est+=elapsed*(h-l+1)
   if not bench and A.limit and done>=A.limit:return
 if bench:log('Estimate for 1152 frames (hours, includes cold start bias):',round(est/3600,2))
 else:log('New frames:',done)
def audio_file():
 if A.silent:return None
 files=[p for p in MUSIC.iterdir() if p.is_file() and p.suffix.lower() in ('.mp3','.wav','.flac','.m4a','.ogg','.aac')]
 if len(files)!=1:raise RuntimeError('Place exactly ONE permitted BGM file in music/ or explicitly add --silent.')
 return files[0]
def audio(seq,path):
 if not path:return
 strip=seq.strips.new_sound('BGM · '+path.stem,str(path),5,1)
 skip=round(A.offset*FPS)
 if strip.frame_duration<1920+skip:raise RuntimeError('Music is shorter than 80 seconds after --offset. Supply a longer track or reduce the offset.')
 strip.frame_start=1-skip;strip.frame_offset_start=skip;strip.frame_final_duration=1920
 for frame,level in [(1,0),(25,A.volume),(1848,A.volume),(1920,0)]:
  strip.volume=level;strip.keyframe_insert(data_path='volume',frame=frame)
 log('BGM',path.name,strip.frame_final_start,strip.frame_final_end)
def output(s,path,music):
 s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG'
 ff=s.render.ffmpeg;ff.format='MPEG4';ff.codec='H264';ff.constant_rate_factor='HIGH';ff.ffmpeg_preset='GOOD'
 ff.audio_codec='AAC' if music else 'NONE';ff.audio_bitrate=256;ff.audio_mixrate=48000;ff.audio_channels='STEREO'
 s.render.filepath=str(path);s.render.use_file_extension=False
def build():
 music=audio_file()
 quick=A.mode=='music-test'
 if not quick:
  guard()
  missing=[str(frames(k,i)) for k,_,l,h,_ in PLAN+[BRIDGE] for i in range(l,h+1) if not valid(frames(k,i))]
  if missing:raise RuntimeError('Missing or corrupt frames: %d. Resume render. First: %s'%(len(missing),missing[0]))
 b.ops.wm.read_factory_settings(use_empty=True)
 b.context.preferences.filepaths.save_version=0
 s=b.context.scene;s.name='VI · Local master';s.render.fps=24;s.render.fps_base=1
 s.frame_start=1;s.frame_end=1920;s.render.resolution_x=960 if quick else W;s.render.resolution_y=540 if quick else H;s.render.resolution_percentage=100
 s.view_settings.view_transform='Standard';s.render.use_sequencer=True
 seq=s.sequence_editor_create();strips=seq.strips
 audio(seq,music)
 if quick:
  video=strips.new_movie('V5.9 silent preview',str(ROOT/'preview/VI-59-Timing.mp4'),1,1)
  assert video.frame_duration==1920
 else:
  # b51 edit: shot list without version numbers; opening is a side-by-side art/replica comparison
  shots=json.loads((ROOT/'story/shots-b51.json').read_text(encoding='utf-8-sig'))
  for r in shots:s.timeline_markers.new(r['name'],frame=r['start'])
  font=None
  for p in [Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts/msyh.ttc',Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')]:
   if p.is_file():
    try:font=b.data.fonts.load(str(p));break
    except RuntimeError:pass
  if not font:raise RuntimeError('No Chinese font (msyh.ttc / NotoSansCJK) found for captions.')
  def image(name,path,ch,t,end,box_w,box_h,dx=0,dy=0):
   st=strips.new_image(name,str(path),ch,t);st.frame_final_duration=end-t
   e=st.elements[0];w,h=e.orig_width,e.orig_height
   if not w:w,h=b.data.images.load(str(path),check_existing=True).size
   st.transform.scale_x=st.transform.scale_y=min(box_w/w,box_h/h);st.transform.offset_x=dx;st.transform.offset_y=dy
   return st
  def caption(name,text,ch,t,end,loc,size=.034,left=False,box=True):
   label=strips.new_effect(name,'TEXT',ch,t,length=end-t)
   label.font=font;label.text=text;label.font_size=round(H*size);label.location=loc
   label.use_box=box;label.box_color=(.025,.032,.028,.83);label.color=(1,.9,.72,1)
   if left:
    for attr in ('anchor_x','align_x'):
     if hasattr(label,attr):setattr(label,attr,'LEFT')
   return label
  for i in [0,1,*range(10,19)]:
   r=shots[i];t=r['start'];end=r['end']+1
   if i==0:
    for path,side,ch,text in [(ROOT/'reference/ArtBook-II.webp',-1,1,'画集原画'),(ROOT/'reference/Main.png',1,2,'Blender 复刻')]:
     image(text,path,ch,t,end,W/2*.96,H,side*W/4)
     caption('Caption 0 '+text,text,ch+2,t,end,(.5+side*.25,.13))
    continue
   if r.get('grid'):
    # 3x3 grid; cells pop in 2 frames apart, cell 0 holds channel 1 for the whole shot
    for k,src in enumerate(r['grid']):
     if src.startswith('frame:'):_,key,n=src.split(':');path=frames(key,int(n))
     else:path=ROOT/src
     image('%s %d'%(r['name'],k+1),path,1 if k==0 else 4+k,t+2*k,end,W/3-8,H/3-8,(k%3-1)*W/3,(1-k//3)*H/3)
    caption('Caption %d'%i,r['name'],14,t,end,(.5,.065))
    caption('Step %d'%i,'建模过程  %d / 8'%(i-9),15,t,end,(.125,.925),size=.024,left=True)
    continue
   if i==1:
    key,cam,l,h,_=BRIDGE
    strip=strips.new_image(cam,str(frames(key,l)),1,t)
    for n in range(l+1,h+1):strip.elements.append(frames(key,n).name)
    strip.frame_final_duration=end-t;assert end-t==h-l+1
    still=image('3D 复刻 · 溶解',ROOT/'reference/Main.png',2,t,t+19,W,10*H)
    for at,v in [(t,1),(t+6,1),(t+18,0)]:
     still.blend_alpha=v;still.keyframe_insert(data_path='blend_alpha',frame=at)
    caption('Caption %d'%i,r['name'],3,t,t+36,(.5,.065))
    continue
   img=ROOT/'story'/r['image']
   if i in (1,18):img=ROOT/'reference/Main.png'
   strip=image(r['name'],img,1,t,end,W,H)
   if i==18:
    for at,v in [(1896,1),(1920,0)]:
     strip.blend_alpha=v;strip.keyframe_insert(data_path='blend_alpha',frame=at)
   else:
    caption('Caption %d'%i,r['name'],3,t,end,(.5,.065))
    if i>=10:caption('Step %d'%i,'建模过程  %d / 8'%(i-9),4,t,end,(.125,.925),size=.024,left=True)
  for (key,cam,l,h,_),start in zip(PLAN,[193,769,1057]):
   strip=strips.new_image(cam,str(frames(key,l)),1,start)
   for i in range(l+1,h+1):strip.elements.append(frames(key,i).name)
   strip.frame_final_duration=h-l+1
   assert strip.frame_duration==h-l+1
  for at in range(1,1921):assert sum(x.channel==1 and x.frame_final_start<=at<x.frame_final_end for x in seq.strips)==1
 for area in b.context.screen.areas:
  if area.type=='VIEW_3D':
   area.type='SEQUENCE_EDITOR';area.spaces.active.view_type='SEQUENCER_PREVIEW'
 base=('MusicTest' if quick else 'Master')+('' if music else '-silent')
 s.frame_set(1);output(s,D/(base+'.mp4'),music)
 b.ops.wm.save_as_mainfile(filepath=str(D/(base+'.blend')),compress=True,relative_remap=True)
 log('Timeline ready',base)
 if A.mode in ('all','encode','music-test'):
  tmp=D/(base+'.partial.mp4');output(s,tmp,music)
  if 'FINISHED' not in b.ops.render.render(animation=True) or not tmp.is_file():raise RuntimeError('Encode failed')
  os.replace(tmp,D/(base+'.mp4'));log('Movie ready',D/(base+'.mp4'))
if A.mode in ('render','bench','check','all'):render()
if A.mode in ('build','encode','music-test','all'):build()
