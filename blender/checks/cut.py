import subprocess as sp,json,sys
from pathlib import Path as P
d=P('v59')
paths=sorted((d/'frames').glob('?_????.png'))
FF=['ffmpeg','-v','error','-y','-threads','2','-filter_threads','2']
def run(a):
 sp.run(FF+a,check=True)
def encode(dst,crf=16):
 return ['-an','-c:v','libx264','-preset','fast','-crf',str(crf),'-threads','3','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)]
def motion():
 assert len(paths)==528
 with sp.Popen(FF+['-framerate','12','-f','image2pipe','-vcodec','png','-i','-','-g','48','-force_key_frames','24,36']+encode('VI-59-Motion.mp4',15),stdin=sp.PIPE) as p:
  for f in paths:p.stdin.write(f.read_bytes())
  p.stdin.close()
  assert not p.wait()
def timing():
 shots=json.load(open('v58/edit/shots.json'))
 parts=[]
 for i in [0,1,2,*range(10,19)]:
  x=shots[i];f=d/('clip%02d.mp4'%i)
  parts.append(f.name)
  if i==2:
   if "stills" in sys.argv:continue
   run(['-i','VI-59-Motion.mp4','-vf','scale=960:540:flags=lanczos,fps=24,setsar=1','-g','48','-force_key_frames','24,36']+encode(f,17))
   continue
  if f.exists():continue
  title=x['name'].replace('同机位复刻','Blender 复刻').replace('画集原画','画集原画  /  II')
  vf='scale=960:540:force_original_aspect_ratio=decrease,pad=960:540:(ow-iw)/2:(oh-ih)/2:color=0x111b1b,setsar=1'
  if i<18:
   if i==17:title='V5.6 · 补全背面'
   vf+=f",drawtext=fontfile=/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc:text='{title}':fontsize=18:fontcolor=0xffefd0:x=23:y=23:box=1:boxcolor=0x131f20@0.87:boxborderw=10"
   if i==0:vf=vf.replace('x=23:y=23','x=23:y=h-44')
  if i==18:vf+=',fade=t=out:st=3:d=1'
  run(['-loop','1','-framerate','24','-i',str(P('v58/edit')/x['image']),'-vf',vf,'-frames:v',str(24*x['seconds'])]+encode(f,16))
 if "stills" in sys.argv:return
 (d/'cut.txt').write_text(''.join("file '"+f+"'\n" for f in parts))
 chapters=[(0,8,'原画与复刻'),(8,32,'井心环绕'),(32,44,'穿过内拱'),(44,52,'三人登岸'),(52,76,'版本回放'),(76,80,'回到画集')]
 (d/'chapters.txt').write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={a*1000}\nEND={b*1000}\ntitle={n}\n' for a,b,n in chapters))
 run(['-f','concat','-safe','0','-i','v59/cut.txt','-i','v59/chapters.txt','-map','0:v','-map_chapters','1','-c','copy','-movflags','+faststart','VI-59-Timing.mp4'])
if __name__=='__main__':
 if 'stills' not in sys.argv:motion()
 timing()
