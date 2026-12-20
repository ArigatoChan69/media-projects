"""Solar Timur — Daybreak. Original sample-accurate 120 BPM stereo score.
Run with Python 3 and NumPy. Time arguments are in seconds except the cue sheet.
"""
import numpy as np, wave, math, os, json
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
R=48000
N=45*R
bpm=120
beat=60/bpm
rng=np.random.default_rng(5283)
tau=np.pi*2
sin=np.sin
exp=np.exp
def track(): return np.zeros((N,2),dtype=np.float32)
keys,drums,bass,effects,sonic=[track() for _ in range(5)]
def hz(m): return 440*2**((m-69)/12)
def at(d): return np.arange(round(d*R))/R
def gate(t,a=.002,r=.032): return np.minimum(1,t/a)*np.minimum(1,(t[-1]-t)/r)
def put(buf,t0,y,gain=1,pan=0):
 start=round(t0*R); stop=min(N,start+len(y))
 if start>=stop:return
 pan=pan*np.pi*.25+np.pi*.25
 buf[start:stop,0]+=y[:stop-start]*gain*np.cos(pan)
 buf[start:stop,1]+=y[:stop-start]*gain*np.sin(pan)
def noise(t,lo,hi):
 n=rng.normal(size=len(t)); f=np.fft.rfftfreq(len(t),1/R)
 y=np.fft.irfft(np.fft.rfft(n)*np.minimum(1,(f/lo)**2)/(1+(f/hi)**5),n=len(t))
 return y/(np.std(y)+1e-8)
def pluck(bus,t0,m,a,d,pan=0,bell=.55):
 t=at(d);x=t*tau*hz(m);fm=bell*exp(-t*13)
 y=(sin(x+fm*sin(2.003*x))+.27*sin(x*2.004+fm*sin(4*x))+.13*sin(x*3.007)*exp(-t*6)+.08*sin(x*.998))
 y*=exp(-4.2*t/d)*gate(t,.003,.06)
 put(bus,t0,y,a,pan)
def chord(t0,notes,d,a):
 t=at(d);e=gate(t,.115,.34)*exp(-t*.58)
 for i,m in enumerate(notes):
  x=hz(m)*t*tau
  for k in [-1,1]:
   v=x*(1+.00196*k)+.04*sin(t*13+i)
   put(keys,t0,(sin(v)+.22*sin(v*2+.6)+.075*sin(v*3))*e,a*(.95-i*.06),k*.59)
def sub(t0,m,d,a):
 t=at(d);x=hz(m)*tau*t+.9*(1-exp(-t*57));e=gate(t,.009,.08)*exp(-t*1.7)
 y=np.tanh((sin(x)+.3*sin(x*2)+.14*sin(x*3)+.065*sin(x*5))*1.5)
 put(bass,t0,e*y,a)
def kick(t0,a):
 t=at(.38);x=tau*(51*t+2.24*(1-exp(-t*45))+.56*(1-exp(-t*219)))
 y=np.tanh(1.36*sin(x)*exp(-t*10.4))+.078*noise(t,2000,6000)*exp(-t*281)
 put(drums,t0,y*gate(t,.001,.044),a)
def hat(t0,a,d,pan):
 t=at(d);y=noise(t,5300,10600)*exp(-t*6/d)*gate(t,.001,.013)
 put(drums,t0,y,a,pan)
def snap(t0,a):
 t=at(.25);n=noise(t,1100,5900)
 y=.34*n*exp(-t*25)*gate(t,.002,.03)+.24*sin(t*tau*191+2*(1-exp(-t*60)))*exp(-t*22)
 for k in [0,.008,.016,.022]:
  y+=.29*n*np.exp(-np.maximum(0,t-k)*245)*(t>k)
 put(drums,t0,y,a,.06)
def tom(t0,m,a):
 t=at(.21);x=tau*hz(m)*t+3*(1-exp(-t*69))
 put(drums,t0,(sin(x)+.24*sin(2.005*x))*exp(-t*25)*gate(t,.003,.02),a,-.3)
