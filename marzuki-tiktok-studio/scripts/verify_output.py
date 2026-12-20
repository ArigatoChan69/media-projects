"""Independent short-window checks on the actual AAC track. ASR results are review aids."""
from transcribe import save,json,Path
from faster_whisper import WhisperModel
import subprocess as sp,numpy as np
model=WhisperModel('turbo',device='cpu',compute_type='int8',cpu_threads=4)
result=[]
for c in json.load(open('analysis/selected_clips.json')):
    i=c['number'];path=Path('output/videos')/(c['stem']+'.mp4')
    x=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(path),'-vn','-ar','16000','-ac','1','-f','f32le','-']),dtype='<f4')
    for l,r in {1:[(0,16.7),(16.7,42)],2:[(0,22.7),(22.7,42)],3:[(0,19.5),(19.5,41)],4:[(0,22.6),(22.6,42)],5:[(0,16.3),(16.3,42)]}[i]:
        segs,_=model.transcribe(x[round(16000*l):round(16000*r)],language='ms',beam_size=4,no_repeat_ngram_size=4,temperature=0,condition_on_previous_text=False)
        text=' '.join(s.text.strip() for s in segs)
        result.append(dict(clip=i,start=l,end=min(r,c['duration_seconds']),raw_asr=text))
        print(i,l,text,flush=True)
save('analysis/encoded_speech_check.json',result)
