xs=[513,1407];names=['Core Ultra 5 225F','Ryzen 5 7500F'];brands=['Intel','AMD']
def caps(st,x,y,col=gray,align=0,n=23):txt(st,x,y,n,col,4,align)
def ident(j,x,y,t,z=1):
 with tr(x,y,0,z):
  glass(-294,-54,588,108,t,42);circ(-251,0,10,C[j]);txt(brands[j],-221,0,34,deep[j],2,-1);txt(names[j],59,0,46,B,2)
def streak(x,y,w,j,a):
 halo(x,y,w,69,C[j],a*.48);halo(x,y,w*.67,9,hi[j],a*.85)
 line(x-w,y,x+w,y,grad(x-w,y,x+w,y,[(C[j],0),C[j],W,C[j],(C[j],0)]),2.8,a)
def hook(t):
 base(True);v=s(t,.1,4.8);v2=s(t,3.1,2.25)
 for j in range(2):
  d=2*j-1;u=t-.13*j
  x=960+d*mix(722,474,v);y=mix(632,471,v);w=mix(1640,516,v)
  c.save();c.clipRect(k.Rect.MakeXYWH(j*960,0,960,1080))
  halo(x,y,802,660,C[j],.23*s(u,.36,3))
  cpu(j,x,y,w,58-v*34,-d*(18-8*v),d*(22-10*v),t,light=.55-.32*v)
  rect(j*960,0,960,1080,grad(0,130,0,885,[('06080c',.8),('06080c',.08),('06080c',.25),'06080c']))
  a=(1-s(u,.44,2.9));rect(j*960,0,960,1080,'08090b',0,a)
  cx=960+d*(1060-1020*e(u,.1,2.55));cy=480-130*s(u,.3,2.4)
  streak(cx,cy,683,j,s(u,.07,.42)*(1-s(u,1.47,1.2)))
  c.restore()
 rect(0,0,1920,1080,grad(850,0,1070,0,[('08090b',0),'08090b',('08090b',0)]),0,1-v)
 for j in range(2):
  x=960+(j*2-1)*(376+90*s(t,2.48,1));y=665+152*e(t,2.66,.8)
  with alpha(1-s(t,2.6,.62)):reveal(['10 cores.','12 threads.'][j],x,y,135,t-.44-j*1.03,W,2)
 reveal('Which one actually performs better?',960,886,92,t-2.92,W,2)
 with alpha(s(t,4.05,.7)):caps('INTEL   /   AMD',960,986,'c0c8d6')
def prod(t):
 base();ambient(t)
 v=s(t,11.95,2.52)
 with alpha(1-s(t,12,.75)):
  reveal('BEYOND THE NUMBERS.',960,132,94,t-8.47,B,2,0,1)
  with alpha(s(t,6.65,.65)):
   glass(896,449,128,107,t,44);txt('vs',960,499,49,B,2)
 for j,x in enumerate(xs):
  d=j*2-1;l=t-6
  w=436+16*cos(l*.8)+v*122;h=498+13*sin(l*1.03+j)+v*22
  pillow(x,810,w*(1-v))
  cpu(j,x,h,w,24+6*cos(l*.64)-v*22,d*(-21+28*s(l,0,5.8))*(1-v),d*(14-8*s(l,0,6))*(1-v),t,520*v,1-s(t,13.04,1))
  with alpha(s(t,7.06+j*.15,.56)*(1-s(t,12.19,.7))):
   ident(j,x,893+96*(1-e(t,7.02+j*.15,.84)),t)
  with alpha(s(t,10.15,.6)*(1-s(t,12.36,.6))):caps(['LGA1851','AM5'][j]+'   /   DISCRETE GPU REQUIRED',x,1002)
def track(x,y,w,v,j,dark=False,h=30):
 rect(x,y,w,h,'41495a' if dark else 'dfe4eb',h/2,.87)
 if v>.001:
  rect(x,y,w*v,h,grad(x,y,x+w*v,y+h,[deep[j],C[j],hi[j]]),h/2)
  rect(x+3,y+2,w*v-6,h*.32,grad(x,y,x,y+h*.42,[(W,.53),(W,0)]),h/2,.75)
