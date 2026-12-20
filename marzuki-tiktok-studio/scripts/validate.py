"""Check actual MP4 bitstreams, decoded pictures, waveform alignment, cue layout and audio."""
import av,cv2 as cv,numpy as np, subprocess as sp, hashlib,re,wave,sys, json
from scipy.signal import correlate,correlation_lags
from transcribe import save,Path,stamp
from track_faces import FPS
from colour import tag
cv.setNumThreads(1)
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
def audio_check(path,c):
    cmd=['ffmpeg','-hide_banner','-xerror','-nostats','-threads','2','-i',str(path),'-vn','-af','loudnorm=I=-14:TP=-1:LRA=9:print_format=json','-f','null','-']
    out=sp.run(cmd,check=True,text=True,capture_output=True)
    v=json.loads(re.search(r'\{\s*"input_i".*?\}',out.stderr,re.S)[0])
    a=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-xerror','-i',str(path),'-vn','-f','f32le','-ar','16000','-ac','1','-']),dtype='<f4')
    timing=[]
    with wave.open('cache/dialogue.wav') as w:
        for seg in c['segments']:
            dur=(seg['stop']-seg['start'])/FPS
            for offset in sorted(set([.15,*np.arange(2,dur-1.16,5),max(.15,dur-1.33)])):
                ss=round((seg['start']/FPS+offset)*16000);t=round((seg['at']/FPS+offset)*16000)
                w.setpos(ss);orig=np.frombuffer(w.readframes(16000),dtype=np.int16).astype(np.float32)/32768;final=a[t:t+16000]
                cc=correlate(final,orig,mode='full',method='fft')/(np.linalg.norm(final)*np.linalg.norm(orig)+1e-9)
                n=np.argmax(cc);timing.append(dict(at=round(t/16000,3),lag_ms=round(float((n-15999)/16),3),coefficient=round(float(cc[n]),4)))
    return dict(integrated_lufs=float(v['input_i']),true_peak_dbtp=float(v['input_tp']),range_lu=float(v['input_lra']),source_correlations=timing,largest_lag_ms=max(abs(x['lag_ms']) for x in timing))
def savegrid(fname,tiles,columns):
    while len(tiles)%columns:tiles.append(np.zeros_like(tiles[0]))
    cv.imwrite(fname,np.vstack([np.hstack(tiles[j:j+columns]) for j in range(0,len(tiles),columns)]),[cv.IMWRITE_JPEG_QUALITY,94])
def decoded_check(path,c,cues,cuts):
    i=c['number'];count=c['frames']
    samples=set([0,1,7,15,30,60,count-61,count-46,count-31,count-16,count-2,count-1,*range(0,count,60)])
    for z in cuts:samples.update([z['frame']-1,z['frame'],z['frame']+4])
    for z in cues:
        samples.update([z['start']+1,z['start']+5])
        if z['highlight'] is not None:samples.update([z['highlight'],z['highlight']+5])
    targets={1:[(64,81),(770,805),(648,675)],2:[(755,772),(825,857)],3:[(833,853),(977,1003),(1087,1112)],4:[(853,879),(23,55)],5:[(34,94),(1009,1037)]}
    covers={v for l,r in targets[i] for v in range(l,r,4)}
    pics=[];opts=[];black=[];run=0;longest=0;prev=None;actual=0;err=0
    with av.open(str(path)) as container:
        st=container.streams.video[0];st.cctx.thread_count=2
        for n,f in enumerate(container.decode(st)):
            assert not f.is_corrupt
            err=max(err,abs(f.time-n/FPS));actual+=1
            y=np.frombuffer(f.planes[0],dtype=np.uint8).reshape(f.height,-1)[::12,:1080:9].copy()
            if float(np.mean(y<32))>.982:black.append(n)
            if prev is not None and cv.absdiff(y,prev).mean()<.18:run+=1
            else:run=0
            longest=max(longest,run);prev=y
            if n not in samples and n not in covers:continue
            for where,w,h in [(pics,99,176)]*(n in samples)+[(opts,162,288)]*(n in covers):
                m=f.reformat(width=w,height=h,format='bgr24',src_colorspace='ITU709',interpolation='BILINEAR').to_ndarray()
                cv.rectangle(m,(0,h-16),(43,h),(0,0,0),-1);cv.putText(m,str(n),(1,h-3),0,.39,(255,225,145),1,cv.LINE_AA);where.append(m)
    savegrid(f'previews/qc{i}.jpg',pics,11);savegrid(f'previews/cover_options{i}.jpg',opts,6)
    return dict(decoded_frames=actual,max_pts_error_ms=round(err*1000,4),black_frames=black,max_static_frame_run=longest,sampled_frames=sorted(s for s in samples if 0<=s<count))
