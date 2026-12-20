"""Check units, calculation endpoints, frame cues, pulse and downmix of the final audio."""
from pathlib import Path
import numpy as np
import json,subprocess
s=json.loads(Path("src/config/timeline.json").read_text())
cues=json.loads(Path("quality-control/cues.json").read_text())
assert s["cuts"]==[0,240,480,720,960,1380,1740,2100,2400,2700] and s['fps']==60
assert all(c["sample"]==800*c["frame"] and 0<=c["frame"]<2700 for c in cues)
assert 0<=s["solar"]<=s["load"] and s["load"]>0
saved=s["bills"][-1]-s["after"]
assert saved>=0
out=dict(monthly_rm=saved/100,annual_rm=12*saved/100,solar_kw=s["solar"]/100,load_kw=s["load"]/100,
         grid_kw=(s["load"]-s["solar"])/100,solar_share_pct=round(100*s["solar"]/s["load"],1),
         sound_cues=len(cues),samples_per_frame=800)
def audio(path):
    pcm=subprocess.check_output(["ffmpeg","-v","error","-i",path,"-vn","-ar","48000","-ac","2","-f","f32le","-"])
    return np.frombuffer(pcm,dtype="<f4").reshape(-1,2)
x=audio('deliverables/SolarTimur_Commercial_1080p_60FPS.mp4')[:45*48000]
assert len(x)==45*48000
db=lambda x:float(10*np.log10(np.mean(x*x)+1.e-16))
out.update(stereo_rms_db=[round(db(b),2) for b in x.T],mono_fold_db_change=round(db(x.mean(axis=1))-db(x),2),
           stereo_correlation=round(float(np.corrcoef(x.T)[0,1]),4),
           quietest_second_rms_dbfs=round(min(db(w) for w in np.split(x,45)),2))
# Measure repeated percussive attacks on the active part of the isolated music.
m=audio("assets/audio/music.wav")[4*48000:40*48000].mean(axis=1)
energy=np.abs(np.fft.rfft(m.reshape(-1,480)*np.hanning(480)))[:,1:96]
flux=np.maximum(0,np.diff(energy,axis=0)).sum(axis=1)
corr=np.correlate(flux-flux.mean(),flux-flux.mean(),mode="full")[len(flux)-1:]
lag=int(40+np.argmax(corr[40:61]))
out['pulse_bpm_100_to_150']=round(6000/lag,3)
assert lag==50 and out['mono_fold_db_change']>-3
out['graph_frames']=len(list(Path('assets/chart').glob("frame_*.png")))
assert out['graph_frames']==240
print(out)
Path('quality-control/audit.json').write_text(json.dumps(out,indent=2))