# D major, open ninths. The sub carries the root and leaves the lead above 260 Hz.
chords={'B':(35,[54,57,61,62,66]),'G':(31,[55,59,62,66,69]),'D':(38,[54,57,62,64,69]),'A':(33,[52,57,59,61,64]),'E':(40,[55,59,62,66,71]),'F':(30,[54,57,61,64,69])}
form='BGAABGDDGDAABGEBGDAAGD'
for bar,key in enumerate(form):
 t0=2*bar; root,notes=chords[key]
 opening=bar<2; air=bar in [6,7,14,20,21]
 chord(t0,notes,2.28,.026 if air else .022)
 if bar==21: continue
 sub(t0,root,.81 if air else .442,.17 if air else .205)
 if not air:
  for off,m,d,g in [(.752,root,.217,.14),(1.017,root,.32,.206),(1.386,root+12,.216,.12),(1.75,root,.235,.138)]:
   if not opening or off==1.017:sub(t0+off,m,d,g)
  for off in ([0,1] if opening or bar==15 else [0,.5,1,1.5]):
   kick(t0+off,.44 if not opening else .35)
  if not opening:
   for off in [.5,1.5]:snap(t0+off,.19)
   for j in range(8):
    if j%2 or bar>7:hat(t0+j*.25+.004*(j%2),.039 if j%2 else .018,.146 if j%2 else .071,(-1)**(bar+j)*.28)
   if bar in [3,5,9,12,16,18]:
    for j,m in enumerate([57,54,50]):tom(t0+1.625+.125*j,m,.085)
 if not air:
  for j,off in enumerate([.248,.748,1.245,1.626]):
   if opening and j%2:continue
   for i,m in enumerate(notes[1:4]):pluck(keys,t0+off+.007*i,m,.053 if j%2 else .066,.4+.08*i,(i-1)*.28,.32)
 else:
  kick(t0,.255)
  if bar in [7,14]:sub(t0+1,root+12,.56,.095)
# Melodic call and answer. Purposeful gaps at the click and number locks.
phrases={0:[(0,66),(.75,69),(1.52,71)],2:[(0,69),(.375,66),(1,62),(1.75,64)],4:[(.25,66),(.75,69),(1.125,73),(1.5,71)],6:[(0,69),(.75,64),(1.24,61)],8:[(0,59),(.375,62),(.75,66),(1.125,69),(1.50,71)],10:[(0,74),(.75,71),(1.25,69),(1.5,66)],16:[(0,66),(.37,69),(.75,71),(1.5,74)],18:[(.25,69),(.75,66),(1.5,62)],20:[(.25,64),(.75,69),(1,73),(1.75,71)],22:[(0,69),(.75,64)],24:[(.25,66),(.75,69),(1,71),(1.5,73)],26:[(0,74),(.38,71),(1,69),(1.5,66)],28:[(0,64),(.25,66),(.5,67)],32:[(0,71),(.75,74),(1.25,78),(1.5,76)],34:[(0,74),(.38,69),(.75,66),(1.25,69)],36:[(0,64),(.25,66),(.75,69),(1.25,73)],38:[(0,71),(.375,69),(.75,64),(1.25,61)]}
for start,notes in phrases.items():
 for j,(o,m) in enumerate(notes):pluck(keys,start+o,m,.12 if start not in [8,10] else .105,.86,(-1)**j*.16,.61)
# Hand-designed foley. Every anchor is an edit frame and maps to 800 samples.
cues=[]
def cue(f,kind):
 cues.append({'frame':f,'sample':int(f*800),'sound':kind})
 return f/60
def click(f,level=.13,pan=0,hz0=835):
 t0=cue(f,'detent');t=at(.078)
 put(effects,t0,gate(t,.0003,.022)*(sin(t*tau*hz0+1.5*(1-exp(-t*250)))*exp(-t*99)+.34*noise(t,1700,4900)*exp(-t*146)),level,pan)
def rush(f,d,a,lo,hi,pan=0):
 t0=cue(f,'air');t=at(d);env=np.sin(np.pi*t/d)**2.35
 low=noise(t,lo,hi*.38);high=noise(t,hi*.45,hi)
 put(effects,t0,(low*(1-t/d)+high*t/d)*env,a*.7,pan)
