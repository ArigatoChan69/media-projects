"""Inventory the media used, local score stems and redistribution terms."""
from transcribe import Path, json
import csv
ledger=[]
def entry(path,url,author,terms,use,credit):
    assert Path(path).is_file(),path
    ledger.append([path,url,author,terms,use,credit])
primary='https://www.youtube.com/live/mxgRNtWgDvM?si=H67ocfD7X0bClRPw'
short='https://youtube.com/shorts/CV-k6rPJvJY?si=5MANJdtJD_LkAUEV'
other='https://www.youtube.com/watch?v=7jHXoPGnA4c'
credit='SembangOhhYeahh | Khas bersama Anwar Ibrahim, saluran YouTube Anwar Ibrahim. Retain link and confirm terms with rights holder.'
terms='Source designated in production brief. No separate republication agreement supplied. Confirm before posting.'
for ext,usage in [('mkv','Original voice, picture, reactions and five cover frames'),('ms.json3','Malay automatic captions for transcript, timing and comparison')]:
    entry('source/livestream/livestream.'+ext,primary,'SembangOhhYeahh / Anwar Ibrahim channel',terms,usage,credit)
for path,url in [('short',short),('workflow',other)]:
    entry('source/reference/'+path+'.mkv',url,'Nate Herk | AI Automation','Reference only, no redistribution licence assumed','Private style and workflow analysis','Cited in reference study. No picture or audio in finished edits.')
for slug,file,origin in [('inter','inter','Inter%5Bopsz,wght%5D.ttf'),('montserrat','montserrat','Montserrat%5Bwght%5D.ttf'),('lora','lora-italic','Lora-Italic%5Bwght%5D.ttf')]:
    lic='assets/licences/'+slug+'-OFL.txt'
    entry('assets/fonts/'+file+'.ttf','https://raw.githubusercontent.com/google/fonts/main/ofl/'+slug+'/'+origin,Path(lic).read_text().splitlines()[0],'SIL Open Font License 1.1','Embedded raster caption lettering','Keep copyright notice and OFL with distributed font files. See '+lic)
entry('cache/tools/yunet-26.onnx','https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2026may.onnx','Shiqi Yu / OpenCV Zoo','MIT','Offline face detection','Keep MIT notice with model. See assets/licences/yunet.txt')
for folder in ['music','sfx']:
    for f in sorted(Path('assets',folder).glob('*.wav')):
        entry(str(f),'local:scripts/process_audio.py','Marzuki TikTok Studio production','Original synthesis with no third-party samples','Score' if folder=='music' else 'Timed accent','No external music credit')
for c in json.load(open('analysis/selected_clips.json')):
    entry('output/thumbnails/'+c['stem']+'.png',primary,'SembangOhhYeahh / Anwar Ibrahim channel',terms,'Still extracted from edit '+str(c['number']),credit)
with open('reports/asset_ledger.csv','w',encoding='utf-8-sig',newline='') as f:
    csv.writer(f).writerows([['asset_filename','source_url','creator','licence_or_permission','intended_usage','required_attribution'],*ledger])
