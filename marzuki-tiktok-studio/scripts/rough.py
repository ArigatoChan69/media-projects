"""Make frame-matched editorial proxies without baking those encodes into final video."""
from track_faces import FPS,SRC
from transcribe import json,Path
import subprocess as sp
for c in json.load(open('analysis/selected_clips.json')):
 i=c['number']; parts=[]
 if __import__("sys").argv[1:] and str(i) not in __import__("sys").argv[1:]:continue
 for j,s in enumerate(c['segments']):
    dur=(s['stop']-s['start'])/FPS
    dest=f'cache/rough-{i}-{j}.mkv'
    sp.run(['ffmpeg','-loglevel','error','-y','-ss',f"{s['start']/FPS:.7f}",'-threads','2','-i',SRC,'-t',str(dur),'-vf','scale=640:360','-c:v','libx264','-preset','ultrafast','-crf','21','-threads','2','-c:a','pcm_s16le',dest],check=True)
    parts.append("file '../"+dest+"'")
 Path('cache/concat.txt').write_text('\n'.join(parts))
 sp.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','cache/concat.txt','-c','copy',f'previews/rough-{i}.mkv'],check=True)
 print(i,flush=True)
