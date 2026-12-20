"""Per-frame stream inspection, decode and visual review sheets."""
import json,sys,subprocess as sp, numpy as np,os
from pathlib import Path
out=Path('quality-control');out.mkdir(exist_ok=True)
def run(args):return sp.check_output([str(a) for a in args])
def ff(name,args):return run(['ffmpeg','-hide_banner','-xerror','-v','error','-nostdin','-y','-i',name,*args])
def validate(name):
 f=Path(name);print('Check',f,flush=True)
 tag=f.stem.replace('SolarTimur_Commercial_','')
 info=json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]))
 (out/(tag+'.probe.json')).write_text(json.dumps(info,indent=2))
 if f.suffix in ('.png','.jpg','.wav'):
  track=info['streams'][0]
  if f.suffix=='.wav':
   assert track['codec_name']=='pcm_s24le' and track['sample_rate']=='48000' and track['channels']==2 and float(track['duration'])==45
  else:
   assert (track['width'],track['height'])==(3840,2160)
  ff(f,['-f','null','-'])
  return
 video,audio=info['streams'][:2];full='Commercial' in f.name
 size=(3840,2160) if '4K' in tag else ((1080,1920) if 'Vertical' in tag else (1920,1080))
 n=2700 if full else 240
 assert (video['width'],video['height'])==size
 assert int(video['nb_frames'])==n and video['avg_frame_rate']==video['r_frame_rate']=='60/1'
 assert all(abs(float(track['duration'])-n/60)<.0001 and abs(float(track['start_time']))<.0001 for track in [video,audio])
 assert all(video.get(k)=='bt709' for k in ['color_space','color_transfer','color_primaries'])
 assert audio['channels']==2 and audio['sample_rate']=='48000'
 if f.suffix=='.mp4':
  assert video['profile']=='High' and video['pix_fmt']=='yuv420p' and video['codec_name']=='h264' and audio['codec_name']=='aac'
  assert video['sample_aspect_ratio']=='1:1'
  header=f.open('rb').read(1024*1024)
  assert 0<header.index(b'moov')<header.index(b'mdat')
  stamps=np.array([int(x) for x in run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','csv=p=0',f]).splitlines()])
  step=int(video['time_base'].split('/')[1])/60
  assert np.array_equal(np.sort(stamps),np.arange(n)*step)
 else:assert 'yuva' in video['pix_fmt'] and video['profile']=='4444'
 log=sp.run(['ffmpeg','-v','info','-nostats','-i',f,'-vn','-af','loudnorm=I=-14:TP=-1:LRA=8:print_format=json','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
 loud=json.loads(log[log.rfind('{'):log.rfind('}')+1]);print('Loudness',loud['input_i'],loud['input_tp'],flush=True)
 if full:assert abs(float(loud['input_i'])+14)<.6 and float(loud['input_tp'])<=-1
 # All video and audio packets decoded with abort-on-error. Simultaneous small-frame analysis.
 landscape='Vertical' not in tag
 w,h=(192,108) if landscape else (108,192)
 pix=ff(f,['-map','0:v:0','-vf',f'scale={w}:{h}:flags=area,format=gray','-fps_mode','passthrough','-c:v','rawvideo','-f','rawvideo','pipe:1','-map','0:a:0','-f','null','-'])
 a=np.frombuffer(pix,dtype=np.uint8).reshape(-1,w*h)
 assert len(a)==n
 lum=a.mean(axis=1);dev=a.std(axis=1)
 delta=np.mean(np.abs(np.diff(a.astype('int16'),axis=0)),axis=1)
 ranges=lambda c:[[int(g[0]),int(g[-1])] for g in np.split(np.where(c)[0],np.where(np.diff(np.where(c)[0])!=1)[0]+1) if len(g)>0]
 data=dict(frames=len(a),full_decode='pass',loudness=loud,black=ranges(lum<10),low_contrast=ranges(dev<3),identical_thumbnail_runs=[b for b in ranges(delta==0) if b[1]-b[0]>=10],low_motion=[b for b in ranges(delta<.019) if b[1]-b[0]>=35],largest_changes=[(int(j)+1,round(float(delta[j]),3)) for j in np.argsort(delta)[-12:][::-1]])
 print(data['black'],data['low_contrast'],data['identical_thumbnail_runs'],data['largest_changes'][:5],flush=True)
 (out/(tag+'.scan.json')).write_text(json.dumps(data,indent=2))
 if full:assert not data['black']
if __name__=='__main__':
 for f in sys.argv[1:]:validate(f)
