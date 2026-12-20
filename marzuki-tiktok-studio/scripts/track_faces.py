"""Report cuts and per-shot face tracks, and save ungraded inspection proxies."""
import cv2 as cv, numpy as np, av, os, json, sys
from pathlib import Path
from transcribe import save
cv.setNumThreads(1)
FPS=30000/1001
WINDOWS=[(1864,1939),(1478,1523),(802,846),(471,517),(4200,4254)]
SRC='source/livestream/livestream.mkv'
def frames(start,end):
    with av.open(SRC) as inp:
        st=inp.streams.video[0];st.cctx.thread_count=2
        inp.seek(max(0,int((start/FPS-.2)*1e6)),any_frame=False)
        for f in inp.decode(st):
            n=round(f.time*FPS)
            if n<start:continue
            if n>=end:break
            yield n,f
def analyse():
    detector=cv.FaceDetectorYN.create('cache/tools/yunet-26.onnx','',(640,360),.57)
    for idx,(a,b) in enumerate(WINDOWS,1):
        path=Path(f'analysis/track{idx}.json')
        if path.exists():continue
        data=[];diffs=[];prev=None;last=None
        for n,f in frames(round(a*FPS),round(b*FPS)):
            small=f.reformat(width=160,height=90,format='gray',interpolation='FAST_BILINEAR').to_ndarray()
            d=0 if prev is None else np.mean(cv.absdiff(prev,small))
            prev=small
            diffs.append([n,round(float(d),2)])
            if d>15 or n%9==0 or not data:
                im=f.reformat(width=640,height=360,format='bgr24').to_ndarray()
                _,boxes=detector.detect(im)
                faces=[] if boxes is None else [np.rint(box[:14]*3).astype(int).tolist()+[round(float(box[-1]),3)] for box in boxes]
                data.append(dict(frame=n,faces=faces))
        cuts=[x[0] for x in diffs if x[1]>18]
        save(path,dict(shots=[diffs[0][0]]+cuts,stop=diffs[-1][0]+1,tracks=data,differences=sorted(diffs,key=lambda x:-x[1])[:25]))
        print(idx,cuts,flush=True)
def summarize():
    for idx in range(1,6):
        p=Path(f'analysis/track{idx}.json')
        if not p.exists():continue
        o=json.loads(p.read_text());print(idx, 'top differences',o['differences'][:10])
        points=o['shots']+[o['stop']]
        for a,b in zip(points,points[1:]):
            boxes=[t['faces'][0] for t in o['tracks'] if a<=t['frame']<b and t['faces']]
            if not boxes:print('no faces',a,b);continue
            v=np.array(boxes)
            x=v[:,0]+v[:,2]*.5
            print(a,b,round(a/FPS,3),round(b/FPS,3),'face cx',np.round([min(x),np.median(x),max(x)]).astype(int),'xywh',np.median(v[:,:4],axis=0).astype(int),'eyes',np.median(v[:,4:8],axis=0).astype(int),len(v))
if __name__=='__main__':
    if '--report' not in sys.argv:analyse()
    summarize()
