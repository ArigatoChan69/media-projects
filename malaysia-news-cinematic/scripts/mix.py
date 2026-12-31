import numpy as np,json
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
R=48000;N=56*R
rng=np.random.default_rng(95);fx=np.zeros((N,2))
def filt(x,fr,kind):return sosfilt(butter(2,fr,btype=kind,fs=R,output='sos'),x)
def put(at,y,pan=0):
 n=round(at*R);p=np.array(pan);fx[n:n+len(y)]+=y[:,None]*np.stack([1-p,1+p],axis=-1)
def time(d):return np.arange(int(R*d))/R
cuts=json.load(open('timeline/edit.json'))
for k in [0,2,8,10,13,18,20,26]:
 t=time(.76);put(cuts[k]+(.48 if k in [8,10,13,18,20,26] else .055),.22*np.sin(6.283*(48*t+2.3*(1-np.exp(-35*t))))*np.exp(-6*t)*np.minimum(t*250,1))
for k in [2,5,7,12,16,21,24,26]:
 t=time(.5);y=filt(rng.normal(size=len(t)),[180,1700],'bandpass');put(cuts[k]-.34,y*.114*np.sin(t*6.283)**3,np.linspace(-.8,.8,len(t)))
for k in [1,3,4,9,11,14,15,17,19,22,25]:
 for r in [0,.052]:
  t=time(.13);y=filt(rng.normal(size=len(t)),[900,6800],'bandpass');put(cuts[k]+.045+r,.14*y*np.exp(-t*65)*(.55 if r else 1),.2)
for k in [3,15,17,19]:
 t=time(.62);put(cuts[k],.041*filt(rng.normal(size=len(t)),[600,6200],'bandpass')*np.sin(t*5)**2*(1+.6*np.sin(370*t)),-.25)
for k in [0,2,9,12,21,24]:
 t=time(cuts[k+1]-cuts[k]);put(cuts[k],.022*filt(rng.normal(size=len(t)),[160,3300],'bandpass')*np.sin(t*np.pi/t[-1])**.5)
def wav(path,x):write(path,R,(np.clip(x,-1,1)*32767).astype('int16'))
wav('sfx/foley.wav',fx)
v=read('narration/voice.wav')[1]/32768.;v=np.pad(v[:N],(0,max(0,N-len(v))))
v=filt(v,78,'highpass');v=np.tanh(v*1.7)
music=read('soundtrack/score.wav')[1]/32768.
duck=uniform_filter1d(np.abs(v),18000)
music*=.027/np.std(music)
music*=np.interp(time(56),[0,25.8,26.4,27.2,28.3,51.6,52.2,53.1,55.2,56],[1,1,.06,.06,1,1,.15,1.25,1.35,0])[:,None]
mix=.64*v[:,None]+music*(1.45-np.clip(duck*10,0,.68))[:,None]+fx
wav('soundtrack/mix.wav',mix)