def architecture(t):
 base();ambient(t);l=t-14;v=s(l,9.56,1.46)
 with alpha(1-v):
  for j,x in enumerate(xs):
   reveal(['Arrow Lake','Zen 4'][j],x,133,78,l-.12-j*.1)
   with alpha(s(l,.23,.6)):caps(['INTEL   /   225F','AMD   /   7500F'][j],x,60,deep[j])
   with alpha(1-s(l,7.32,.75)):
    reveal(['10 cores   /   10 threads','6 cores   /   12 threads'][j],x,713,52,l-2)
    reveal(['6P + 4E     ·     4.9 GHz max turbo','Zen 4     ·     5.0 GHz max boost'][j],x,783,35,l-2.59,gray,1)
    with alpha(s(l,4.39,.7)):
     track(x-296,871,592,([20,32][j]/32)*s(l,4.4,1.3),j,False,15)
     txt(['20 MB Intel Smart Cache','32 MB L3 cache'][j],x,932,36,B,2)
  with alpha(s(l,7.48,.57)):
   reveal('Different architectures.',960,770,78,l-7.49);reveal('Different strengths.',960,862,78,l-7.72,gray)
  caps('CONCEPTUAL CORE LAYOUTS    /    MAXIMUM CLOCKS ARE NOT SUSTAINED RATES',960,1021)
  line(960,91,960,630,'bbc1cc',1)
 for j,x in enumerate(xs):
  with alpha(1-v):
   glass(x-312,219,624,390,t,42)
   rect(x-291,240,582,348,grad(x,240,x,590,['353b45','161a22']),28)
   for kx in range(17):
    for u in [252,572]:rect(x-249+kx*31,u,16,4,'a49680',2)
  for i in range([10,6][j]):
   small=i>=6;u=e(l,.45+.113*i,.87);move=s(l,9.52+.025*i,1.05)
   X=x+((i-6.5)*72+180 if small else (i%3-1)*(137 if not j else 174)-(71 if not j else 0))
   Y=414+(i//3-.5)*(143 if j else 142)
   if small:X=x+201+((i-6)%2-.5)*66;Y=414+((i-6)//2-.5)*68
   w=57 if small else [123,157][j];h=58 if small else 128
   n=[10,6][j];dx=x+((i+.5)/n-.5)*686
   with tr(mix(X,dx,move),mix(Y+90*(1-u),594,move),0,.6+.4*u),alpha(u):
    w=mix(w,685/n-2,move);h=mix(h,32,move)
    rect(-w/2,5-h/2,w,h,deep[j],12);rect(-w/2,-h/2,w,h,grad(-w/2,-h/2,w*.26,h,[hi[j],C[j],deep[j]]),12,.96)
    rect(-w/2,-h/2,w,h,W,12,.44,1.6)
    with alpha(1-move):
     txt('E' if small else ('Z4' if j else 'P'),0,-7 if j else 0,27 if small else 37,W,2)
     if j:
      for m in range(2):
       p=e(l,2+i*.11+m*.15,.72);line(-44,30+10*m,-44+88*p,30+10*m,W,3,p);circ(-44+88*p,30+10*m,3.5,W,p)
def selector(st,x,y,n,v,t,dark=False):
 w=n*len(st);glass(x-w/2,y-40,w,80,t,40,dark)
 xx=x-w/2+n/2
 rect(xx+v*n-n/2+6,y-34,n-12,68,W if dark else B,34)
 for i,name in enumerate(st):
  txt(name,xx+i*n,y,30,W if dark else B,2)
  with alpha(1-clamp(abs(v-i)*1.65)):txt(name,xx+i*n,y,30,B if dark else W,2)
def credit(st,y=1013,dark=False):caps(st,960,y,'bfc8d7' if dark else gray)
house=img('house');clay=img('clay')
wire=k.Path()
for a,b in json.load(open('assets/wire.json')):wire.moveTo(*a);wire.lineTo(*b)
def model(x,y,w,v,t):
 with tr(x,y,0,w/1000):
  halo(0,250,494,193,'20293e',.28*sm(v))
  with tr(-500,-500,0,1000):
   if v<1.08:c.drawPath(wire,paint('345883',.56*(1-sm(v)),.0011))
  draw(clay,-500,-500,1000,1000,sm(v))
  c.save();c.clipRect(k.Rect.MakeXYWH(-505,-505,1010*sm(v-1),1010));draw(house,-500,-500,1000,1000);c.restore()
  if 1.03<v<1.95:
   a=-505+1010*sm(v-1);line(a,-275,a,245,W,3)
def productivity(t):
 l=t-25;v=s(l,5.26,.95);end=s(l,10.62,1.4);base();ambient(t)
 reveal('Getting work done.',960,131,94,l+.12)
 selector(['Cinebench R23','V-Ray','Blender'],960,268,265,v+end,t)
 with alpha(1-end):
  for j,x in enumerate(xs):
   with alpha(s(l,.21,.63)):tag(['INTEL   /   225F','AMD   /   7500F'][j],x-105,394,deep[j])
   val=mix(app[0][1+j],app[1][1+j],v)*s(l,.66,1.23)
   with alpha(s(l,.4,.5)):txt(f'{round(val):,}',x,502,105,B,2)
   track(x-343,594,686,val/18000,j)
  with alpha(1-v):caps('MULTI-CORE    /    POINTS',960,687)
  with alpha(v):caps('V-RAY    /    SCORE',960,687)
  with alpha(s(l,1.81,.48)):
   x=960-155*v;glass(x-229,741,458,97,t,47);txt('Intel   +'+format(mix(diff(app[0]),diff(app[1]),v),'.1f')+'%',x,790,54,deep[0],2)
  with alpha(v):model(1232,789,270,v+s(l,6.18,1.6),t)
  reveal('Intel leads in these rendering tests.',960,916,44,l-7.45,B,1)
  credit('SOURCE   iHAVECPU    /    CPU RENDERING    /    HIGHER SCORES ARE BETTER')
 if end:
  for j,x in enumerate(xs):
   with tr(mix(x,960,end),mix(600,870+j*46,end),0,1+end*.5):track(-343,0,686,.85,j)
def work(t):
 l=t-37;v=s(l,10.86,1.47);base();ambient(t)
 with alpha(1-v):
  reveal('Inside a render.',100,122,85,l+.12,B,2,-1)
  with alpha(s(l,.34,.5)):caps('SOLAR HOUSE    /    WORKFLOW ILLUSTRATION',105,212,gray,-1)
 x=mix(514,930,v);y=mix(617,1330,v)
 model(x,y,(870+17*sin(l*.6))*(1+v*2.85),s(l,1.33,.95)+s(l,3.15,1.7),t)
 with alpha(1-s(l,10.21,.55)):
  labels=['Wireframe','Solid','Materials','Lighting']
  for i,st in enumerate(labels):
   u=s(l,[0,1.56,3.37,4.96][i],.45)
   circ(109+i*211,986,6,gray);circ(109+i*211,986,6,blue,u);txt(st,127+i*211,985,29,ink,1,-1)
  d=e(l,1.5,1.12)
  with tr(107*(1-d),0),alpha(d):
   glass(1004,103,824,850,t,47)
   txt('Blender benchmarks',1070,189,61,B,2,-1)
   caps('CPU SCORES    /    iHAVECPU',1072,260,gray,-1)
   for j in range(2):tag(['INTEL 225F','AMD 7500F'][j],1088+j*363,350,deep[j])
   for i,row in enumerate(app[2:]):
    u=s(l,3.48+i*1.24,1.09);Y=441+i*145
    txt(row[0],1074,Y,35,B,2,-1)
    txt(f'Intel +{diff(row):.1f}%',1756,Y,29,deep[0],2,1,u)
    for j in [0,1]:
     X=1074+363*j
     track(X,Y+50,200,u*row[1+j]/110,j,False,19)
     txt(f'{row[1+j]*u:.2f}',X+315,Y+59,32,ink,2,1)
   line(1074,854,1756,854,'bac4d4',1)
   txt('The lead varies by scene.',1074,900,35,B,1,-1,s(l,6.8,.66))
def circuit(l):
 base(True)
 X=960+139*sin(.83*l);Y=726
 rect(0,0,1920,Y,grad(0,0,0,Y,['08090b','131722','344153']))
 halo(X,Y,860,242,'bfddff',.27)
 rect(0,Y,1920,1080-Y,grad(0,Y,0,1090,['111c2c','344052','10141e']))
 for j in [0,1]:
  d=2*j-1
  for i in range(26):
   xx=i*47+j*910;h=sin(i*538.23+j)*68+93
   rect(xx,Y-h,48,h,'111824',0,.52)
  path([(X,Y),(X+d*1400,1080),(X+d*2700,1080),(X+d*2700,650)],'131720')
  for i in range(11):
   z=1/((i+1-(l*3.75)%1)*.68+.15)
   a=X+d*z*886;b=Y+z*287
   if z>2.25:continue
   line(a,b,a+d*z*314,b-z*546,'121a24',66*z)
   line(a,b,a+d*z*314,b-z*546,hi[j],5*z,.86)
   line(a+d*z*314,b-z*546,a+d*z*164,b-z*662,'cce4ff',10*z)
   line(X+d*z*393,b,X+d*z*317,Y+z*232,W,5*z,.67)
   line(X+d*z*731,b,X+d*z*564,Y+z*221,C[j],21*z,.61)
  for i in range(4):
   u=X+d*(1100+i*29)
   line(X,Y,u,1080,hi[j] if i==0 else C[j],4+i,.85)
  halo(X+d*635,912,466,45,C[j],.48)
  line(X,Y,X+d*1460,1060,W,2,.7)
 # original rear coupe
 with tr(960+99*sin(l*.83-.24),865+7*cos(l*1.63),-1.5*sin(l*.83),.93+.043*cos(l*1.21)):
  halo(0,70,354,65,'020407',.98)
  for x in [-146,146]:rect(x-35,-16,70,93,'070709',12)
  pts=[(-189,36),(-199,-11),(-185,-35),(-135,-45),(-106,-77),(-78,-86),(78,-86),(106,-77),(135,-45),(185,-35),(199,-11),(189,36),(155,61),(-155,61)]
  path(pts,grad(-188,0,188,0,['4273a5','101624','47576c','10131e','853c45']));path(pts,'b8cde7',.8,2)
  path([(-124,-45),(-93,-76),(93,-76),(124,-45)],grad(0,-76,0,-45,['45576c','0b1019']))
  path([(-190,-23),(190,-23),(165,17),(0,27),(-165,17)],'0a0e15')
  path([(-170,44),(-115,29),(115,29),(170,44),(138,66),(-138,66)],'05080d')
  for i in range(-5,6):line(i*21,39,i*24,61,'495563',3)
  for j in [-1,1]:
   halo(116*j,-10,119,32,'ff2530',.6);line(26*j,-5,176*j,-12,'ff2027',10);line(27*j,-6,175*j,-13,'ffd3bb',3)
   line(120*j,-43,194*j,-48,'0e1722',7)
   for i in [0,1]:
    circ((145+i*20)*j,37,9,'8c949e');circ((145+i*20)*j,37,6,B)
 rect(0,0,1920,750,grad(0,340,0,750,[('090b10',.77),('090b10',0)]))
 rect(0,941,1920,139,grad(0,941,0,1058,[('08090b',0),'08090b']))
def gaming(t):
 l=t-49;circuit(l);v=s(l,7.35,.85);u=s(l,1.45,1.4);end=s(l,11.95,1)
 reveal("Now, let’s play.",960,99,92,l+.13,W)
 with alpha(s(l,.4,.61)):
  caps('12 GAMES    /    GEOMETRIC MEAN    /    RELATIVE PERFORMANCE    /    INTEL = 100',960,197,'c6cfdd')
  selector(['Medium','Ultra'],960,291,218,v,t,True)
 with alpha(s(l,.9,.65)):
  for j,x in enumerate(xs):
   value=mix(game[0][j+1],game[1][j+1],v)*u
   txt(['Intel 225F','AMD 7500F'][j],x-343+38*j,421,43,hi[j],2,-1)
   txt(str(round(value)),x+305+38*j,407,94,W,2,1)
   track(x-343+38*j,490,648,value/120,j,True,28)
   if j and value>100:line(x+235,484,x+235,524,W,2)
   if end:streak(mix(x,960,end),507+380*end,676,j,end)
 with alpha(s(l,2.65,.48)):
  glass(852,379,216,96,t,43,True);txt(f'+{round(mix(diff(game[0]),diff(game[1]),v))}%',960,427,59,'ff837f',2)
 reveal('Ryzen leads this 12-game average.',960,608,49,l-3.13,W,1)
 credit('TECHSPOT    /    RTX 5090    /    INDEX, NOT FPS    /    RESULTS VARY BY GPU, RESOLUTION, SETTINGS AND GAME',1025,True)
def fan(x,y,t,j,z=1):
 with tr(x,y,0,z):
  for i in range(14):
   yy=110+i*6
   rect(-169,yy-85,338,89,grad(-171,yy,171,yy,['a8b4c6',W,'788495',W,'8591a2']),18,.4)
   line(-150,yy,150,yy,'66717d',1.25,.52)
  with tr(0,0,0,1,.71):
   glass(-190,-190,380,380,t,44)
   circ(0,0,172,'233049',.18)
   for r in [176,169,164]:circ(0,0,r,W,.85,2)
   for i in range(9):
    with tr(0,0,i*40+t*63):
     p=k.Path();p.moveTo(24,-18);p.cubicTo(78,-81,142,-66,156,-21);p.quadTo(166,6,149,22);p.quadTo(65,-8,29,24);p.close()
     c.drawPath(p,paint(grad(41,-50,130,20,['8794a4',W,'bccadd']),.88));c.drawPath(p,paint(W,.8,1.8))
   circ(0,0,42,grad(-22,-40,25,33,[W,'8997aa',W]));circ(0,0,37,W,.85)
   for i in [-1,1]:
    for m in [-1,1]:circ(i*161,m*161,9,ink,.37);circ(i*161,m*161,6,W,.87)
  for i in range(16):
   f=(t*.51+i*.213)%1;xx=207*cos(i*4.46)+12*sin(f*5);yy=180+f*143
   line(xx,yy,xx+4,yy+19,C[j],3,sin(pi*f)*.56)
def power(t):
 l=t-62;base();ambient(t);end=s(l,8,1)
 reveal('Power ratings tell only part of the story.',960,116,80,l+.09)
 for j,x in enumerate(xs):
  d=1-2*j;xx=x+d*447*end
  with alpha(1-end):
   pillow(x,678,348);cpu(j,x,548,313,54,0,-6*d,t)
   with alpha(s(l,.85,.6)):
    tag(['INTEL   /   225F','AMD   /   7500F'][j],x-98,715,deep[j])
    txt('65 W',x,803,80,B,2);txt(['Processor Base Power','Default TDP'][j],x,885,38,ink,1)
    if not j:reveal('121 W  Maximum Turbo Power',x,947,34,l-3.27,deep[0],2)
  with alpha(s(l,.28,.66)):fan(xx,350-170*(1-e(l,.29,1.23))+end*142,t,j,1-.28*end)
 credit('CONCEPTUAL AIRFLOW    /    INTEL & AMD SPECIFICATIONS    /    NOT MEASURED WALL POWER',1024)
def shield(x,y,z,t):
 with tr(x,y,0,z):
  p=k.Path();p.moveTo(0,-186);p.cubicTo(52,-148,108,-136,161,-129);p.cubicTo(158,33,137,120,0,193);p.cubicTo(-137,120,-158,33,-161,-129);p.cubicTo(-108,-136,-52,-148,0,-186);p.close()
  for i,a,h in [(21,.36,'7b8da9'),(16,.8,W),(10,.84,grad(-133,-130,98,145,['b4d2ff',W,'92a4ba',W])),(3,.94,W)]:
   c.drawPath(p,paint(h,a,i))
  u=130*sin(t*1.68)
  c.drawPath(p,paint(grad(u-215,-100,u+198,135,[('8cb8fc',.36),(W,.8),('b7c6dd',.58),(W,.9),('ffb9b3',.28)])))
  path([(-61,-6),(-14,42),(71,-49)],'526b8d',.66,20,False);path([(-61,-9),(-14,39),(71,-52)],W,.97,15,False)
def icon(i,x,y,t):
 with tr(x,y):
  glass(-42,-42,84,84,t,30)
  if i==0:
   for j in range(3):
    with tr(0,0,j*60):
     line(0,-23,0,23,ink,3)
     for d in [1,-1]:path([(-7,14*d),(0,9*d),(7,14*d)],ink,1,3,False)
  if i==1:path([(5,-25),(-17,3),(-3,3),(-7,25),(17,-6),(4,-6)],ink,1,3)
  if i==2:
   rect(-16,-16,32,32,ink,5,1,3);rect(-7,-7,14,14,ink,2,1,2)
   for j in range(4):
    with tr(0,0,90*j):
     for kx in [-9,0,9]:line(kx,16,kx,23,ink,3)
  if i==3:
   circ(0,0,19,ink,1,3);path([(-10,0),(-3,7),(10,-8)],ink,1,3,False)
def reliability(t):
 l=t-71;base();ambient(t);end=s(l,8.95,1.12)
 with alpha(1-s(l,5.64,.62)):reveal('Which one lasts longer?',960,127,91,l)
 with alpha(s(l,5.84,.6)):
  reveal('No proven lifespan winner.',960,127,89,l-6.1)
  txt('Long-term reliability requires long-term evidence.',960,244,40,ink,1)
 for j,d in enumerate([-1,1]):
  x=960+d*(431-158*s(l,0,2.33)+176*end)
  pillow(x,697,257);cpu(j,x,488,262+40*end,20,-d*13*sin(t),d*10,t)
 with alpha(1-s(l,.06,.57)):circ(960,486,140,'a2b4c9',.6,6)
 with alpha(s(l,.14,.73)*(1-end)):shield(960,469,e(l,.02,.92),t)
 with alpha(1-end):
  line(291,811,291+1338*s(l,2.3,1.66),811,'98a8bb',2,.74)
  for i,st in enumerate(['Cooling','Power quality','Stable BIOS settings','System maintenance']):
   x=291+i*446;u=e(l,2.49+i*.31,.86)
   with alpha(u):icon(i,x,811-55*(1-u),t);txt(st,x,925,37,ink,2)
def verdict(t,thumb=False):
 l=t-81;base();ambient(t);v=s(l,4.27,1.25);z=1-.086*s(l,5.1,3.6)
 if thumb:v=1;z=1.22
 with alpha(1-v):
  for j,x in enumerate(xs):
   glass(x-397,94,794,686,t,47)
  glass(345,837,1230,130,t,45)
  caps('LONG-TERM RELIABILITY',960,873)
  txt('Insufficient evidence for a clear winner.',960,922,39,B,2)
 for j,x in enumerate(xs):
  d=2*j-1;X=x-d*v*60;Y=316+v*167
  pillow(X,Y+188*z,320*z)
  cpu(j,X,Y,(294+59*v)*z,20-8*v,-d*14*cos(l*.61),d*(9+3*sin(l*.56)),t)
  with alpha(1-v):
   reveal(brands[j]+' '+names[j],x,545,47,l-.15-j*.17,deep[j])
   reveal(['Rendering','Gaming'][j],x,638,72,l-.44-j*.21)
   reveal(['Higher multi-core rendering scores','Higher 12-game average'][j],x,721,36,l-.78-j*.2,gray,1)
  with alpha(v):ident(j,X,806+58*(1-v)+49*thumb,t,.93 if not thumb else 1.07)
 if thumb:
  txt('INTEL',670,111,133,deep[0],3);txt('vs',960,115,83,gray,1);txt('AMD',1226,111,133,deep[1],3)
  txt('BEYOND THE NUMBERS.',960,1004,49,B,2,0,1,5);return
 reveal('Choose for your workload.',960,141,104,l-5.22)
 with alpha(s(l,5.78,.61)):txt('MARZUKI',960,973,27,ink,2,0,1,7)
 if l>6.2:
  x=mix(-180,2100,s(l,6.24,1.88));rect(0,0,1920,1080,grad(x-205,320,x+239,440,[(W,0),W,(W,0)]),0,.37)
 rect(0,0,1920,1080,'08090b',0,s(l,8.19,.81))
