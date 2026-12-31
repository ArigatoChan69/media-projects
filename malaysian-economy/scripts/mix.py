import numpy as np,json
from scipy.io.wavfile import read,write
from scipy.signal import butter,sosfilt
from scipy.ndimage import uniform_filter1d
R=48000;N=110*R
rng=np.random.default_rng(95);fx=np.zeros((N,2))
def filt(x,fr,kind):return sosfilt(butter(2,fr,btype=kind,fs=R,output='sos'),x)
def put(at,y,pan=0):
 n=round(at*R);p=np.array(pan);fx[n:n+len(y)]+=y[:,None]*np.stack([1-p,1+p],axis=-1)
def time(d):return np.arange(int(R*d))/R
cuts=json.load(open('timeline/edit.json'))
for k in [0,3,6,14,19,22,24,31,35,41,45]:
 t=time(.76);put(cuts[k]+(.48 if k in [6,14,19,22,24,31,35,41] else .055),.22*np.sin(6.283*(48*t+2.3*(1-np.exp(-35*t))))*np.exp(-6*t)*np.minimum(t*250,1))
for k in [2,5,8,12,17,19,23,26,28,32,36,39,42,44]:
 t=time(.5);y=filt(rng.normal(size=len(t)),[180,1700],'bandpass');put(cuts[k]-.34,y*.114*np.sin(t*6.283)**3,np.linspace(-.8,.8,len(t)))
for k in [1,4,9,11,15,18,21,25,28,30,32,33,34,38,40,43,44]:
 for r in [0,.052]:
  t=time(.13);y=filt(rng.normal(size=len(t)),[900,6800],'bandpass');put(cuts[k]+.045+r,.14*y*np.exp(-t*65)*(.55 if r else 1),.2)
for k in [19,22,26,34]:
 t=time(.62);put(cuts[k],.041*filt(rng.normal(size=len(t)),[600,6200],'bandpass')*np.sin(t*5)**2*(1+.6*np.sin(370*t)),-.25)
for k in [0,2,3,4,7,11,12,13,18,23,27,29,36,39,42,45]:
 t=time(cuts[k+1]-cuts[k]);put(cuts[k],.022*filt(rng.normal(size=len(t)),[160,3300],'bandpass')*np.maximum(0,np.sin(t*np.pi/t[-1]))**.5)
for k,dur in [(5,2.1),(17,2),(21,1.46),(28,1.4),(32,1),(33,1)]:
 t=time(dur);put(cuts[k]+.28,.009*np.sin(6.283*(310*t+145*t*t/dur))*np.sin(np.pi*t/dur)**2,np.linspace(-.65,.65,len(t)))
 for m in range(6):
  t=time(.072);put(cuts[k]+.32+m*dur/5,.032*np.sin(6.283*t*(742+64*m))*np.exp(-74*t),m*.16-.4)
for k in [14,22,31,35]:
 for d in range(7):
  t=time(.04);put(cuts[k]+.05+.063*d,.031*filt(rng.normal(size=len(t)),[1550,5500],'bandpass')*np.exp(-90*t))
for at in [41.63,50.76]:
 t=time(.23);put(at,.028*np.sin(2*np.pi*t*1360)*np.sin(np.pi*t/.23)**6,.28)
for k in [3,12,36,42]:
 t=time(2.8); noise=filt(rng.normal(size=len(t)),[78,560 if k==3 else 1620],'bandpass')
 put(cuts[k]-.4,.058*noise*np.sin(t*np.pi/2.8)**2,np.linspace(.55,-.4,len(t)))
def wav(path,x):write(path,R,(np.clip(x,-1,1)*32767).astype('int16'))
wav('sfx/foley.wav',fx)
v=read('narration/voice.wav')[1]/32768.;v=np.pad(v[:N],(0,max(0,N-len(v))))
v=filt(v,78,'highpass');v=np.tanh(v*1.7)
music=read('soundtrack/score.wav')[1]/32768.
duck=uniform_filter1d(np.abs(v),18000)
music*=.031/np.std(music)
music*=np.interp(time(110),[0,25.8,26.4,27.2,28.3,84.6,85.1,88.8,108.3,110],[1,1,.06,.06,1,1,.15,1.25,1.35,0])[:,None]
mix=.64*v[:,None]+music*(1.45-np.clip(duck*10,0,.68))[:,None]+fx
wav('soundtrack/mix.wav',mix)
