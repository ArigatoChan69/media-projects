"""Normal-speed file reads with objective FFmpeg filters. No display or sound output."""
from concurrent.futures import ThreadPoolExecutor
from transcribe import save,Path
import subprocess, time,re
def run(p):
 t=time.monotonic()
 proc=subprocess.run(['ffmpeg','-hide_banner','-loglevel','info','-nostats','-xerror','-threads','2','-re','-i',str(p),'-vf','scale=270:480:flags=area,blackdetect=d=0.05:pix_th=0.08,freezedetect=n=-55dB:d=0.5','-af','silencedetect=n=-52dB:d=1.2','-f','null','-'],capture_output=True,text=True,check=True)
 (Path('cache')/(p.stem+'.playback.log')).write_text(proc.stderr)
 return dict(file=p.name,elapsed_s=round(time.monotonic()-t,2),events=[s for s in proc.stderr.splitlines() if re.search(r'black_start:|freeze_(start|end|duration):|silence_(start|end):',s)],summary=proc.stderr.strip().splitlines()[-1])
with ThreadPoolExecutor(3) as pool:
 save('reports/playback_check.json',list(pool.map(run,sorted(Path('output/videos').glob('*.mp4')))))
