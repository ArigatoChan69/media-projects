import cv2 as cv,numpy as np,os, json
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
cv.setNumThreads(1)
def sheet(file,times,w,cols,out):
 cap=cv.VideoCapture(file,cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
 frames=[]
 for t in times:
    cap.set(cv.CAP_PROP_POS_MSEC,t*1000)
    ok,frame=cap.read()
    if not ok:continue
    h=round(w*frame.shape[0]/frame.shape[1]);frame=cv.resize(frame,(w,h),interpolation=cv.INTER_AREA)
    cv.rectangle(frame,(0,0),(68,17),(0,0,0),-1)
    cv.putText(frame,str(t),(1,13),cv.FONT_HERSHEY_SIMPLEX,.43,(255,255,255),1,cv.LINE_AA)
    frames.append(frame)
 while len(frames)%cols:frames.append(np.zeros_like(frame))
 cv.imwrite('previews/'+out+'.jpg',np.vstack([np.hstack(frames[i:i+cols]) for i in range(0,len(frames),cols)]),[cv.IMWRITE_JPEG_QUALITY,92])
 cap.release()
if __name__=='__main__':
 moments=[(1886,1938),(1476,1528),(800,848),(468,520),(4196,4248)]
 for n,(a,b) in enumerate(moments,1):
    sheet('source/livestream/livestream.mkv',range(a,b,4),352,4,'survey'+str(n))
 sheet('source/reference/workflow.mkv',[1,8,24,49,100,200,264,424,535,640,731,804,893,946,979,1012,1048,1090,1119,1142],320,4,'workflow')
