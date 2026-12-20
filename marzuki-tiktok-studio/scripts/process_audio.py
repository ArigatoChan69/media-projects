"""Extract frame-aligned audio, score sparingly, duck the bed, and normalise in two passes."""
import numpy as np,subprocess as sp,re,json,sys
from scipy.ndimage import gaussian_filter1d
from scipy.io import wavfile
from track_faces import FPS,SRC
from transcribe import Path,save
SR=48000
def extract(s):
    frames=s['stop']-s['start']
    cmd=['ffmpeg','-loglevel','error','-ss',str(s['start']/FPS),'-i',SRC,'-vn','-t',str(frames/FPS),'-af','highpass=f=64:p=2,equalizer=f=270:t=q:w=1.1:g=-0.85,equalizer=f=2850:t=q:w=1:g=0.65,equalizer=f=7100:t=q:w=2:g=-0.65,acompressor=threshold=0.16:ratio=1.65:attack=14:release=150:knee=2.2:makeup=1.12','-ar',str(SR),'-ac','2','-f','f32le','-']
    x=np.frombuffer(sp.check_output(cmd),np.float32).reshape(-1,2).copy()
    n=round(frames/FPS*SR)
    assert abs(len(x)-n)<96, (len(x),n)
    return np.pad(x[:n],((0,max(0,n-len(x))),(0,0)))
def db(x):return round(float(20*np.log10(np.sqrt(np.mean(x**2))+1e-10)),2)
def note(m,at,key,level=1,release=2,kind='felt',pan=0):
    start=round(at*SR); n=min(len(m)-start,int(SR*release*4.2))
    if n<=0:return
    t=np.arange(n)/SR; f=440*2**((key-69)/12)
    y=np.zeros(n)
    for h,g in enumerate([1,.38,.17,.06,.04,.024,.014],1):
        if kind=='air' and h>2:break
        phase=2*np.pi*f*h*(1+.00013*h*h)*t
        y+=g*(np.sin(phase)+.45*np.sin(phase*1.0011+.18))*np.exp(-t*(1+.6*(h-1))/release)
    attack={'felt':.012,'air':.65,'plink':.003}[kind]
    y*=level*(1-np.exp(-t/attack))
    m[start:start+n]+=np.column_stack([y*(1-pan),y*(1+pan)])
def score(i,c,l):
    bed=np.zeros((l,2),np.float32);fx=np.zeros_like(bed)
    if i==1:
        for when,key,lv in [(2.3,50,.62),(2.53,57,.32),(5.8,64,.21),(10.4,54,.42),(10.6,61,.22),(14.3,57,.28),(19.9,52,.35),(20.23,59,.25)]:
            note(bed,when,key,lv,2.55,pan=.18 if key>56 else -.12)
        bed*=np.interp(np.arange(l)/SR,[0,19,25,45],[1,1,0,0])[:,None]
    elif i==2:
        for when,key in [(4,45),(6,52),(10,59),(16,47),(19,54),(23,61),(26,52),(28,57)]:
            note(bed,when,key,.6 if key<50 else .32,3.9,'air',.18 if key>50 else -.16)
        bed*=np.interp(np.arange(l)/SR,[0,26,33,45],[1,1,0,0])[:,None]
        note(fx,1506.01-c['segments'][0]['start']/FPS,76,.46,.095,'felt')
    elif i==3:
        for offset in [1.8,10.2,19.2]:
            for when,key,lv in [(0,50,.48),(.06,57,.3),(.55,66,.24),(1.7,69,.24),(3.32,55,.42),(3.87,62,.22),(4.36,64,.23),(5.5,59,.3),(6,62,.2)]:
                note(bed,offset+when,key,lv,.48,'plink',.14 if key>57 else -.12)
        t=np.arange(round(.22*SR))/SR;v=np.sin(2*np.pi*(365*t+36*(1-np.exp(-t/.047))))*(1-np.exp(-t/.002))*np.exp(-t/.035)
        p=int((836.90-c['segments'][0]['start']/FPS)*SR);fx[p:p+len(v)]=v[:,None]
    elif i==4:
        for k,(low,high) in enumerate([(48,64),(43,62),(45,60),(41,57),(48,64),(43,62),(41,60)]):
            t=1.1+5.42*k
            note(bed,t,low,.55,2.1,'felt',-.12);note(bed,t+.19,low+7,.33,1.8,'felt',.12)
            note(bed,t+.51,high,.24,2.4,'felt',.18);note(bed,t+2.9,high-2,.15,1.6,'felt',-.07)
        bed*=np.interp(np.arange(l)/SR,[0,24.5,26,30,32,39,40.7],[1,1,.24,.24,1,.55,0])[:,None]
    else:
        for when,key in [(2,50),(4,57),(9,64),(12,45),(15,52),(21,47),(22,54),(26,50),(30,57)]:
            note(bed,when,key,.45,3.75,'air',.12 if key>54 else -.12)
    # Short stereo reflections. Identical score on every invocation.
    for delay,gain in [(.043,.12),(.072,.1),(.129,.06),(.232,.05)]:
        j=int(delay*SR);bed[j:]+=bed[:-j,::-1]*gain
    return bed,fx
