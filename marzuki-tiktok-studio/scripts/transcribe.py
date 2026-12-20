"""Convert YouTube JSON3 to timed transcript and independently decode audio locally."""
import json, os, sys, subprocess, time
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
os.environ['HF_HOME']=str(Path('cache/huggingface').resolve())
def stamp(t):
    s,ms=divmod(round(t*1000),1000)
    return f'{s//3600:02}:{s//60%60:02}:{s%60:02},{ms:03}'
def save(p,data):
    p=Path(p)
    tmp=p.with_suffix('.temp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2))
    tmp.replace(p)
def youtube():
    events=json.load(open('source/livestream/livestream.ms.json3'))['events']
    phrases=[]; words=[]
    for e in events:
        segs=[s for s in e.get('segs',[]) if s['utf8'].strip()]
        if not segs:continue
        start=e['tStartMs']/1000
        pts=[(e['tStartMs']+s.get('tOffsetMs',0))/1000 for s in segs]
        for i,s in enumerate(segs):
            words.append(dict(start=pts[i],text=s['utf8'].strip()))
        phrases.append(dict(start=start,text=''.join(s['utf8'] for s in segs).strip(),last=pts[-1]))
    for i,w in enumerate(words):
        w['end']=round(min(w['start']+0.75,words[i+1]['start'] if i+1<len(words) else 4586),3)
    for i,p in enumerate(phrases):
        p['end']=round(min(p.pop('last')+0.75,phrases[i+1]['start'] if i+1<len(phrases) else 4586),3)
    save('analysis/full_transcript.json',phrases); save('analysis/word_timestamps.json',words)
    Path('analysis/full_transcript.srt').write_text(''.join(f"{i+1}\n{stamp(p['start'])} --> {stamp(p['end'])}\n{p['text']}\n\n" for i,p in enumerate(phrases)))
    Path('analysis/full_transcript.txt').write_text(''.join(f"[{stamp(p['start'])[:8]}] {p['text']}\n" for p in phrases))
    with open('cache/minutes.txt','w') as out:
        for m in range(77):print(m,' '.join(p['text'] for p in phrases if int(p['start'])//60==m),file=out)
def independent():
    import numpy as np, wave
    from faster_whisper import WhisperModel,BatchedInferencePipeline
    wav='cache/dialogue.wav'
    if not Path(wav).exists(): subprocess.run(['ffmpeg','-loglevel','error','-i','source/livestream/livestream.mkv','-ac','1','-ar','16000',wav],check=True)
    model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4)
    pipe=BatchedInferencePipeline(model=model)
    allsegs=[]
    with wave.open(wav) as w:
        for off in range(0,int(w.getnframes()/16000)+1,300):
            out=Path(f'cache/small-{off:04}.json')
            if not out.exists():
                w.setpos(off*16000)
                a=np.frombuffer(w.readframes(300*16000),dtype='<i2').astype('float32')/32768
                segs,_=pipe.transcribe(a,language='ms',beam_size=1,batch_size=3,no_repeat_ngram_size=4,word_timestamps=True,vad_filter=True,initial_prompt='Sembang Ohh Yeahh. Anwar Ibrahim, Wan Azizah, Nurul Izzah. Malaysia.')
                save(out,[dict(start=round(s.start+off,3),end=round(s.end+off,3),text=s.text,words=[dict(start=round(v.start+off,3),end=round(v.end+off,3),text=v.word,p=round(v.probability,3)) for v in s.words]) for s in segs])
            allsegs+=json.loads(out.read_text())
            print(time.strftime('%H:%M:%S'),off,len(allsegs),flush=True)
    save('analysis/whisper_small.json',allsegs)
if __name__=='__main__':
    youtube()
    if '--text-only' not in sys.argv: independent()
