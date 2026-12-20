from transcribe import save
import wave,numpy as np
from faster_whisper import WhisperModel
model=WhisperModel('turbo',device='cpu',compute_type='int8',cpu_threads=4)
results={}
with wave.open('cache/dialogue.wav') as w:
 for a,b in [(470,486),(486,502),(495,513.31),(1865.1,1876.1),(1898.64,1912.9),(1913.45,1926),(1926.27,1937.34),(1487.8,1503.33),(1503.64,1519.1),(831.52,842.25),(4235.8,4252.46),(4204.16,4214)]:
    w.setpos(round(a*16000));x=np.frombuffer(w.readframes(round((b-a)*16000)),dtype='<i2').astype('float32')/32768
    seg,_=model.transcribe(x,language='ms',beam_size=4,word_timestamps=True,temperature=0,condition_on_previous_text=False,no_repeat_ngram_size=3)
    data=[dict(t=round(a+v.start,3),end=round(a+v.end,3),text=v.word.strip(),p=round(v.probability,3)) for s in seg for v in s.words]
    results[str(a)]=data
    print(a,' '.join(v['text'] for v in data),flush=True)
save('analysis/speech_spots.json',results)
