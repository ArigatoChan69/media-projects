"""Export unmodified stills from approved frames and machine-readable clip notes."""
from track_faces import FPS
from transcribe import Path,json,save,stamp
import subprocess as sp,hashlib
picks=[798,833,841,861,38]
for c,q,f in zip(json.load(open('analysis/selected_clips.json')),json.load(open('reports/quality_control.json')),picks,strict=True):
    path=Path('output/videos')/q['file'];assert q['passed'] and path.stem==c['stem']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==q['sha256']
    dest=Path('output/thumbnails')/(path.stem+'.png')
    sp.run(['ffmpeg','-loglevel','error','-y','-threads','2','-ss',f'{f/FPS:.8f}','-i',str(path),'-frames:v','1','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24','-update','1',str(dest)],check=True)
    c.update(cover_frame=f,cover_time=stamp(f/FPS),duration_seconds=q['duration'],audio_lufs=q['sound']['integrated_lufs'],true_peak_dbtp=q['sound']['true_peak_dbtp'],source_title='SembangOhhYeahh | Khas bersama Anwar Ibrahim',source_credit='Sumber: SembangOhhYeahh, saluran YouTube Anwar Ibrahim',files={'mp4':str(path),'srt':'output/subtitles/'+path.stem+'.srt','cover':str(dest)},sha256=q['sha256'])
    save('output/metadata/'+path.stem+'.json',c)
