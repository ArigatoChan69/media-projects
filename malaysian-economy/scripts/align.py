import numpy as np,json,re
from scipy.io.wavfile import write
A=[];C=[];L=[];t=.15
for i,l in enumerate(open('narration/lines.txt')):
 d=np.load(f'narration/{i}.npz');y=d['y'];p=np.cumsum(d['dur'])/16000
 ids=np.where(abs(y)>.012)[0];a=max(0,ids[0]-1024);b=min(len(y),ids[-1]+1600)
 y=y[a:b];y=y/np.max(abs(y))*.83
 y[:320]*=np.linspace(0,1,320);y[-320:]*=np.linspace(1,0,320)
 A.append((t,y));j=0;L.append(t)
 for g in l.strip().split('|'):
  words=[]
  for w in g.split():
   s=re.sub('[.,?]','',w.lower().replace('mykad','mai kad'))
   words.append([w,float(max(t,t+p[2*j]-a/16000))]);j+=len(s)+1
  C.append(dict(words=words,start=words[0][1],end=float(min(t+len(y)/16000,t+p[2*j-2]-a/16000))))
 assert 2*j-1==len(p)
 t+=len(y)/16000+.19
print(t)
rate=(t+.63)/110
v=np.zeros(round((t+.63)*16000))
for off,y in A:v[round(off*16000):round(off*16000)+len(y)]=y
write('narration/raw.wav',16000,(v*32000).astype('int16'))
def stamp(t):
 n=round(t*1000);return f'00:{n//60000:02}:{n//1000%60:02},{n%1000:03}'
with open('exports/Malaysian_Economy_Subtitles.srt','w') as out:
 for k,c in enumerate(C):
  c['start']/=rate;c['end']=min(c['end']+.12,C[k+1]['start'] if k+1<len(C) else 200)/rate
  for w in c['words']:w[1]/=rate
  s=' '.join(w[0] for w in c['words'])
  print(k,round(c['start'],2),s)
  print(k+1,stamp(c['start'])+' --> '+stamp(c['end']),s,'',sep='\n',file=out)
json.dump(C,open('timeline/words.json','w'));open('timeline/rate','w').write(str(rate))
