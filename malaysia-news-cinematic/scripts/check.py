import json,subprocess as sp,os
from PIL import Image
cuts=json.load(open('timeline/edit.json'))
for v in ['Final','Clean']:
 p='exports/Malaysia_News_'+v+'.mp4'
 r=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]));print(v,[(x.get('codec_name'),x.get('profile'),x.get('width'),x.get('height'),x.get('pix_fmt'),x.get('r_frame_rate'),x.get('nb_frames'),x.get('sample_rate'),x.get('duration'),x.get('bit_rate')) for x in r['streams']])
 with open(p,'rb') as f:h=f.read(500000);print('faststart',0<h.find(b'moov')<h.find(b'mdat'))
 select='+'.join('eq(n\\,%d)'%round((a*.34+b*.66)*60) for a,b in zip(cuts,cuts[1:]))
 args=['ffmpeg','-hide_banner','-nostats','-y','-i',p,'-vf','blackdetect=d=0.016:pix_th=0.04,freezedetect=n=-60dB:d=0.20,select='+select+',scale=202:360,tile=6x5','-frames:v','1','-q:v','2','previews/'+v+'.jpg','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
 with open('previews/'+v+'.log','w') as log:sp.run(args,stderr=log,check=True)
 print([l.strip() for l in open('previews/'+v+'.log') if any(x in l for x in ['black_start','freeze_start','I:','Peak:','Error'])][-8:])
