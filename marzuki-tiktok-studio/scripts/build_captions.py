"""Map hand-edited, source-timed phrases to the final frame playlist and SRT."""
from transcribe import stamp,save,Path,json
from track_faces import FPS
import re
stops={1904.58:1906.06,1912.08:1912.88,1921.13:1923.35,1492.91:1494.13,1511.32:1513.51,1517.01:1518.70,841.00:842.10,840.56:842.10,476.00:478.62,481.94:484.08,484.57:486.07,4204.17:4207.56,4213.98:4217.04,4217.52:4220.07,4232.65:4234.67}
def build():
 groups={}
 for line in Path('scripts/dialogue.txt').read_text().splitlines():
    if not line or line.startswith('#'):continue
    if line.startswith('@'):g=groups[int(line[1:])]=[];continue
    start,text=line.split(' ',1);highlight=None
    if '*' in text:text,highlight=text.rsplit(' ',1);highlight=float(highlight)
    g.append((float(start),text,highlight))
 for c in json.load(open('analysis/selected_clips.json')):
    i=c['number']; cues=[];srt='';rows=groups[i]
    for j,(t,txt,em) in enumerate(rows):
        block=next(s for s in c['segments'] if s['start']/FPS-.02<=t<s['stop']/FPS)
        def mapping(x):return max(block['at'],min(block['at']+block['stop']-block['start'],round(x*FPS)-block['start']+block['at']))
        start=0 if j==0 else mapping(t)
        end=mapping(stops.get(t,rows[j+1][0] if j+1<len(rows) else 1e7))
        if j+1<len(rows) and rows[j+1][0]>block['stop']/FPS:end=block['at']+block['stop']-block['start']
        assert end>start and (not cues or start>=cues[-1]['end']), (start,end,txt)
        clean=txt.replace('*','').replace('/','\n')
        if em is not None:assert start<=mapping(em)<end
        cues.append(dict(start=start,end=end,source_sec=t,content=txt,highlight=mapping(em) if em else None))
        srt+=f'{j+1}\n{stamp(start/FPS)} --> {stamp(end/FPS)}\n{clean}\n\n'
    folder=Path(f'compositions/video_{i:02}')
    save(folder/'cues.json',cues)
    Path('output/subtitles/'+c['stem']+'.srt').write_text(srt)
    print(i,len(cues),'shortest',sorted([(v['end']-v['start'],v['content']) for v in cues])[:3])
if __name__=='__main__':build()