def lift(f,d,a,m):
 t=at(d);q=t/d;hz0=hz(m)
 y=sin(tau*hz0*(t+.5*t*q)+.25*sin(t*28))*np.sin(q*np.pi)**1.41
 put(effects,cue(f,'lift'),y,a,.18)
def chime(f,m,g,d=.56,pan=.2):
 pluck(effects,cue(f,'confirmation'),m,g,d,pan,.82)
for i,f in enumerate([13,42,72]):
 pan=[-.48,.48,0][i]
 t=at(.29);env=gate(t,.042,.11)*(.4+.6*np.cos(t*39)**4)
 put(effects,cue(f,'paper'),env*(.033*noise(t,1050,6900)+.045*noise(t,250,1600)),1,pan)
 click(f+12,.135,pan,505+i*130);chime(f+14,[74,78,81][i],.078,.46,pan)
rush(187,.78,.075,118,1920,.2)
for i in range(6):chime(270+i*7,[62,64,66,69,71,74][i],.05,.27,-.05+.10*i)
click(472,.2,.22);click(476,.11,.18,452);lift(480,1.245,.047,57);rush(479,1.19,.045,245,2700)
for i in range(6):
 click(553+i*5,.18,(i-2.5)*.17,440+71*i)
 chime(556+i*5,[62,66,69,71,74,78][i],.066,.43,(i-2.5)*.17)
chime(602,78,.103,1.17);rush(679,.86,.064,240,3700)
for f in [748,2413]:
 for j,(off,m) in enumerate([(0,62),(10,69),(18,76),(32,78)]):
  pluck(sonic,cue(f+off,'solar signature'),m,.165 if j<2 else .128,1.48,.17*(j-1.5),.64)
 click(f+32,.091,.1,1460)
rush(924,.83,.065,141,2433)
for f in [984,1039,1080,1128,1158,1234,1353]:
 chime(f,[74,69,76,78,81,76,69][[984,1039,1080,1128,1158,1234,1353].index(f)],.068,.63)
lift(1080,1.28,.035,50);rush(1335,.84,.05,275,1540)
click(1500,.185,.31);click(1504,.134,.27,468);lift(1502,1.2,.032,62);chime(1590,78,.098,.94)
rush(1691,.71,.047,180,2127)
for i,base in enumerate([1771,1807,1845]):
 for j,dt in enumerate([0,7,12,16,19,22,25,29]):click(base+dt,.119 if j in (0,7) else .061,-.22,622+49*(j%3))
click(1876,.20,-.05,402);chime(1896,74,.116,1.15);chime(1902,81,.073,.66)
rush(1987,.58,.05,190,2800);chime(2017,78,.113,.95)
for i,f in enumerate([2135,2153,2171,2189]):click(f,.12,(i-1.5)*.39,460+95*i)
rush(2346,.85,.055,124,1955);chime(2492,74,.103,1.8)
# Suspended A resolves into a broad D add9 at the end. No hard tail.
for j,m in enumerate([38,50,57,62,66,69,76]):pluck(keys,42+j*.026,m,.143-j*.009,2.82,(j-3)*.12,.31)
sub(42,38,1.95,.185);kick(42,.25)
def space(x,amount):
 y=x.copy()
 for d,g in [(.063,.087),(.107,.083),(.181,.07),(.248,.06),(.374,.115),(.56,.075),(.752,.052)]:
  n=round(d*R);y[n:]+=x[:-n,::-1]*g*amount
 return y
music=space(keys,1.42)+bass+space(drums,.43)
foley=space(effects,.69)+space(sonic,1.64)
tail=np.minimum(1,np.arange(N)[::-1]/(R*.47))[:,None]
master=(music+foley)*tail
def save(name,x):
 with wave.open(name,'wb') as w:
  w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((np.clip(x,-1,1)*32760).astype('<i2').tobytes())
print('BPM',bpm,'quarter note',int(beat*R),'samples. Max',float(abs(master).max()),'cues',len(cues))
save('intermediate/raw.wav',np.tanh(master*1.55)*.92)
save('assets/audio/music.wav',music*tail*.79)
save('assets/audio/effects.wav',foley*tail*.79)
save('intermediate/sting.wav',np.tanh(space(sonic,1.64)[R*12:R*16]*2.03))
json.dump(cues,open('quality-control/cues.json','w'),indent=2)
