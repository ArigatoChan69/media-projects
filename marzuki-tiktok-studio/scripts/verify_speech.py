"""Second ASR pass on selects. Save raw hypotheses separately from edited dialogue."""
import wave,numpy as np
from transcribe import save,Path
from faster_whisper import WhisperModel
model=WhisperModel('turbo',device='cpu',compute_type='int8',cpu_threads=4)
with wave.open('cache/dialogue.wav') as w:
 for i,(a,b) in enumerate([(1890,1939),(1479,1523),(803,846),(471,516),(4200,4254)],1):
    dst=Path(f'analysis/turbo{i}.json')
    if dst.exists():continue
    w.setpos(a*16000)
    x=np.frombuffer(w.readframes((b-a)*16000),dtype='<i2').astype('float32')/32768
    seg,_=model.transcribe(x,language='ms',beam_size=5,word_timestamps=True,condition_on_previous_text=False,initial_prompt="Anwar Ibrahim, Datuk Seri, Wan Azizah, Sungai Buloh. Malaysia.",no_repeat_ngram_size=4)
    data=[dict(t=round(a+v.start,3),end=round(a+v.end,3),text=v.word.strip(),p=round(v.probability,3)) for s in seg for v in s.words]
    save(dst,data)
    print(i,' '.join(v['text'] for v in data),flush=True)
