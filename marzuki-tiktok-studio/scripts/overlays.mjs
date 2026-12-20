// Render only the distinct caption states. Full-resolution interview pixels stay outside Chromium.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import puppeteer from 'puppeteer-core';
import {resolveTimings} from '@hyperframes/core';
const fps=30000/1001, load=p=>JSON.parse(fs.readFileSync(p,'utf8'));
const clips=load('analysis/selected_clips.json');
const modes=['','memory','light','wit','family','civic'];
const tags=['','MENZIARAHI IBU','', 'NASIHAT CINTA','WAN AZIZAH',''];
const htmlFor=(clip,cues)=>{
  const i=clip.number, duration=clip.frames/fps, mode=modes[i];
  const timings=resolveTimings({
    elements:cues.map((c,j)=>({hfId:'cue'+j,start:c.start/fps,duration:(c.end-c.start)/fps})),
    wordTimings:cues.map((c,j)=>({index:j,start:c.start/fps,end:c.end/fps})),
    anchors:cues.map((c,j)=>({hfId:'cue'+j,wordIndex:j,enterDuration:4/fps,exitDuration:0,slotEnd:c.end/fps}))
  });
  const markup=cues.map((c,j)=>{
    const slot=timings['cue'+j];
    const kind=c.content.includes('24 jam')?'hours':c.content.includes('*dua minggu*')?'punch':'';
    const lines=c.content.split('/').map(s=>'<span class="row">'+s.replace(/\*([^*]+)\*/g,'<b>$1</b>')+'</span>').join('');
    const label=j===0&&tags[i]?'<div class="tag">'+tags[i]+'</div>':'';
    return '<div id="cue'+j+'" class="clip '+kind+'" data-track-index="1" data-start="'+slot.enterAt+'" data-duration="'+(c.end/fps-slot.enterAt)+'"><div class="plate">'+label+lines+'</div></div>';
  }).join('\n');
  return `<!doctype html><html lang="ms"><meta charset="utf-8"><style>
  @font-face{font-family:Montserrat;src:url(../../assets/fonts/montserrat.ttf);font-weight:100 900}
  @font-face{font-family:Inter;src:url(../../assets/fonts/inter.ttf);font-weight:100 900}
  @font-face{font-family:Lora;src:url(../../assets/fonts/lora-italic.ttf);font-weight:400 700;font-style:italic}
  *{margin:0;padding:0;box-sizing:border-box}
  html,body,main{width:1080px;height:1920px;overflow:hidden;background:transparent}
  .clip{position:absolute;left:0;top:960px;width:980px;height:480px;display:flex;align-items:center;justify-content:center}
  .plate{display:flex;flex-direction:column;align-items:center;gap:4px;color:#fff;font:800 76px/1.09 Montserrat;letter-spacing:-.033em}
  .row{background:rgba(14,15,17,.91);border-radius:10px;white-space:pre;padding:.034em .235em .083em;box-shadow:0 4px 9px #0003;text-shadow:0 2px 1px #0005}
  b{font-weight:850;color:inherit}
  .memory b,.family b{font:italic 700 1.075em/1.01 Lora;letter-spacing:-.03em}
  .tag{white-space:pre;font:800 32px/1.16 Inter;letter-spacing:.105em;padding:8px 16px 7px 20px;border-radius:5px;margin-bottom:8px;color:#211910;background:#ffe4b5}
  .wit .tag{background:#ffd60a}
  .wit .plate{font-weight:850}
  .civic .plate{font-weight:790}
  .civic .row{border-radius:4px;background:rgba(10,18,26,.93)}
  .hours .row:last-child,.punch .row:first-child{font-size:1.32em;line-height:1.05;letter-spacing:-.045em;text-transform:uppercase}
  .hours .row:last-child{border-bottom:5px solid #ffe298}
  .punch .row:first-child{transform:rotate(-2deg);margin-bottom:3px}
  .hours .row:first-child{font-size:.86em}
  .hours b,.punch b{font-weight:900}
  </style><body class="${mode}"><main data-composition-id="captions" data-start="0" data-width="1080" data-height="1920" data-duration="${duration}">${markup}</main>
  <script src="../../node_modules/gsap/dist/gsap.min.js"></script>
  <script>
  const cues=${JSON.stringify(cues)}, fps=30000/1001;
  const tl=gsap.timeline({paused:true});
  window.__timelines={captions:tl};
  for(const [j,c] of cues.entries()){
    const p=document.querySelector('#cue'+j+' .plate'),key=p.querySelector('b');
    const t=c.start/fps, rapid=${i===3}, warm=${i===1||i===4};
    if(j!==0){
      tl.fromTo(p,{scale:rapid?.936:.966,y:rapid?7:4},{scale:rapid?1.022:1.008,y:0,duration:2.55/fps,ease:'power2.out',immediateRender:false},t);
      tl.to(p,{scale:1,duration:1.45/fps,ease:'sine.out'},t+2.55/fps);
    }
    if(key){
      tl.fromTo(key,{color:'#ffffff'},{color:warm?'#ffe0a4':${i===5}?'#ffdf89':'#ffda19',duration:2/fps,immediateRender:false,ease:'sine.out'},c.highlight/fps);
      if(p.closest('.punch,.hours'))tl.fromTo(key.parentElement,{scale:.945},{scale:1,duration:5/fps,ease:'back.out(1.65)',immediateRender:false},c.highlight/fps);
    }
  }
  tl.set({}, {}, ${duration});
  window.sized=document.fonts.ready.then(async()=>{
    await Promise.all([document.fonts.load('800 76px Montserrat'),document.fonts.load('italic 700 78px Lora'),document.fonts.load('800 32px Inter')]);
    return Array.from(document.querySelectorAll('.plate'),p=>{
      let size=76;
      while(p.offsetWidth>786 && size>44){size--;p.style.fontSize=size+'px'}
      if(p.offsetWidth>786||p.offsetHeight>402)throw Error('Caption overflows '+p.innerText);
      return {size,width:p.offsetWidth,height:p.offsetHeight};
    })
  });
  </script><script src="../../node_modules/@hyperframes/core/dist/hyperframe.runtime.iife.js"></script></body></html>`;
};
const browser=await puppeteer.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',headless:true,args:['--disable-dev-shm-usage','--disable-background-networking','--disable-gpu','--disable-breakpad','--no-first-run']});
try{
for(const clip of clips){
 const i=clip.number;
 if(process.argv.length>2&&!process.argv.slice(2).includes(String(i)))continue;
 const dir='compositions/video_0'+i, cues=load(dir+'/cues.json'),out='cache/captions'+i;
 fs.mkdirSync(out,{recursive:true});fs.writeFileSync(dir+'/index.html',htmlFor(clip,cues));
 const page=await browser.newPage();await page.setViewport({width:1080,height:1920,deviceScaleFactor:1});
 page.on('pageerror',err=>console.error(String(err).slice(0,180)));
 await page.setRequestInterception(true);page.on('request',r=>r.url().startsWith('file:')||r.url().startsWith('data:')?r.continue():r.abort());
 await page.goto(pathToFileURL(path.resolve(dir+'/index.html')).href);
 if(!await page.evaluate(()=>!!window.__player?.renderSeek))throw Error("Runtime not loaded");
 const sizes=await page.evaluate(()=>window.sized);
 console.log('clip',i,'font sizes',sizes.map(v=>v.size),'width',Math.max(...sizes.map(v=>v.width)));
 const states={};
 for(const [j,cue] of cues.entries()){
    const frames=new Set([cue.start]);
    if(j>0)for(let f=1;f<=4;f++)frames.add(cue.start+f);
    if(cue.highlight!==null)for(let f=0;f<=5;f++)frames.add(cue.highlight+f);
    for(const f of Array.from(frames).sort((a,b)=>a-b)){
       if(f>=cue.end)continue;
       const visible=await page.evaluate(f=>{
         window.__player.renderSeek((Math.ceil(f*1001/1000)+0.05)/30);window.__timelines.captions.time(f*1001/30000);
         return Array.from(document.querySelectorAll('.clip')).filter(p=>{
            const s=getComputedStyle(p);return s.visibility==='visible'&&s.display!=='none'&&s.opacity!=='0'
         }).map(p=>p.id);
       },f);
       if(visible.length!==1||visible[0]!=='cue'+j)throw Error('Visibility '+i+' f'+f+' expected '+j+' got '+visible);
       await page.screenshot({path:out+'/'+f+'.png',omitBackground:true,clip:{x:52,y:960,width:876,height:480}});
       states[f]=f;
    }
    states[cue.end]=null;
 }
 fs.writeFileSync(dir+'/states.json',JSON.stringify({states,sizes},null,2));await page.close();
}
}finally{await browser.close()}
