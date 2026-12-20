"""Collect uncertain words from final AAC with timestamps for the owner's review."""
import subprocess as sp
import numpy as np
from scipy.io import wavfile
from transcribe import json, Path, stamp
windows=[
(1,5.95,9.25,'Ibu saya sudah tenat, tapi dia masih sedar.','The earlier account and small model support tenat. Two recognition passes give tenang here.'),
(1,10.44,15.7,'Saya pulang. Sejurus lepas itu dia meninggal dunia.','Check the short connecting words after sejurus. The order of events is clear.'),
(2,27.04,32.75,'Tak tahu siang malam. Dengar sipi-sipi azan, entah Maghrib, entah Subuh.','Check the reduplication before azan. Recognition returns several phonetic spellings.'),
(3,29.36,37.7,'Jangan cinta asyik bertukar dua minggu sekali.','Check the quick opening of the joke and the host’s answer. The period of two weeks is clear.'),
(4,22.55,29.95,'Kalau tanya saya, mendidik anak-anak, kalau secara ikhlas saya jawab, yang berjasa itu Azizah, bukan saya.','Check the verb before anak-anak. The attribution to Azizah is clear.'),
(4,30,35.87,'Saya pantau-pantau begitu, sebab sibuk terus. Bercuti berpanjang di Sungai Buloh.','The close and final turbo passes give pantau-pantau. Check it against the faster delivery and the lead-in to bercuti.')]
out=[];rate=48000;cursor=0
rows=['# Malay listening notes','','[Play the selected passages](listening_review.wav). These excerpts come from the encoded stereo tracks. The review file has 0.6 s of silence between excerpts and brief edge fades. The text is the current subtitle reading. Use the matching MP4 for full context.','','| Review start | Film | Film time | Caption | What to check |','|---|---|---|---|---|']
clips=json.load(open('analysis/selected_clips.json'))
for i,l,r,words,why in windows:
    p=Path('output/videos')/(clips[i-1]['stem']+'.mp4')
    x=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-ss',str(l),'-i',str(p),'-t',str(r-l),'-vn','-ar',str(rate),'-ac','2','-f','f32le','-']),dtype='<f4').reshape(-1,2).copy()
    ramp=np.linspace(0,1,480)[:,None];x[:480]*=ramp;x[-480:]*=ramp[::-1]
    rows.append(f'| {stamp(cursor/rate)[3:]} | {i:02} | {l:.2f}–{r:.2f} s | {words} | {why} |')
    out.extend([x,np.zeros((round(.6*rate),2),dtype=np.float32)]);cursor+=len(x)+len(out[-1])
wavfile.write('reports/listening_review.wav',rate,np.rint(np.clip(np.vstack(out[:-1]),-1,1)*32767).astype('<i2'))
Path('reports/listening_notes.md').write_text('\n'.join(rows)+'\n')
