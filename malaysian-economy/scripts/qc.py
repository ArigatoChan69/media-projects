import json,subprocess as sp,os,collections,hashlib
cuts=json.load(open('timeline/edit.json'))
for v in ['Final','Clean']:
 p='exports/Malaysian_Economy_'+v+'.mp4'
 r=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]))
 vid,aud=r['streams']
 print(v,{k:vid[k] for k in ['codec_name','profile','width','height','pix_fmt','r_frame_rate','avg_frame_rate','nb_frames','duration','bit_rate']},aud['codec_name'],aud['sample_rate'],aud['duration'],flush=True)
 assert vid['nb_frames']=='6600' and vid['avg_frame_rate']=='60/1'
 with open(p,'rb') as f:h=f.read(500000); assert 0<h.find(b'moov')<h.find(b'mdat')
 nums=sorted(int(n) for n in sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',p]).splitlines())
 assert nums==list(range(0,6600*256,256))
 print('faststart OK, all 6600 timestamps uniformly spaced',flush=True)
 select='+'.join('eq(n\\,%d)'%round((a*.34+b*.66)*60) for a,b in zip(cuts,cuts[1:]))
 graphs='[0:v]blackdetect=d=0.016:pix_th=0.04,freezedetect=n=-60dB:d=0.2,split=2[full][sam];[full]scale=180:320[v];[sam]select='+select+',scale=202:360,tile=7x7[s]'
 args=['ffmpeg','-hide_banner','-nostats','-y','-i',p,'-filter_complex',graphs,'-map','[v]','-fps_mode','passthrough','-f','framemd5','previews/'+v+'.md5','-map','[s]','-frames:v','1','-update','1','-q:v','2','previews/'+v+'.jpg','-map','0:a','-af','ebur128=peak=true:framelog=verbose','-f','null','-']
 with open('previews/'+v+'.log','w') as log:sp.run(args,stderr=log,check=True)
 dig=[l.strip().split()[-1] for l in open('previews/'+v+'.md5') if not l.startswith('#')]
 print(len(dig),'decoded',sum(x==y for x,y in zip(dig,dig[1:])),'identical neighbours at 180x320')
 assert len(dig)==6600
 print([l.strip() for l in open('previews/'+v+'.log') if any(x in l for x in ['black_start','freeze_start','I:','Peak:','Error'])][-8:],flush=True)