def subtitles(c,cues,cuts):
    i=c['number']; srt=Path('output/subtitles/'+c['stem']+'.srt').read_text().strip().split('\n\n')
    assert len(cues)==len(srt)
    for j,(row,s) in enumerate(zip(cues,srt)):
        start,end=row['start'],row['end']
        assert 0<=start<end<=c['frames'] and (not j or cues[j-1]['end']<=start)
        assert s.splitlines()[1]==f'{stamp(start/FPS)} --> {stamp(end/FPS)}'
        assert '\n'.join(s.splitlines()[2:])==row['content'].replace('/','\n').replace('*','') and len(s.splitlines())<=4
    states=json.load(open(f'compositions/video_{i:02}/states.json'))
    bbox=[];current=None;cy=0;used=set()
    for f in range(c['frames']):
        for cut in cuts:
            if f==cut['frame']:cy=int(cut['caption_y']//2)*2
        current=states['states'].get(str(f),current)
        cue=next((z for z in cues if z['start']<=f<z['end']),None)
        assert (current is None)==(cue is None)
        if current is None or (current,cy) in used:continue
        used.add((current,cy))
        alpha=cv.imread(f'cache/captions{i}/{current}.png',cv.IMREAD_UNCHANGED)[:,:,3]
        y,x=np.where(alpha>85)
        bbox.append([int(x.min()+52),int(y.min()+cy-240),int(x.max()+52),int(y.max()+cy-240)])
    left,top=np.min(bbox,axis=0)[:2];right,bottom=np.max(bbox,axis=0)[2:]
    return dict(cues=len(cues),shortest_seconds=round(min(z['end']-z['start'] for z in cues)/FPS,3),margin_px=[int(k) for k in [left,top,1080-right-1,1920-bottom-1]],distinct_layers_checked=len(used),min_font_px=min(x['size'] for x in states['sizes']))
def check(c):
    i=c['number'];path=Path('output/videos')/(c['stem']+'.mp4')
    if probe(path)['streams'][0].get('color_transfer')!='bt709':tag(path)
    meta=probe(path);v,a=meta['streams']
    with path.open('rb') as f:header=f.read(512000)
    cuts=json.load(open(f'compositions/video_{i:02}/camera.json'));cues=json.load(open(f'compositions/video_{i:02}/cues.json'))
    sound=audio_check(path,c);video=decoded_check(path,c,cues,cuts);subs=subtitles(c,cues,cuts)
    checks=dict(format=meta['format']['format_name'].startswith('mov,mp4'),dimensions=[v['width'],v['height']]==[1080,1920] and v['display_aspect_ratio']=='9:16',video_codec=v['codec_name']=='h264' and v['profile']=='High' and v['pix_fmt']=='yuv420p',rate=v['avg_frame_rate']=='30000/1001',rec709=all(v[k]=='bt709' for k in ['color_space','color_transfer','color_primaries']) and v['color_range']=='tv',audio=a['codec_name']=='aac' and int(a['sample_rate'])==48000 and 225000<int(a['bit_rate'])<283000,duration=38<=float(meta['format']['duration'])<=42,drift=abs(float(a['duration'])-float(v['duration']))<.035 and sound['largest_lag_ms']<33.4,faststart=0<header.find(b'moov')<header.find(b'mdat'),loudness=abs(sound['integrated_lufs']+14)<.6 and sound['true_peak_dbtp']<=-1.0,decoded=video['decoded_frames']==c['frames'] and video['max_pts_error_ms']<1,no_black_or_freeze=not video['black_frames'] and video['max_static_frame_run']<15,captions=all(x>=m for x,m in zip(subs['margin_px'],[80,160,180,350])))
    result=dict(file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size,duration=float(meta['format']['duration']),audio_bps=int(a['bit_rate']),video_bps=int(v['bit_rate']),stream_duration_delta_ms=round((float(v['duration'])-float(a['duration']))*1000,3),sound=sound,video=video,subtitles=subs,checks=checks,passed=all(checks.values()))
    save(f'reports/qc{i}.json',result);save(f'analysis/probe_final{i}.json',meta)
    print(i,result['passed'],[k for k,v in checks.items() if not v],sound['true_peak_dbtp'],sound['integrated_lufs'],sound['largest_lag_ms'],subs,flush=True)
if __name__=='__main__':
 for c in json.load(open('analysis/selected_clips.json')):
    if len(sys.argv)==1 or str(c['number']) in sys.argv[1:]:check(c)
 save('reports/quality_control.json',[json.loads(p.read_text()) for p in sorted(Path('reports').glob('qc?.json'))])
 if not all(json.loads(p.read_text())['passed'] for p in Path('reports').glob('qc?.json')):
    raise SystemExit('One or more files require correction. Inspect reports/quality_control.json.')