def process(c):
    i=c['number'];segs=[]
    for j,s in enumerate(c['segments']):
        x=extract(s)
        a=int(SR*(.012 if not j else .022));b=int(SR*((.15 if i==3 else .075) if j==len(c['segments'])-1 else .028))
        x[:a]*=np.sin(np.linspace(0,np.pi/2,a))[:,None]**2;x[-b:]*=np.cos(np.linspace(0,np.pi/2,b))[:,None]**2
        segs.append(x)
    x=np.vstack(segs)
    music,fx=score(i,c,len(x))
    env=np.sqrt(np.mean(x[:len(x)//480*480].reshape(-1,960)**2,axis=1))
    duck=gaussian_filter1d(np.clip((env-.009)/.069,0,1),14)
    music*=np.interp(np.arange(len(x))/480,np.arange(len(duck)),1-.47*duck)[:,None]
    music*=10**((db(x)-[0,24,24,23,22,24][i]-db(music))/20)
    music[-SR:]*=np.linspace(1,0,SR)[:,None]
    if fx.any():fx*=10**(-25/20)/np.max(np.abs(fx))
    wavfile.write(f'assets/music/score{i}.wav',SR,music)
    if fx.any():wavfile.write(f'assets/sfx/accent{i}.wav',SR,fx)
    premix=f'cache/premix{i}.wav';wavfile.write(premix,SR,x+music+fx)
    audio=['ffmpeg','-hide_banner','-y','-i',premix,'-af']
    first='loudnorm=I=-14:TP=-1.8:LRA=9:print_format=json'
    p=sp.run(audio+[first,'-f','null','-'],capture_output=True,text=True,check=True)
    v=json.loads(re.search(r'\{\s*"input_i".*?\}',p.stderr,re.S)[0])
    second=first+f":measured_I={v['input_i']}:measured_LRA={v['input_lra']}:measured_TP={v['input_tp']}:measured_thresh={v['input_thresh']}:offset={v['target_offset']}:linear=true"
    p=sp.run(audio+[second,'-ar','48000','-c:a','pcm_s24le',f'cache/mix{i}.wav'],capture_output=True,text=True,check=True)
    rec=dict(dialogue_rms=db(x),score_rms=db(music),difference_db=round(db(x)-db(music),1),sfx_peak=float(np.max(np.abs(fx))),loudnorm=json.loads(re.search(r'\{\s*"input_i".*?\}',p.stderr,re.S)[0]))
    save(f'analysis/mix{i}.json',rec);print(i,rec,flush=True)
if __name__=='__main__':
 for c in json.load(open('analysis/selected_clips.json')):
    if len(sys.argv)==1 or str(c['number']) in sys.argv[1:]:process(c)
