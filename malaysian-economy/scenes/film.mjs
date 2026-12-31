import {coin} from './token.mjs'
import {swift} from './hm/ease.mjs'
import {createMotion} from './hm/motion.mjs'
import {createTransitions} from './hm/transitions.mjs'
const can=document.querySelector('canvas'),ctx=can.getContext('2d',{alpha:false}),cuts=await(await fetch('timeline/edit.json')).json(),D=await(await fetch('timeline/data.json')).json()
const art=await Promise.all(['a','b'].map(async k=>{let im=new Image();im.src='assets/'+k+'.png';await im.decode();return im}))
await Promise.all(['Title','Small'].map(n=>document.fonts.load('60px '+n)))
const gold='#ffcf26',white='#fffdf5',ink='#08171f',blue='#a5dedb',paper='#f4efdf',dim='#b4cbd0'
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>1-(1-clamp(x))**3,sw=x=>swift(clamp(x)),spring=x=>1-Math.exp(-8*x)*Math.cos(x*10),expoInOut=x=>x<=0?0:x>=1?1:x<.5?2**(20*x-10)/2:1-2**(-20*x+10)/2
const opt={W:1080,H:1920,S:1,plan:{beat:60/104},helpers:{maths:{clamp,expoInOut,expoOut:ease,cubicInOut:sw,prog:(x,s,d)=>clamp((x-s)/d)},moves:{pulse:(x,r)=>Math.exp(-x*r)},dom:{px:x=>x+'px',set:(o,v)=>Object.assign(o,v)}}}
const {camera}=createMotion(opt),{applyTransition}=createTransitions(opt)
let t,j,u,a,b,c=ctx
const last=D.series.at(-1),base=D.series[0],mov=['dolly','settle','pan','onetake','still']
function box(x,y,w,h,color,r=0){c.fillStyle=color;if(!r)c.fillRect(x,y,w,h);else{c.beginPath();c.roundRect(x,y,w,h,r);c.fill()}}
function txt(s,x,y,size,col=white,max=830,align='center',font='Title'){
 c.font=size+'px '+font;c.textAlign=align;c.textBaseline='middle';c.fillStyle=col;c.fillText(s,x,y,max)}
