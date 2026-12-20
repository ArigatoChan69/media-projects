"""Pack private delivery files and validate the ZIP before replacing the last export."""
import hashlib,zipfile,re,os
from transcribe import json,Path
base=Path.cwd()
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def gather():
    for name in ['output','reports','analysis','scripts','compositions','.agents/skills','assets/licences','assets/fonts']:
        for path in sorted(Path(name).rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ['.tmp','.temp','.pyc']:yield path
    for name in ['README.md','requirements.lock','package.json','package-lock.json','production_status.json','cache/tools/yunet-26.onnx']:
        yield Path(name)
    for path in sorted(Path('previews').glob('qc?.jpg')): yield path
    yield Path('previews/cover_review.jpg')
files=sorted(p for p in Path('output').rglob('*') if p.is_file())
assert len(files)==20
qc=json.load(open('reports/quality_control.json'))
assert len(qc)==5 and all(q['passed'] and q['sha256']==digest(Path('output/videos')/q['file']) for q in qc)
Path('reports/SHA256SUMS').write_text(''.join(digest(p)+'  '+str(p)+'\n' for p in files))
target=Path('Marzuki_TikTok_5.zip');temp=Path('cache')/'pack.partial'
paths=list(gather())
assert len(paths)==len(set(paths))
for doc in [Path('reports/production_report.md'),Path('reports/listening_notes.md'),Path('README.md')]:
    for url in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if url.startswith('https://'): continue
        local=(doc.parent/url).resolve().relative_to(base)
        assert local in paths or any(local in p.parents for p in paths), (doc,url)
with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for p in paths:
        kind=zipfile.ZIP_STORED if p.suffix in ['.mp4','.png','.jpg'] else zipfile.ZIP_DEFLATED
        z.write(p,'marzuki-tiktok-studio/'+str(p),compress_type=kind)
with zipfile.ZipFile(temp) as z:
    assert z.testzip() is None
    assert len([p for p in z.namelist() if p.endswith('.mp4')])==5
    for p in files:
        with z.open('marzuki-tiktok-studio/'+str(p)) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest(p)
temp.replace(target)
print(len(paths),'entries',target,target.stat().st_size,'bytes',digest(target))
