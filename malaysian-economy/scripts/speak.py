import torch,numpy as np,json,re
torch.jit.script=lambda f:f
from transformers import VitsModel,AutoTokenizer
from scipy.io.wavfile import write
torch.set_num_threads(3)
m=VitsModel.from_pretrained('models/zlm').eval()
tok=AutoTokenizer.from_pretrained('models/zlm')
m.noise_scale_duration=.21
m.noise_scale=.48
m.speaking_rate=0.94
def hook(mod,args,out):
 global dur
 dur=torch.exp(out).div(m.speaking_rate).ceil().flatten().numpy()*256
m.duration_predictor.register_forward_hook(hook)
with torch.no_grad():
 for i,l in enumerate(open('narration/lines.txt')):
  if __import__('os').getenv('ONLY') and str(i) not in __import__('os').getenv('ONLY').split(','):continue
  m.speaking_rate=.94 if i in [3,4,5,7,8,9,12] else 1.03; m.noise_scale_duration=.21 if m.speaking_rate==.94 else .38
  torch.manual_seed((812 if i in [2,4,6,11,25] else 630 if i in [7,8,9,12] else 407 if i in [3,4,5] else 110)+i)
  s=re.sub('[.,?]','',l.strip().lower().replace('v','f').replace('|',' ').replace('mykad','mai kad').replace('-',' '))
  ids=tok(s,return_tensors='pt')
  y=m(**ids).waveform[0].numpy()
  print(i,len(y)/16000,len(dur),len(s)*2+1,dur.sum(),len(y),flush=True)
  np.savez(f'narration/{i}',y=y,dur=dur)
