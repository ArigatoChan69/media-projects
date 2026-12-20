"""Download public tracks to stable paths. No browser cookies or account required."""
from pathlib import Path
import subprocess as sp, sys, json, os
os.chdir(Path(__file__).resolve().parents[1])
ids={'livestream':('mxgRNtWgDvM','248+251/137+140/bestvideo+bestaudio','ms'),
     'short':('CV-k6rPJvJY','399+251/299+140/bestvideo+bestaudio','en'),
     'workflow':('7jHXoPGnA4c','398+251/136+140/bestvideo[height<=720]+bestaudio','en')}
for name in sys.argv[1:] or ids:
    key,fmt,lang=ids[name]
    root=Path('source')/('livestream' if name=='livestream' else 'reference')
    root.mkdir(exist_ok=True,parents=True)
    cmd=[sys.executable,'-m','yt_dlp','--ignore-config','--no-playlist','--js-runtimes','node','--no-progress','--retries','3','-o',f'{root}/{name}.%(ext)s',f'https://www.youtube.com/watch?v={key}']
    if not (root/f'{name}.{lang}.json3').exists():
        sp.run(cmd+['--skip-download','--write-auto-subs','--sub-langs',lang,'--sub-format','json3'])
    if not (root/f'{name}.mkv').exists():
        sp.run(cmd+['-f',fmt,'--merge-output-format','mkv'],check=True)
    with open(f'analysis/{name}_probe.json','w') as f:
        sp.run(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',str(root/f'{name}.mkv')],stdout=f,check=True)
