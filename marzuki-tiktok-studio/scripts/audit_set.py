"""Ensure the audio, stills, metadata, captions and video files belong to the same edit."""
from transcribe import Path,json
from PIL import Image
import subprocess as sp,hashlib
for folder,suffix in [('videos','.mp4'),('thumbnails','.png'),('subtitles','.srt'),('metadata','.json')]:
    files=list((Path('output')/folder).glob('*'))
    assert len(files)==5 and all(f.suffix==suffix for f in files)
for p in sorted(Path('output/metadata').glob('*.json')):
    d=json.loads(p.read_text())
    files={k:Path(v) for k,v in d['files'].items()}
    assert all(f.stem==p.stem for f in files.values()) and all(f.is_file() for f in files.values())
    assert hashlib.sha256(files['mp4'].read_bytes()).hexdigest()==d['sha256']
    assert 3<=len(d['hashtags'])<=5 and all(t.startswith('#') for t in d['hashtags'])
    im=Image.open(files['cover'])
    assert im.size==(1080,1920)
    selected=sp.check_output(['ffmpeg','-loglevel','error','-threads','2','-i',str(files['mp4']),'-vf',f"select=eq(n\\,{d['cover_frame']}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24",'-frames:v','1','-f','rawvideo','-'])
    assert selected==im.convert('RGB').tobytes(),p
    print('Verified',p.stem,'cover',d['cover_frame'],flush=True)
