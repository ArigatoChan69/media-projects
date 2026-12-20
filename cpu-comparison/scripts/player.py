from pathlib import Path
from base64 import b64encode
import re
p=Path('output')
def data(f):return b64encode((p/f).read_bytes()).decode()
cues=(p/'Intel_vs_AMD_Captions.srt').read_text()
vtt='WEBVTT\n\n'+re.sub(r'(\d\d:\d\d:\d\d),',r'\1.',cues)
html='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Intel vs AMD • Beyond the Numbers</title>
<style>body{margin:0;font:15px system-ui;color:var(--foreground,CanvasText)}main{max-width:1280px;margin:auto}video{display:block;aspect-ratio:16/9;width:100%;background:#08090b;border-radius:12px}nav{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 4px}button{cursor:pointer;font:inherit;color:inherit;padding:7px 11px;background:transparent;border:1px solid #8893a660;border-radius:18px}button:hover,button.active{background:#1464da;color:white}</style>
<main><video controls playsinline preload=metadata poster="data:image/jpeg;base64,POSTER" src="data:video/mp4;base64,FILM"><track kind=captions label="English" srclang=en></video><nav></nav></main>
<script>
const video=document.querySelector('video'),nav=document.querySelector('nav');
document.querySelector('track').src=URL.createObjectURL(new Blob([CAPTIONS],{type:'text/vtt'}));
const times=[0,6,14,25,37,49,62,71,81];
['Opening','Processors','Architecture','Rendering','Blender','Gaming','Power','Reliability','Verdict'].forEach((label,i)=>{const b=document.createElement('button');b.textContent=label;b.onclick=()=>{video.currentTime=times[i];video.play()};nav.appendChild(b)});
video.ontimeupdate=()=>Array.from(nav.children).forEach((b,i)=>b.classList.toggle('active',video.currentTime>=times[i]&&video.currentTime<(times[i+1]||91)));
</script></html>'''
import json
(p/'Player.html').write_text(html.replace('POSTER',data('poster.jpg')).replace('CAPTIONS',json.dumps(vtt)).replace('FILM',data('Intel_vs_AMD_Preview.mp4')))
