import puppeteer from 'puppeteer-core'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {pathToFileURL} from 'node:url'
const b=await puppeteer.launch({executablePath:'/usr/bin/chromium',headless:true,args:['--no-sandbox','--disable-gpu','--allow-file-access-from-files','--disable-background-timer-throttling']})
try{
const p=await b.newPage()
p.on('pageerror',e=>console.error(e.message));p.on('console',m=>{if(m.type()=='error')console.error(m.text())})
await p.goto(pathToFileURL(process.cwd()+'/index.html').href)
await p.waitForFunction('window.ready && window.__playerReady',{timeout:8000})
const cuts=JSON.parse(fs.readFileSync('timeline/edit.json'))
async function get(f,mode='jpg'){
 const s=await p.evaluate(([f,mode])=>{if(f===0)__player.seek(0.25);__player.seek(f/60);if(Math.abs(window.sample-f/60)>.0084)throw Error('seek '+sample+' vs '+f/60)
 let obj=document.getElementById('out')
 if(mode=='cover')window.cover()
 if(mode=='test'){let q=document.createElement('canvas');q.width=360;q.height=640;q.getContext('2d').drawImage(obj,0,0,360,640);obj=q}
 return obj.toDataURL(mode=='cover'?'image/png':'image/jpeg',.965).split(',')[1]},[f,mode]);return Buffer.from(s,'base64')
}
if(process.argv[2]=='test'){
 for(let i=0;i<cuts.length-1;i++)fs.writeFileSync('previews/s'+String(i).padStart(2,'0')+'.jpg',await get(Math.floor((cuts[i]*.33+cuts[i+1]*.67)*60),'test'))
 fs.writeFileSync('exports/Malaysian_Economy_Thumbnail.png',await get(3000,'cover'))
 console.time('token60');for(let f=3145;f<3205;f++)await get(f);console.timeEnd('token60')
}else{
for(let start=0;start<6600;start+=300){
 let name='checkpoints/'+String(start).padStart(4,'0')+'.mp4'
 if(fs.existsSync(name))continue
 console.log(Date.now(),name)
 const proc=spawn('ffmpeg',('-v error -y -threads 2 -f mjpeg -framerate 60 -i pipe:0 -vf scale=in_range=full:out_range=tv,format=yuv420p -c:v libx264 -threads 3 -preset veryfast -profile:v high -g 120 -b:v 21M -minrate 21M -maxrate 21M -bufsize 21M -x264-params nal-hrd=cbr -f mp4 '+name+'.tmp').split(' '),{stdio:['pipe','inherit','inherit']})
 for(let f=start;f<start+300;f++){if(!proc.stdin.write(await get(f)))await once(proc.stdin,'drain')}
 proc.stdin.end();let [code]=await once(proc,'close');if(code)throw Error(code);fs.renameSync(name+'.tmp',name)
}
console.log(Date.now(),'done')
}
}finally{await b.close()}
