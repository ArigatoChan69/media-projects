"""Set AVC VUI and matching MP4 Rec.709 identifiers without re-encoding."""
import subprocess as sp, sys, json
from pathlib import Path
def tag(src):
    out=src.with_suffix('.tagged.mp4')
    sp.run(['ffmpeg','-loglevel','error','-y','-i',str(src),'-map','0','-c','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0:sample_aspect_ratio=1/1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-aspect','9:16','-movflags','+faststart+write_colr','-metadata:s:a:0','language=msa',str(out)],check=True)
    v=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(out)]))['streams'][0]
    assert all(v[k]=='bt709' for k in ['color_space','color_transfer','color_primaries']) and v['display_aspect_ratio']=='9:16', v
    out.replace(src)
if __name__=='__main__':
    for path in sys.argv[1:]:tag(Path(path))
