import {createCanvas,loadImage,GlobalFonts} from '@napi-rs/canvas'
import fs from 'node:fs'
import {once} from 'node:events'
import {rack} from '../scenes/volume.mjs'
GlobalFonts.registerFromPath('assets/InterDisplay-Black.otf','Title')
GlobalFonts.registerFromPath('assets/InterDisplay-Bold.otf','Small')
const art=await loadImage('assets/film.png'),cuts=JSON.parse(fs.readFileSync('timeline/edit.json'))
const test=process.argv[2]=='test',scale=test?.333333333:1,canvas=createCanvas(Math.round(1080*scale),Math.round(1920*scale)),c=canvas.getContext('2d')
const gold='#ffcf26',white='#fffdf5',ink='#08171f',blue='#a5dedb',paper='#f4efdf'
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>1-(1-clamp(x))**3,spring=x=>1-Math.exp(-8*x)*Math.cos(x*11)
let t,j,u,a,b
function box(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}
function txt(s,x,y,size,col=white,max=850,align='center',font='Title'){
 c.font=size+'px '+font;c.textAlign=align;c.textBaseline='middle';c.fillStyle=col;c.fillText(s,x,y,max)
}
function grad(y,h,c1,c2){let g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,c1);g.addColorStop(1,c2);box(0,y,1080,h,g)}
function shot(k,dark=.14,z=1,axis=1){
 let zoom=z+.09*(axis<0?1-u:u)+.045*(1-ease(a*2)),w=344/zoom,h=w*16/9
 let sx=k%3*418+(418-w)*(.5+.32*Math.sin((u-.5)*2)*axis),sy=Math.floor(k/3)*627+(627-h)*(.5+(u-.5)*.66)
 c.drawImage(art,sx,sy,w,h,0,0,1080,1920)
 box(0,0,1080,1920,'rgba(3,14,22,'+dark+')');grad(0,580,'#020c14cf','#030d1300');grad(880,940,'#04111b00','#04111b')
}
function stage(){box(0,0,1080,1920,ink);let g=c.createRadialGradient(260+550*u,800,20,500,880,950);g.addColorStop(0,'#25424d');g.addColorStop(1,ink);box(0,0,1080,1920,g)
 c.strokeStyle='#e0f8ff0e';c.lineWidth=2;c.beginPath()
 for(let l=-15;l<=15;l++){c.moveTo(510+l*82+u*65,520);c.lineTo(510+l*182+u*145,1480)}
 for(let l=0;l<15;l++){let y=520+Math.pow((l+u)/15,1.5)*960;c.moveTo(0,y);c.lineTo(1080,y)}c.stroke()
 grad(510,270,'#0d202a','#0d202a00');grad(1230,270,'#08171f00',ink)}
