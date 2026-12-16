import subprocess as sp, json,os,sys
from pathlib import Path
for short,total,rate in [('Motion',44,12),('Timing',80,24)]:
 f='VI-59-'+short+'.mp4'
 a=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_chapters','-count_frames','-of','json',f]))
 v=a['streams'][0]
 print(f,v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['nb_read_frames'],v['duration'],os.stat(f).st_size)
 assert int(v['nb_read_frames'])==total*rate and abs(float(v['duration'])-total)<.01
 if total==80:assert [int(float(z['start_time'])) for z in a['chapters']]==[0,8,32,44,52,76]
 Path('v59/'+short+'.json').write_text(json.dumps(a,ensure_ascii=False,indent=1))
 sp.run(['ffmpeg','-v','error','-xerror','-i',f,'-f','null','-'],check=True)
