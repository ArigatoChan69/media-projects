import json,numpy as n,soundfile as sf,subprocess,textwrap
R=48000;N=90*R
rng=n.random.default_rng(724)
music=n.zeros((N,2));vox=n.zeros(N);fx=music.copy();duck=n.ones(N)
def tc(t):
 m=round(t*1000);return f'00:{m//60000:02}:{m//1000%60:02},{m%1000:03}'
lines=json.load(open('data/cues.json'))
srt=open('output/Intel_vs_AMD_Captions.srt','w');script=open('output/Intel_vs_AMD_Narration.txt','w')
for i,(a,b,s) in enumerate(lines):
 if i==3:a=10.08;b=14.06
 if i==2:b=10
 p=f'audio/vo{i:02}.wav';tempo=max(.91,sf.info(p).duration/(b-a-.05))
 x=n.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',p,'-af',f'highpass=f=72,atempo={tempo},acompressor=threshold=0.065:ratio=2.6:attack=9:release=95','-ar','48000','-f','f32le','-']),n.float32)
 d=len(x)/R;start=int(a*R);vox[start:start+len(x)]=x*.131/n.std(x)
 k=n.arange(max(0,start-12000),min(N,start+len(x)+24000));duck[k]=n.minimum(duck[k],1-.52*n.clip(n.minimum((k-start+12000)/9600,(start+len(x)+24000-k)/21600),0,1))
 print(i+1,tc(a)+' --> '+tc(a+d),textwrap.fill(s,width=44),'',sep='\n',file=srt);print(s,file=script)
def t(d):return n.arange(int(R*d))/R
def put(a,z,pan=0,bus=music):
 i=round(R*a);z=z[:N-i];bus[i:i+len(z)]+=z[:,None]*n.sqrt([1-pan,1+pan])
def sn(f,x):return n.sin(2*n.pi*f*x)
def hz(m):return 440*2**((m-69)/12)
def bell(a,m,v=.05,pan=0,metal=False):
 x=t(1.9);f=hz(m);y=(sn(f,x)+.36*sn(f*2.003,x)*n.exp(-5*x)+.21*sn(f*(4.13 if metal else 3),x)*n.exp(-8*x))*(1-n.exp(-x*420))*n.exp(-3.4*x)
 for j in range(3):put(a+j*.398,y*v*.24**j,pan*(-1)**j,fx if metal else music)
beat=60/108
chords=[(38,[53,57,60,64]),(34,[53,57,60,62]),(41,[53,55,57,60]),(36,[52,55,60,62]),(38,[53,57,62,64]),(34,[50,53,57,65]),(31,[50,53,57,60]),(36,[52,55,59,62])]
for bar in range(21):
 a=bar*8*beat;m,ch=chords[bar%8]
 if bar==20:m,ch=38,[50,57,62,65,76]
 x=t(6.7)
 for j,h in enumerate(ch):
  f=hz(h)
  y=(sn(f,x)+.56*sn(f*1.0021,x)+.32*sn(2*f,x)+.16*sn(3.004*f,x))*n.minimum(n.clip(x/.85,0,1),n.clip((6.65-x)/2.4,0,1))
  put(a+j*.052,y*.021,(-1)**j*.56)
 for b in range(16):
  z=a+b*beat/2
  if z>88.5:continue
  hot=49<z<62;quiet=71<z<81
  if b in [0,8,11,14] and not quiet:
   f=hz(m);x=t(1.95 if b==0 else .69)
   put(z,(sn(f,x)+.28*sn(2*f,x)+.19*sn(3*f,x))*.12*n.exp(-x*1.9)*n.clip(x*36,0,1)*n.clip((x[-1]-x)*18,0,1))
  if b in ([0,4,7,8,12,14] if hot else [0,6,8,12]) and z>5 and not quiet:
   x=t(.45);put(z,.132*n.sin(6.283*(49*x+1.8*(1-n.exp(-39*x))))*n.exp(-11*x))
  if (b%4==2 or hot) and 14<z<70:
   x=t(.16);noise=rng.normal(size=len(x));put(z,.015*n.diff(noise,prepend=0)*n.exp(-x*42),.46*(-1)**(b//2))
  if b in ([0,3,6,9,11,14] if 24<z<70 else [3,10]) and z>6:
   bell(z,ch[[1,3,2,0,2,3,1,2][(b+bar)%8]]+12,.029 if not quiet else .017,.52*(-1)**b)
for a in [3,6,14,25,37,49,62,71,81,87]:
 x=t(2.8);put(a,.174*n.sin(6.28*(40*x+2.2*(1-n.exp(-18*x))))*n.exp(-2.75*x),0,fx)
 x=t(1.25);noise=n.interp(x,n.arange(0,1.26,.00055),rng.normal(size=2291)[:len(n.arange(0,1.26,.00055))]);put(a-.82,noise*.026*n.sin(n.pi*x/1.25)**4,-.32,fx)
for a in [1.44,7.3,7.48,9.42,15,15.45,18.6,21,26,30.86,35,38.8,40.5,42,43.2,44.4,51,56.6,63.5,74,74.3,74.6,74.9,78,82,82.18,85.96,87.33]:
 bell(a,81 if a%1<.5 else 86,.028,.28,True);x=t(.064);put(a,rng.normal(size=len(x))*.046*n.exp(-136*x),0,fx)
for j in [0,1]:
 x=t(.25);put(.19+j*.13,.034*sn(780,x)*n.sin(n.pi*x/.25)**2,j*1.7-.85,fx)
for d,g in [(.158,.118),(.31,.06)]:music[int(d*R):]+=g*music[:-int(d*R),::-1]
y=music*duck[:,None]+fx+vox[:,None];y*=n.clip((90-n.arange(N)/R)/.88,0,1)[:,None];sf.write('audio/mix.wav',n.tanh(y),R,subtype='PCM_24')