function tag(s,y,x=100){c.font='36px Small';let w=c.measureText(s).width+46;box(x,y-34,w*ease((a+.025)*4),67,gold);c.save();c.beginPath();c.rect(x,y-34,w*ease((a+.025)*4),67);c.clip();txt(s,x+22,y,36,ink,820,'left','Small');c.restore()}
function hero(s,y,n=158,col=white,x=95){c.save();c.beginPath();c.rect(60,y-n*.68,900,n*1.36);c.clip();txt(s,x,y+(1-ease((a+.05)*3.8))*n,n,col,845,'left');c.restore()}
function money(v,delay=0){return 'RM'+(v*ease((a-delay)/.48)).toFixed(2)}
function paperScene(){
 c.save();c.translate(511,757-Math.max(0,1-spring((j==18||j==20?1:a)*1.8))*460+18*Math.sin(t*2));c.rotate(.024*Math.sin(t*1.4))
 box(-407,-476,847,1010,'#0006');box(-425,-500,850,1000,paper)
 for(let i=0;i<50;i++){c.beginPath();c.moveTo(-425+17*i,499);c.lineTo(-416+17*i,510);c.lineTo(-408+17*i,499);c.fillStyle=paper;c.fill()}
 let subsid=j>=19, price=subsid?'1.99':'3.37',v=subsid?39.8:67.4
 txt('RON95',0,-371,105,ink);txt('CONTOH  /  20 LITER',0,-274,39,ink,700,'center','Small')
 for(let y of [-195,160])for(let i=0;i<33;i++)box(-360+i*22,y,13,3,ink)
 txt(subsid?'BUDI95':'TANPA SUBSIDI',-351,-100,61,ink,690,'left')
 txt('20 L   ×   RM'+price,-350,44,78,ink,690,'left','Small')
 if(j==18||j==20){box(-366,220,732*ease(a*3),190,gold);txt(money(v),0,315,150,ink,706)}
 else {for(let l=0;l<63;l++)box(-341+l*11,245,2+(l*17)%8,101,ink)}
 c.restore()
}
function frame(sec,cover=false){
 t=sec;j=cuts.findIndex(x=>x>t)-1;a=t-cuts[j];b=cuts[j+1]-t;u=a/(a+b)
 c.save();c.scale(scale,scale)
 if(cover){shot(0,.09,1.03);grad(830,740,'#0000',ink);tag('RON95    /    BUDI95',920);hero('20 LITER',1080,194);hero('BEZA',1250,168);hero('RM27.60',1440,220,gold)}
 else switch(j){
 case 0:shot(0,.06);tag('RON95',940);hero('20 LITER',1130,213,gold);break
 case 1:shot(5,.28,1.15,-1);hero('DUA',730,203);hero('HARGA?',926,210,gold);break
 case 2:shot(1,.05);tag('MALAYSIA   /   31 DIS 2026',986);hero('Harga kekal.',1148,150);break
 case 3:shot(2,.57,1.13,-1);c.save();c.translate(515,850+350*(1-ease(a*3)));c.rotate(-.06+.04*u);box(-461,-365,922,730,paper);txt('KEMENTERIAN KEWANGAN',-398,-267,41,ink,780,'left','Small');box(-398,-201,790,5,ink);txt('30 DISEMBER 2026',-398,-140,34,ink,750,'left','Small');txt('Harga petrol',-405,-18,110,ink,798,'left');box(-405,66,787*ease((a-.36)*2),127,gold);txt('tidak berubah',-399,125,108,ink,788,'left');txt('RINGKASAN SIARAN MEDIA',-398,282,31,ink,780,'left','Small');c.restore();break
 case 4:shot(1,.61,1.25,-1);tag('TEMPOH HARGA',500);hero('31 DIS 2026',676,151);box(107,805,8,186*ease(a),gold);if(a>1.1){c.save();c.globalAlpha=ease((a-1.1)*3);hero('06 JAN 2027',1100,141,gold);c.restore()}break
 case 5:shot(2,.04,1.42);break
 case 6:shot(2,.26,1,-1);hero('RON',878,233);hero('95',1132,350,gold);break
 case 7:stage();rack(c,u,a);tag('TANPA SUBSIDI',369);hero('Harga seliter',502,106);break
 case 8:shot(0,.52,1.32,-1);tag('TANPA SUBSIDI    /    1 L',727);hero(money(3.37),924,217);break
 case 9:shot(4,.09);tag('UNTUK YANG LAYAK',965);hero('BUDI95',1130,210,gold);break
 case 10:shot(4,.53,1.28,-1);tag('BUDI95    /    1 L',710);hero(money(1.99),925,225,gold);break
 case 11:case 14:stage();tag('RON95    /    1 LITER',408);hero('RM3.37',584,175);for(let i=0;i<2;i++){let y=811+i*246,w=[1.99,1.38][i]/3.37*810;txt(['Anda bayar','Subsidi kerajaan'][i],103,y,55,white,540,'left','Small');txt(i&&j==11?'?':['RM1.99','RM1.38'][i],919,y,62,i?blue:gold,300,'right');box(104,y+64,810,54,'#ffffff20');if(!i||j==14)box(104,y+64,w*ease((a+.04)*2.4),54,i?blue:gold)}break
 case 12:shot(3,.39);hero('Siapa bayar',910,147);hero('bakinya?',1076,168,gold);break
 case 13:stage();tag('SUBSIDI KERAJAAN',653);hero(money(1.38,.37),868,224,blue);hero('bagi setiap liter',1050,86);break
 case 15:shot(5,.08,1,-1);tag('CONTOH KIRAAN',1120);break
 case 16:case 23:stage();rack(c,u,a,j==23?1:0);hero('20 × 1 L',417,147,gold);break
 case 17:case 18:case 19:case 20:shot(5,.82,1.4);paperScene();break
 case 21:shot(4,.32,1.18,-1);tag('BUDI95',893);hero('Guna MyKad',1059,139);break
 case 22:shot(3,.5,1.14);hero('Semak baki',885,141);hero('kuota bulanan',1045,130,gold);break
 case 24:shot(0,.1,1.06,-1);hero('20 LITER',1160,202,gold);break
 case 25:stage();tag('BEZA BAYARAN',529);hero('RM67.40',740,184);hero('− RM39.80',963,164,gold);box(100,1103,819*ease(a*2.2),7,white);break
 case 26:shot(0,.42);tag('BEZA UNTUK 20 LITER',757);hero(money(27.60,.08),950,202,gold);txt('Jika baki kuota mencukupi',102,1131,54,white,824,'left','Small');break
 }
 grad(cover?1500:1260,386,'#04111b00','#04111bda');box(0,1646,1080,274,'#04111bda')
 txt('Visual ilustrasi',100,188,33,white,330,'left','Small')
 txt('MY   /   RON95',919,188,33,white,350,'right','Small')
 box(100,238,820,4,'#ffffff55');box(100,237,820*t/56,6,gold)
 if(!cover&&j>=3)txt('Sumber   Kementerian Kewangan  ·  30 Dis 2026',100,1574,32,'#d4deda',826,'left','Small')
 if(!cover&&[2,5,7,12,16,21,24].includes(j)&&b<.14){let x=1080*(1-b/.14);for(let i=0;i<12;i++)box(x-i*12,0,13,1920,'rgba(255,202,21,'+(.95-i*.078)+')')}
 c.restore()
}
if(test){
 for(let i=0;i<cuts.length-1;i++){frame(cuts[i]+.68*(cuts[i+1]-cuts[i]));fs.writeFileSync('previews/'+String(i).padStart(2,'0')+'.jpg',canvas.toBuffer('image/jpeg',88))}
 for(let i=0;i<60;i++)frame(35+i/60)
}else if(process.argv[2]=='cover'){frame(1,true);fs.writeFileSync('exports/Malaysia_News_Thumbnail.png',canvas.toBuffer('image/png'))}
else for(let f=+process.argv[2];f<+process.argv[3];f++){frame(f/60);if(!process.stdout.write(canvas.data()))await once(process.stdout,'drain')}
