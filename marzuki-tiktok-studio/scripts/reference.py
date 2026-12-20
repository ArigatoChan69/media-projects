"""Detect high-change boundaries and soundtrack transients for manual comparison."""
import cv2 as cv,numpy as np,subprocess as sp,json
from transcribe import save
from pathlib import Path
cv.setNumThreads(1)
path='source/reference/short.mkv'
v=cv.VideoCapture(path,cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
pr=None; dif=[]; samples=[];k=0
while True:
    ok,im=v.read()
    if not ok:break
    im=cv.resize(im,(144,256),interpolation=cv.INTER_LINEAR)
    if any(lo<=k<lo+16 for lo in (32,76,310,477,1830,1878,1904,1948)) and k%2==0:
        f=im.copy();cv.putText(f,str(k),(1,17),0,.48,(0,0,255),2,cv.LINE_AA);samples.append(f)
    if pr is not None:
        diff=cv.absdiff(pr,im)
        dif.append([k,round(diff.mean(),3),round(diff[:108].mean(),3),round(diff[146:].mean(),3)])
    k+=1;pr=im
cv.imwrite('previews/reference-dense.jpg',np.vstack([np.hstack(samples[i:i+8]) for i in range(0,len(samples),8)]))
x= np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','24000','-f','f32le','-']),dtype=np.float32)
blocks=x[:len(x)//480*480].reshape(-1,480)
amp=np.sqrt(np.mean(blocks**2,axis=1))
spec=np.abs(np.fft.rfft(blocks*np.hanning(480),axis=1))
flux=np.maximum(np.diff(spec,axis=0),0).sum(axis=1)
events=[]
for i in np.argsort(flux)[::-1]:
    if all(abs(i-j)>10 for j in events):events.append(int(i))
    if len(events)==25:break
cuts=[]
for i,d,u,l in dif:
    if (d>23 or max(u,l)>44) and (not cuts or i-cuts[-1]>9):cuts.append(i)
save('analysis/reference_measurements.json',dict(frames=k,layout_change_frames=cuts,mean_interval_s=round(k/60/(len(cuts)+1),3),strongest_onsets_s=sorted([round((i+1)*.02,2) for i in events]),audio_20ms_dbfs_percentiles_5_50_95=(20*np.log10(np.percentile(amp,[5,50,95]))).round(1).tolist(),sharpest_changes=sorted(dif,key=lambda x:-x[1])[:60]))
