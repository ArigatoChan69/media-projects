"""Prepare separate editable source and campaign archives from verified exports."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZIP_STORED
from hashlib import sha256
import os
os.chdir(Path(__file__).resolve().parents[1])
root=Path.cwd()
delivery=Path('deliverables')
docs=[p for d in ['research','quality-control'] for p in sorted(Path(d).glob('*')) if p.suffix in ('.md','.jpg','.json')]
src=[Path(f) for f in ['README.md','package.json','package-lock.json','skills-lock.json','tsconfig.json','requirements.txt','hyperframes/index.html']]
src+=docs+[p for d in ['assets','src','scripts'] for p in sorted(Path(d).rglob('*')) if p.is_file() and p.name != 'pickups.sh' and '__pycache__' not in p.parts]
def digest(p):
    h=sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1048576),b''):
            h.update(chunk)
    return h.hexdigest()
def archive(dest,members):
    temp=dest.with_suffix('.partial')
    with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=3) as z:
        for p,name in members:
            compression = ZIP_STORED if p.suffix in ['.zip','.png','.mp4','.jpg'] else ZIP_DEFLATED
            z.write(p,name,compress_type=compression,compresslevel=3 if compression==ZIP_DEFLATED else None)
    with ZipFile(temp) as z:
        assert len(z.namelist())==len(members)==len(set(z.namelist()))
        assert z.testzip() is None
    temp.replace(dest)
    print(dest.name,len(members),'members',dest.stat().st_size,'bytes',flush=True)
source=delivery/'SolarTimur_Editable_Source.zip'
archive(source,[(p,Path('solar-timur-commercial')/p) for p in src])
exports=[p for p in sorted(delivery.rglob('*')) if p.is_file() and p.suffix in ('.mp4','.mov','.png','.wav')]+[source]
assert len(exports)==15
manifest=delivery/'SHA256SUMS.txt'
manifest.write_text(''.join(digest(p)+'  '+str(p.relative_to(delivery))+'\n' for p in exports))
members=[(p,p.relative_to(delivery)) for p in exports+[manifest]]+[(p,p) for p in docs]
archive(root.parent/'SolarTimur_Delivery.zip',members)