const left=(s,x,y,n,col=white,max=810)=>txt(s,x,y,n,col,max,'left','Small')
function grad(y,h,c1,c2){let g=c.createLinearGradient(0,y,0,y+h);g.addColorStop(0,c1);g.addColorStop(1,c2);box(0,y,1080,h,g)}
function dot(x,y,r,col=gold){c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fillStyle=col;c.fill()}
function line(x,y,X,Y,w,col){c.strokeStyle=col;c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(X,Y);c.stroke()}
function bg(k,d=.14,z=1){
 c.save();let m=new DOMMatrix(camera(mov[j%5],a,a+b,t,0,0,j));c.transform(m.a,m.b,m.c,m.d,m.e,m.f)
 let w=330/z,h=w*16/9,sx=k%3*418+(418-w)*(.5+.32*Math.sin((u-.5)*2)*(j%2?1:-1)),sy=Math.floor(k%6/3)*627+(627-h)*(.5+(u-.5)*.7)
 c.drawImage(art[k<6?0:1],sx,sy,w,h,-55,-85,1190,2090);c.restore()
 box(0,0,1080,1920,'rgba(2,14,21,'+d+')');grad(0,500,'#030d17eb','#03101b00');grad(760,915,'#04111b00','#04111b')
}
function tag(s,y,x=100){c.font='36px Small';let w=c.measureText(s).width+46;c.save();c.beginPath();c.rect(x,y-34,w*ease((a+.025)*4),67);c.clip();box(x,y-34,w,67,gold);left(s,x+22,y,36,ink);c.restore()}
function hero(s,y,n=155,col=white,x=95,delay=0){c.save();c.beginPath();c.rect(60,y-n*.68,900,n*1.36);c.clip();txt(s,x,y+(1-ease((a+.05-delay)*3.8))*n,n,col,845,'left');c.restore()}
function title(k,txt1,txt2,d=.22,z=1){bg(k,d,z);hero(txt1,937,143);hero(txt2,1104,160,gold,95,.1)}
function panel(k,head,sub,local=a){
 bg(k,.47,1.08);const h=900*sw((local+.1)*2.4),y=813-h/2
 c.save();c.beginPath();c.roundRect(72,y,888,h,44);c.clip()
 let g=c.createLinearGradient(95,420,820,1240);g.addColorStop(0,'#294451f4');g.addColorStop(.48,'#0c202cf5');g.addColorStop(1,'#07151df9');box(72,y,888,h,g)
 let X=1200*(local%5)/4;g=c.createLinearGradient(X-300,380,X+50,530);g.addColorStop(0,'#ffffff00');g.addColorStop(.6,'#ffffff0a');g.addColorStop(1,'#ffffff00');box(72,360,888,900,g)
 dot(137,444,10+2*Math.cos(t*4));left(head,165,444,39,gold,735);left(sub,128,523,49,white,767)
 box(130,590,768*ease(local*2),2,'#ffffff44');c.restore()
 c.beginPath();c.roundRect(72,y,888,h,44);c.lineWidth=2;c.strokeStyle='#c2e9f655';c.stroke()
}
function bars(labels,vals,local,duration,max,unit='%',colors=[gold,blue,white]){
 let h=552/vals.length
 vals.forEach((v,i)=>{let y=655+i*h,q=sw((local-.26-i*duration)*1.55),w=v/max*756
 c.save();c.globalAlpha=ease((local-.21-i*duration)*5);left(labels[i],132,y,45,white,550);txt(v.toFixed(unit===''?2:1)+unit,888,y,54,colors[i],209,'right');box(132,y+54,756,41,'#ffffff17',10);box(132,y+54,w*q,41,colors[i],10);c.restore()})
}
function graph(vals,years,mn,mx,step,local,duration,suffix='',prec=1){
 const x=i=>181+678*i/(vals.length-1),y=v=>1072-(v-mn)*343/(mx-mn),p=sw((local-.32)/duration)*(vals.length-1)
 c.save();c.globalAlpha=ease((local-.17)*3)
 for(let v=mn;v<=mx;v+=step){line(181,y(v),181+680*ease(local*2),y(v),2,'#c7e9ff35');txt(v,157,y(v),33,dim,70,'right','Small')}
 years.forEach((s,i)=>txt(s,x(i),1128,32,dim,120,'center','Small'))
 const idx=Math.floor(p+1e-8),xx=x(p),vv=vals[idx]+(p-idx)*((vals[idx+1]??vals[idx])-vals[idx]),yy=y(vv)
 c.beginPath();for(let i=0;i<=idx;i++)c.lineTo(x(i),y(vals[i]));c.lineTo(xx,yy);c.strokeStyle=gold;c.lineWidth=8;c.lineJoin='round';c.stroke()
 c.lineTo(xx,1072);c.lineTo(181,1072);c.closePath();let g=c.createLinearGradient(0,732,0,1072);g.addColorStop(0,'#ffcf264d');g.addColorStop(1,'#ffcf2602');c.fillStyle=g;c.fill()
 for(let i=0;i<=idx;i++)dot(x(i),y(vals[i]),8)
 line(xx,yy,xx,1072,2,'#ffcf2688');dot(xx,yy,23+6*Math.sin(t*6),'#ffcf2633');dot(xx,yy,11);dot(xx,yy,5,white)
 txt(vals[idx].toFixed(prec)+suffix,885,651,74,gold,355,'right');left(years[idx],132,649,46,blue)
 c.restore()
}
function metric(v,n=1,unit='%',lag=0){return (v*sw((a-lag)/.59)).toFixed(n)+unit}
function ticket(k,date,val,footer){
 bg(k,.48,1.21);c.save();c.translate(508,806-390*(1-spring(a*1.7)));c.rotate(.025*Math.sin(t*2));box(-410,-390,850,823,'#0007');box(-425,-405,850,808,paper)
 for(let i=0;i<50;i++){c.fillStyle=paper;c.beginPath();c.moveTo(-425+17*i,402);c.lineTo(-416+17*i,414);c.lineTo(-408+17*i,402);c.fill()}
 txt('BAKUL IHP',0,-293,94,ink);txt(date,0,-186,51,ink,750,'center','Small')
 for(let y of [-114,159])for(let i=0;i<37;i++)box(-370+i*20,y,11,3,ink)
 box(-380,-71,760*sw(a*2.3),183,gold);txt('RM'+val,0,20,150,ink,722);txt(footer,0,231,46,ink,750,'center','Small')
 for(let i=0;i<85;i++)box(-339+i*8,290,2+(i*11)%5,57,ink)
 c.restore()
}
function paint(i,time){
 j=i;t=time;a=Math.max(0,t-cuts[j]);b=cuts[j+1]-t;u=clamp(a/(a+b));let L
 c.fillStyle=ink;c.fillRect(0,0,1080,1920)
 switch(j){
 case 0:bg(8,.37);coin(c,t,713,340);hero('RM100',1170,158,gold,95,-.22);break
 case 1:title(7,'Masih cukup','macam dulu?',.2);break
 case 2:bg(6,.42);tag('NOVEMBER',672);hero(Math.round(2026-5*sw(a/1.32)),889,246);for(let i=0;i<51;i++)box(100+i*16,1090,(i%10?3:6),i%10?31:71,i<=(1-sw(a/1.32))*50?gold:dim);break
 case 3:bg(0,.02,1.28);break
 case 4:bg(0,.09);tag('MALAYSIA   /   31 DIS 2026',940);hero('Ekonomi kita',1111,147);break
 case 5:panel(0,'KDNK BENAR  /  MALAYSIA','Perubahan tahunan');graph(D.gdp,['S3 25','S4 25','S1 26','S2 26','S3 26'],4,7,1,a,2.1,'%');break
 case 6:bg(2,.37);tag('KDNK BENAR   /   SUKU 3  2026',657);hero('+'+metric(D.gdp.at(-1)),920,255,gold);hero('berbanding S3 2025',1120,80);break
 case 7:bg(3,.1);tag('PEMBUATAN    /    S3 2026',939);hero('+'+D.man+'%',1107,184);break
 case 8:case 9:L=t-cuts[8];panel(j==8?2:7,'S3 2026  /  TAHUN KE TAHUN','Pertumbuhan benar',L);bars(['Pelaburan tetap','Penggunaan swasta'],[D.cap,D.cons],L,1.45,9);break
 case 10:bg(9,.27);tag('KDNK',856);hero('Pengeluaran',1010,136);hero('negara',1150,140,gold);break
 case 11:bg(4,.21);hero('Gaji anda?',1192,163,gold);break
 case 12:bg(6,.04,1.3);break
 case 13:bg(1,.26);tag('INDEKS HARGA PENGGUNA',911);hero('NOV 2026',1090,188);break
 case 14:bg(1,.56,1.19);tag('INFLASI TAHUNAN',665);hero('+'+metric(last[2]),907,253,gold);hero('Nov 2025  →  Nov 2026',1117,76);break
 case 15:panel(7,'NOV 2026   /   TAHUNAN','Kenaikan harga');bars(['Makanan & minuman','Rumah & utiliti','Pengangkutan'],D.cats,a,.32,3.5);break
 case 16:bg(5,.48);tag('NOV 2025    →    NOV 2026',695);hero(D.series[48][1]+' → '+last[1],892,139,gold);hero('Indeks harga  ·  2010 = 100',1064,61);break
 case 17:panel(6,'IHP  /  2010 = 100','Bacaan setiap November');graph(D.series.filter((s,i)=>i%12==0).map(s=>s[1]),['2021','2022','2023','2024','2025','2026'],120,140,5,a,2.0);break
 case 18:bg(1,.08,1.03);tag('CONTOH   /   BAKUL IHP',1105);break
 case 19:ticket(5,'NOVEMBER 2021','100.00','Barangan dan perkhidmatan');break
 case 20:bg(6,.3);hero('5 tahun',910);hero('kemudian',1077,152,gold);break
 case 21:panel(5,'KOS BAKUL  /  CONTOH','RM100 pada Nov 2021');graph(D.series.filter((s,i)=>i%12==0).map(s=>s[3]),['2021','2022','2023','2024','2025','2026'],100,112,4,a,1.46,'',2);break
 case 22:ticket(5,'NOVEMBER 2026',last[3].toFixed(2),'RM100 × 137.6 ÷ 124.0');break
 case 23:bg(8,.44);coin(c,a,775,332);tag('BAJET KEKAL',1171,338);break
 case 24:case 25:L=t-cuts[24];panel(8,'KUASA BELI  /  RM100','Dalam ringgit Nov 2021',L);bars(['Nov 2021','Nov 2026'],[100,last[4]],L,.47,100,'');left('100 × 124.0 ÷ 137.6  =  RM'+last[4],131,1178,44,gold,748);break
 case 26:bg(10,.14);tag('SEBELAH LAGI',931);hero('Pendapatan',1118,147);break
 case 27:bg(4,.25,1.23);hero('Gaji?',1025,220,gold);break
 case 28:panel(10,'PADANAN DATA','Banding bulan yang sama');for(let r=0;r<2;r++){let y=769+226*r;left(['Gaji','Harga'][r],134,y-63,46);line(146,y+17,146+714*sw((a-.3-r*.25)*.76),y+17,5,r?blue:gold);for(let i=0;i<=12;i++)if(sw((a-.3-r*.25)*.76)>=i/12)dot(146+i*59.5,y+17,i%12?6:15,r?blue:gold)}left('Jun 2025',130,1130,48);txt('Jun 2026',895,1130,48,white,280,'right','Small');break
 case 29:bg(4,.27);tag('JUN 2026',779);hero('Gaji',947,167);hero('penengah',1111,154,gold);break
 case 30:bg(3,.36,1.27);hero('Pekerja formal',970,122);hero('warganegara',1113,119,gold);break
 case 31:bg(10,.41);tag('GAJI PENENGAH   /   JUN 2026',714);hero('RM'+Math.round(D.w*sw(a*1.88)).toLocaleString('en-US'),902,195,gold);hero('sebulan',1084,102);break
 case 32:case 33:L=t-cuts[32];panel(j==32?4:1,'JUN 2026   /   TAHUNAN','Gaji dan harga',L);bars(['Gaji penengah','Harga pengguna'],[D.wg,D.pr],L,3.49,5);left('Kadar perubahan berbanding Jun 2025',131,1189,36,dim,737);break
 case 34:panel(10,'SELEPAS INFLASI','Pertumbuhan gaji benar');left('Indeks gaji',135,709,49);txt('104.8',874,709,75,gold,360,'right');line(135,801,135+745*ease(a*1.6),801,5,white);left('Indeks harga',135,894,49);txt('101.9',874,894,75,blue,360,'right');left('Jun 2025 = 100',135,1110,43,dim);break
 case 35:bg(10,.5);tag('ANGGARAN    /    JUN 2026',667);hero('+'+metric(D.real,2),905,220,gold);hero('Gaji penengah benar',1089,79);break
 case 36:title(7,'Semua','pekerja?',.2,1.05);break
 case 37:bg(4,.44);hero('Tak semestinya.',1013,111,gold);break
 case 38:panel(4,'CONTOH   /   5 PEKERJA','Siapa di tengah?');let f=sw((a-1.26)*1.45)
 for(let i=0;i<6;i++){let x=197+155*(i-f);c.save();c.globalAlpha=ease((a-.26-i*.065)*3)*(i==0?1-f:i==5?f:1);let h=85+i*51;box(x-51,1023-h,102,h,i==(f<.5?2:3)?gold:blue,13);txt(String.fromCharCode(65+i),x,1074,44);c.restore()}
 txt('Gaji rendah    →    Gaji tinggi',510,1181,42,dim,755,'center','Small');break
 case 39:bg(9,.22);tag('CONTOH ISI RUMAH',891);hero('Sewa rumah',1067,143);break
 case 40:panel(9,'CONTOH  /  GAJI RM3,000','Jika sewa naik 10%');for(let r=0;r<2;r++){let y=708+r*211,w=(r?415.8:378)*sw((a-r*.49-.2)*1.37);left(r?'RM1,650':'RM1,500',135,y,51,gold);txt(r?'55% gaji':'50% gaji',887,y,46,white,370,'right','Small');box(134,y+57,756,60,'#45606c',9);box(134,y+57,w,60,gold,9)}
 left('Baki selepas sewa turun RM150',131,1150,45,blue,760);break
 case 41:bg(8,.5);coin(c,a+.48,728,311,'90.12');hero('Nilai Nov 2021',1142,112,gold);break
 case 42:bg(11,.1);tag('KUASA BELI ANDA',1122);break
 case 43:bg(10,.36);hero('Dua soalan.',1042,146,gold);break
 case 44:bg(4,.34);tag('01   /   PENDAPATAN',807);hero('Naik berapa?',1026,141);break
 case 45:bg(11,.27,1.05);tag('02   /   KOS HIDUP',856);hero('Apa yang',1015,142);hero('berubah?',1161,155,gold,95,.1);break
 }
 grad(1250,415,'#04111b00','#04111be8');box(0,1665,1080,255,'#04111be8')
 left('Visual ilustrasi',100,188,33);txt('MY   /   EKONOMI',919,188,33,white,410,'right','Small')
 box(100,238,820,4,'#ffffff55');box(100,237,820*t/110,6,gold)
 let src=j<5?'':j<12?'DOSM   ·   KDNK, suku ketiga 2026':j<26||j==41?'DOSM   ·   IHP, Nov 2021 – Nov 2026':j>=28&&j<=35?'DOSM   ·   Gaji sektor formal & IHP, Jun 2026':j==38||j==40?'Simulasi sahaja   ·   Bukan data sebenar':''
 left(src,100,1574,32,'#d4deda',825)
}
const tmp=document.createElement('canvas');tmp.width=1080;tmp.height=1920
function render(sec){
 let i=Math.max(0,Math.min(cuts.length-2,cuts.findIndex(x=>x>sec)-1)),rem=cuts[i+1]-sec
 c=ctx;paint(i,sec)
 if([1,4,11,16,18,22,25,27,31,35,38,41].includes(i)&&rem<.31){
 let A={root:{}},B={root:{}},p=1-rem/.31;applyTransition('circle',A,B,p)
 let r=parseFloat(B.root.clipPath.split('(')[1]);c=tmp.getContext('2d');paint(i+1,cuts[i+1]);c=ctx;c.save();c.beginPath();c.arc(540,960,r,0,Math.PI*2);c.clip();c.drawImage(tmp,0,0);c.restore();c.strokeStyle=gold;c.lineWidth=5;c.stroke()
 }else if([3,7,9,14,20,28,33,37,40,43].includes(i)&&rem<.22){let x=1300*sw(1-rem/.22);grad(0,1920,'#ffcc3300','#ffcc3311');for(let l=0;l<14;l++)box(x-11*l,0,12,1920,'rgba(255,204,35,'+(.9-l*.064)+')')}
}
window.addEventListener('hf-seek',e=>{window.sample=e.detail.time;render(Math.min(109.999,e.detail.time))})
window.cover=()=>{c=ctx;paint(23,53.3);bg(1,.32);grad(450,1280,'#08171f00','#04111b');box(0,1730,1080,190,'#04111b');tag('MALAYSIA   /   EKONOMI',787);hero('RM100',1000,235,gold);hero('MASIH BOLEH',1206,130);hero('BELI APA?',1388,174);left('Visual ilustrasi',100,188,33);box(100,238,820,5,gold)}
render(0);window.sample=0;window.ready=true
