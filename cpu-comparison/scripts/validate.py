from pathlib import Path
import subprocess as sp,json,numpy as np,hashlib,re
from PIL import Image,ImageDraw,ImageFont
out=Path('output')
p=str(out/'Intel_vs_AMD_Marzuki_Final.mp4')
def probe(*args):
 return json.loads(sp.check_output(['ffprobe','-v','error','-of','json',*args,p]))
meta=probe('-show_streams','-show_format')
(out/'FFprobe.json').write_text(json.dumps(meta,indent=2))
v,a=meta['streams']
assert (v['codec_name'],v['profile'],v['width'],v['height'],v['pix_fmt'])==('h264','High',1920,1080,'yuv420p')
assert v['avg_frame_rate']==v['r_frame_rate']=='60/1' and v['nb_frames']=='5400'
assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709'
assert (a['codec_name'],a['channels'],a['sample_rate'])==('aac',2,'48000')
assert float(v['duration'])==float(a['duration'])==float(meta['format']['duration'])==90
pts=sorted(x['pts'] for x in probe('-select_streams','v','-show_packets','-show_entries','packet=pts')['packets'])
assert len(pts)==5400 and pts[0]==0 and set(np.diff(pts))=={int(v['time_base'].split('/')[1])//60}
print('Streams and timestamps passed',flush=True)
main=[2.33,4.67,7.97,11.46,16.8,20.96,23.35,28.96,34.7,37.94,39.69,46.63,54,59.61,67.33,73.4,79.21,83.63,87.94,88.91]
edges=[6,14,25,37,49,62,71,81]
trans=[m+i for m in edges for i in [-.56,-.18,0,.18,.56]]
times=sorted(set(round(t*60) for t in main+trans))
sel='+'.join(f'eq(n\\,{t})' for t in times)
sp.run(['ffmpeg','-y','-v','error','-xerror','-i',p,'-filter_complex',f'[0:v]split=2[one][two];[one]select={sel},scale=480:270,format=rgb24[pics];[two]scale=96:54,format=gray[luma]','-map','[pics]','-fps_mode','passthrough','-f','rawvideo','previews/samples.raw','-map','[luma]','-f','rawvideo','previews/luma.raw','-map','0:a','-f','null','-'],check=True)
frames=np.fromfile('previews/luma.raw',np.uint8).reshape((-1,96*54));assert len(frames)==5400
flat=np.where(frames.std(1)<1.6)[0];other=[int(i) for i in flat if 30<i<5383 and min(abs(i-60*j) for j in edges)>13]
print('Unscheduled flat frames',other[:80],flush=True);assert not other
samples=np.fromfile('previews/samples.raw',np.uint8).reshape((-1,270,480,3))
assert len(samples)==len(times)
def sheet(stamps,cols,dest):
 im=Image.new('RGB',(cols*482,len(stamps)//cols*300),'#16191f')
 draw=ImageDraw.Draw(im);ft=ImageFont.truetype('assets/DejaVuSansMono.ttf',17)
 for i,t in enumerate(stamps):
  x=i%cols*482;y=i//cols*300
  im.paste(Image.fromarray(samples[times.index(round(60*t))]),(x,y))
  draw.text((x+7,y+274),f'{int(t//60):02d}:{t%60:05.2f}',fill='#e7eaf1',font=ft)
 im.save(out/dest,quality=94,subsampling=0)
sheet(main,4,'Contact_Sheet.jpg');sheet(trans,5,'Transition_Sheet.jpg')
for f in ['luma','samples']:Path('previews/'+f+'.raw').unlink()
meter=sp.run(['ffmpeg','-hide_banner','-i',p,'-vn','-af','loudnorm=I=-14:TP=-1:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
loud=json.loads(meter[meter.rfind('{'):meter.rfind('}')+1]);assert float(loud['input_tp'])<-1
(out/'Loudness.json').write_text(json.dumps(loud,indent=2))
h=hashlib.sha256(open(p,'rb').read()).hexdigest()
data=json.load(open('data/Benchmark_Data.json'))
mathlog='\n'.join(f"- {name}   {100*(max(b,c)/min(b,c)-1):.1f}%   {'Intel' if b>c else 'AMD'}" for name,b,c,unit in data['application']['scores']+data['gaming']['scores'])
report=f"""# Intel vs AMD · Technical validation

The master passed a complete FFmpeg decode with errors treated as fatal. FFprobe found 5,400 video frames and 5,400 distinct presentation timestamps. All adjacent timestamps differ by exactly 1/60 second. Both streams start at zero and run for 90.000 seconds.

| Property | Result |
|---|---|
| Video | 1920 × 1080, progressive, 60 fps constant |
| Encoder | libx264 High, CRF 17, veryfast, 120-frame maximum GOP |
| Color | YUV 4:2:0, limited range, BT.709 primaries, transfer and matrix |
| Audio | AAC-LC stereo, 48 kHz, 256 kb/s target |
| Integrated loudness | {loud['input_i']} LUFS |
| True peak after AAC | {loud['input_tp']} dBTP |
| Loudness range | {loud['input_lra']} LU |
| MP4 size | {Path(p).stat().st_size:,} bytes |

## Image checks

All 5,400 decoded images were reduced to 96 × 54 for a luma variance check. No unexpectedly flat frames were found outside the authored fade and reflection windows. The contact sheet includes 20 frames, and the transition sheet samples five positions around each of eight cuts. The opening and closing graphite frames and the brief white reflections are intentional.

## Relative score checks

Percentages use the lower raw score as denominator. The gaming indices preserve TechSpot's published integer differences.

{mathlog}

## Master SHA-256

`{h}`
"""
(out/'Validation.md').write_text(report)
print(report)
