"""Frame-accurate portrait finishing. Sample source YUV planes directly in Rec.709."""
import cv2 as cv, numpy as np, av, json,sys,subprocess as sp,os,time
from track_faces import FPS,frames
from transcribe import Path,save
cv.setNumThreads(1)
# Per-camera lock, introductory and closing scale, caption centre. Centre based on the eye/face track,
# biased to keep look room and avoid following every small lean. All ids are source frame indices.
CAMERAS=[
{55896:(1115,1,1,1390),56603:(953,1.015,1.085,1225),57334:(1145,1,1,1380),57452:(986,1.035,1.035,1225),57518:(1115,1,1,1380),57782:(933,1.04,1.085,1225)},
{44296:(713,1,1,1400),44395:(1060,1.02,1.045,1220),44482:(1000,1.03,1.03,1220),44509:(1062,1.05,1.05,1220),44593:(1144,1,1,1370),44828:(1030,1.015,1.07,1215),45153:(737,1,1,1430),45203:(1027,1.055,1.082,1215),45348:(1225,1,1,1385),45553:(1012,1.035,1.035,1215)},
{24105:(1012,1.055,1.055,1210),24169:(1016,1.025,1.09,1220),24602:(1010,1.025,1.055,1235),24808:(1006,1.02,1.02,1220),24852:(1036,1.06,1.06,1220),24920:(1000,1.085,1.085,1215),24970:(1040,1.035,1.035,1220),25015:(962,1.015,1.145,1220),25118:(1013,1.045,1.08,1220),25223:(1060,1.055,1.055,1220),25259:(0,1,1,1220)},
{14128:(1012,1.02,1.045,1215),14206:(1006,1.02,1.02,1220),14239:(1006,1.04,1.065,1210),14404:(1262,1,1,1385),14556:(535,1.285,1.285,1245),14660:(1260,1,1,1380),14825:(1009,1.025,1.095,1220)},
{125874:(981,1.05,1.085,1220),126096:(1250,1,1,1360),126217:(993,1.015,1.08,1215),126828:(1260,1,1,1385),126949:(984,1.06,1.06,1210),127040:(1263,1,1,1370)}]
def ease(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def cropinfo(i,seg,n):
    camera=CAMERAS[i-1]
    start=max(x for x in camera if x<=n)
    a=max(seg['start'],start);b=min([x for x in camera if x>n]+[seg['stop']])
    cx,z0,z1,anchor=camera[start]
    t=(n-a)/max(b-a-1,1)
    if start==25015:t=(n/FPS-836.66)/.29
    if start==14825:t=(n/FPS-496)/6
    if start==126217:t=(n/FPS-4215)/13
    if start==56603:t=(n/FPS-1900)/11
    if start==57518:cx=1140-52*ease((n/FPS-1920)/4.3)
    if start==24602:cx=1040-66*ease((n/FPS-824.3)/2.7)
    if start==25015:cx=1004-77*ease((n/FPS-835.3)/1.6)
    if start==45348:cx=1220+25*ease((n/FPS-1515)/2)
    return start,cx,z0+(z1-z0)*ease(t),anchor
def plane(p):
    return np.frombuffer(p,dtype=np.uint8).reshape(p.height,p.line_size)[:,:p.width]
def warp(src,q,cx,cy,w,h,z):
    # Inverse map about the centre at subpixel resolution. q=1 for luma, 2 for chroma.
    ratio=1080/(1920*z)
    m=np.array([[ratio,0,(cx-w*ratio/2)/q+.5*ratio-.5],[0,ratio,(cy-h*ratio/2)/q+.5*ratio-.5]],dtype=np.float64)
    return cv.warpAffine(src,m,(w//q,h//q),flags=cv.INTER_CUBIC|cv.WARP_INVERSE_MAP,borderMode=cv.BORDER_REPLICATE)
def portrait(frame,cam):
    start,cx,z,y=cam
    assert frame.format.name=='yuv420p'
    out=[]
    for k,p in enumerate(frame.planes):
        q=1 if k==0 else 2;src=plane(p)
        if start==25259:
            # The same wide-shot frame supplies both the laugh and the reaction.
            b=np.vstack([warp(src,q,1424,403,1080,960,.838),warp(src,q,554,403,1080,960,.838)])
        else:
            ty=(1-1/z)*(169 if start==14556 else 90)
            b=warp(src,q,cx,ty+540/z,1080,1920,z)
        out.append(b)
    return out
class Typeset:
    def __init__(self,i):
        self.i=i;self.states={int(k):v for k,v in json.load(open(f'compositions/video_{i:02}/states.json'))['states'].items()}
        self.index=-1
    def over(self,planes,f,anchor):
        key=self.states.get(f) if f in self.states else self.index
        if key is None:self.index=None;return
        if self.index!=key:
            self.index=key
            data=cv.imread(f'cache/captions{self.i}/{key}.png',cv.IMREAD_UNCHANGED)
            assert data is not None and data.shape[2]==4
            ys,xs=np.where(data[:,:,3]>0)
            self.x=xs.min()//2*2;self.y=ys.min()//2*2
            data=data[self.y:(ys.max()+2)//2*2,self.x:(xs.max()+2)//2*2]
            b,g,r,a=[v.astype(np.float32) for v in cv.split(data)]
            a/=255
            lum=.2126*r+.7152*g+.0722*b
            self.layers=[]
            for k,val in enumerate((16+lum*219/255,128+(b-lum)*(112/255/.9278),128+(r-lum)*(112/255/.7874))):
                premul=a*val;mask=1-a
                if k:
                    premul=cv.resize(premul,None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)
                    mask=cv.resize(mask,None,fx=.5,fy=.5,interpolation=cv.INTER_AREA)
                self.layers.append((premul,mask))
        for k,(base,(rgb,mask)) in enumerate(zip(planes,self.layers)):
            q=1 if k==0 else 2;left=(52+self.x)//q;top=(anchor//2*2-240+self.y)//q
            region=base[top:top+mask.shape[0],left:left+mask.shape[1]]
            region[:]=cv.convertScaleAbs(cv.multiply(region,mask,dtype=cv.CV_32F)+rgb)
def bgr(planes):
    frame=av.VideoFrame.from_ndarray(np.concatenate([x.ravel() for x in planes]).reshape(2880,1080),format='yuv420p')
    return frame.reformat(format='bgr24',src_colorspace='ITU709').to_ndarray()
def emit(c,mode):
    i=c['number'];name=c['stem'];target=Path('output/videos')/(name+'.mp4')
    tmp=Path('cache')/(name+'.working.mp4')
    composer=Typeset(i);clock=time.time();written=0;log=[];tiles=[];lastshot=None
    sample=mode=='sample'
    pts=set([0,15,60,c['frames']-1,c['frames']-15,c['frames']-60])
    for cue in json.load(open(f'compositions/video_{i:02}/cues.json')):
        pts.add((cue['start']+cue['end'])//2)
        if cue['highlight']:pts.add(cue['highlight']+5)
    if not sample:
        cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-r','30000/1001','-i','pipe:0','-i',f'cache/mix{i}.wav','-map','0:v','-map','1:a','-c:v','libx264','-profile:v','high','-pix_fmt','yuv420p','-preset','medium','-crf','17','-threads','4','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart','-metadata','title='+c['title'],'-metadata','comment=Source: '+c['source'],str(tmp)]
        proc=sp.Popen(cmd,stdin=sp.PIPE)
    for s in c['segments']:
        for n,frame in frames(s['start'],s['stop']):
            idx=n-s['start']+s['at'];assert idx==written,(idx,written)
            written+=1;cam=cropinfo(i,s,n)
            if cam[0]!=lastshot:
                lastshot=cam[0]
                log.append(dict(frame=idx,source=n,camera=cam[0],centre=cam[1],zoom=cam[2],caption_y=cam[3]))
                pts.add(idx);pts.add(idx+6)
            if sample and idx not in pts:
                if idx in composer.states:composer.index=-1
                continue
            if sample:
                latest=max(v for v in composer.states if v<=idx)
                composer.states[idx]=composer.states[latest]
            yuv=portrait(frame,cam)
            composer.over(yuv,idx,cam[-1])
            if sample:
                pic=bgr(yuv);mini=cv.resize(pic,(180,320),interpolation=cv.INTER_AREA)
                cv.putText(mini,str(idx),(2,310),0,.46,(0,220,255),1,cv.LINE_AA);tiles.append(mini)
                if idx in [0,15,60]:cv.imwrite(f'previews/sample{i}-{idx}.jpg',pic,[cv.IMWRITE_JPEG_QUALITY,96])
            else:
                for p in yuv:proc.stdin.write(p.data)
                if idx%300==0:print(i,idx,round(time.time()-clock,1),flush=True)
    assert written==c['frames'],written
    save(f'compositions/video_{i:02}/camera.json',log)
    if sample:
        while len(tiles)%7:tiles.append(np.zeros_like(tiles[0]))
        cv.imwrite(f'previews/style{i}.jpg',np.vstack([np.hstack(tiles[j:j+7]) for j in range(0,len(tiles),7)]),[cv.IMWRITE_JPEG_QUALITY,94])
    else:
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('encode failed')
        from colour import tag
        tag(tmp)
        tmp.replace(target)
    print(mode,i,written,time.time()-clock,flush=True)
if __name__=='__main__':
 for clip in json.load(open('analysis/selected_clips.json')):
    if not [v for v in sys.argv[1:] if v.isdigit()] or str(clip['number']) in sys.argv[1:]:emit(clip,'sample' if '--sample' in sys.argv else 'final')
