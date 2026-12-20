# Layered package meshes projected from a pinhole camera
def pcb(j):
 rng=np.random.default_rng(350+j);h=[1080,900][j]
 rect(0,0,900,h,grad(0,40,850,h,['184346','24615c','103438','205557']),22)
 rect(9,9,882,h-18,'5b9a87',18,.6,3)
 for i in range(170):
  x,y=rng.integers([0,0],[900,h])
  if 8<x<892 and 8<y<h-8:circ(x,y,2,'a0b995',.56)
 for i in range(4):
  with tr(450,h/2,i*90):
   y=[h,900][i%2]*-.5
   for l in range(-11,12):
    x=l*35
    line(x,y+23,x,y+112,'97b69c',1.4,.22);line(x,y+112,x+21,y+148,'97b69c',1.4,.22)
    if j and abs(l) in [0,1,8,9,10]:
     for m in range(3):
      yy=y+39+31*m;rect(x-15,yy-1,32,20,'071c22',4);rect(x-13,yy,26,15,grad(x,yy,x,yy+17,['ffecb7','a38352','5a513b']),2);rect(x-7,yy,14,15,'604838',1)
    if not j and abs(l) in [6,7,8,9,10]:
     circ(x,y+28,7,'cfb97f');circ(x,y+28,3,'fff1c1')
 path([(20,21),(76,21),(20,75)],'e8c474')
 for x in [0,900]:
  for y in ([112,788] if j else [133,944]):circ(x,y,18,'11191e')
def lidpath(j):
 p=k.Path()
 if j:
  # AM5 eight feet, gaps centered on each edge
  pts=[]
  for i in range(4):
   for x,y in [(-300,-300),(-247,-300),(-229,-318),(-229,-395),(-211,-412),(-98,-412),(-81,-395),(-81,-318),(-65,-300),(65,-300),(81,-318),(81,-395),(98,-412),(211,-412),(229,-395),(229,-318),(247,-300)]:
    for _ in range(i):x,y=-y,x
    pts.append((x+450,y+450))
  p.addPoly(pts,True)
 else:
  p.addPoly([(105,60),(795,60),(828,93),(828,377),(789,417),(789,666),(828,704),(828,984),(792,1020),(108,1020),(72,984),(72,704),(111,666),(111,417),(72,377),(72,93)],True)
 return p
def lid(j):
 h=[1080,900][j];p=lidpath(j)
 c.drawPath(p,paint('202428',1,19));c.drawPath(p,paint(grad(0,h,850,0,['6b7074','ecedec','40464a','adb1b1','61686b']),1,15))
 c.save();c.clipPath(p,True);rng=np.random.default_rng(400+j)
 yy,xx=np.mgrid[0:h,0:900];v=179+36*np.cos((xx+yy*.74)*.0055)+20*xx/900+6*rng.normal(size=xx.shape)+rng.normal(size=(h,1))*4
 im=k.Image.fromarray(np.uint8(np.clip(np.stack([v-2,v,v+2,np.full_like(v,255)],2),0,255)),colorType=k.ColorType.kRGBA_8888_ColorType)
 draw(im,0,0,900,h)
 for i in range(5600):
  x,y=rng.integers(0,1050,2);line(x,y,x+rng.integers(4,155),y,'fffef9' if i%2 else '191d20',.9,rng.uniform(.018,.12))
 for i in range(33):
  x,y=rng.integers(0,900,2);line(x,y,x+34,y+6,W,1,.32)
 if not j:
  rect(126,102,648,876,grad(102,125,790,900,['353c41',W,'6d747a',W]),35,.84,6)
 def mark(st,x,y,n,f=2,track=0):
  txt(st,x+1,y+2,n,W,f,0,.38,track);txt(st,x,y,n,'232b31',f,0,.87,track)
 if j:
  mark('AMD Ryzen 5 7500F',450,233,49)
  mark('RYZEN',450,417,153,2,-4)
  mark('AMD',615,605,61,3)
  mark('AMD Ryzen™ 5',408,568,27,1)
  mark('7500F',363,610,32,4)
 else:
  mark('intel',445,337,154,3,-4);mark('®',604,291,36)
  mark('CORE ULTRA 5',450,514,67,2,-1);mark('225F',450,613,74,1)
  mark('Intel® Core™ Ultra',450,749,32,1)
 for u in range(16):
  for v in range(16):
   if u==0 or v==15 or rng.random()>.52:rect((214 if j else 415)+u*4.8,(562 if j else 809)+v*4.8,4.9,4.9,'3b4142')
 c.restore();c.drawPath(p,paint(grad(80,0,670,h,[W,'5d646a',W,'9b9da2',W,'494f54']),1,8))
 c.drawPath(p,paint(W,.74,1.8))
pcbs=[cached(900,h,lambda:pcb(j)) for j,h in enumerate([1080,900])]
lids=[cached(900,h,lambda:lid(j)) for j,h in enumerate([1080,900])]
def cpu(j,x,y,w,tilt,yaw,roll,t,lift=0,cover=1,light=0):
 if A<.002:return
 h=[1080,900][j];p=lidpath(j);a,b,d=[radians(u) for u in [tilt,yaw,roll]]
 def point(X,Y,Z):
  u=X*cos(b)+Z*sin(b);v=Y*cos(a)-(Z*cos(b)-X*sin(b))*sin(a);z=Y*sin(a)+(Z*cos(b)-X*sin(b))*cos(a);mag=w/(900-z*.195)
  return (x+mag*(u*cos(d)-v*sin(d)),y+mag*(u*sin(d)+v*cos(d)))
 def plane(z):
  m=k.Matrix();src=[(0,0),(900,0),(900,h),(0,h)];m.setPolyToPoly(src,[point(u-450,v-h/2,z) for u,v in src]);c.save();c.concat(m)
 for z in [-38,-26,-15]:
  plane(z);rect(0,0,900,h,'162a2d' if z!=-26 else '4d8479',20);c.restore()
 plane(0);draw(pcbs[j],0,0,900,h);c.drawPath(p,paint(B,.55,28));c.drawPath(p,paint(B,.86));c.restore()
 if cover<.001:return
 with alpha(cover):
  for z in range(9,72,6):
   plane(z+lift);g=grad(0,0,900,470,['353a3f','92979d','515962','edece8','777c84','383d42']);c.drawPath(p,paint(g));c.restore()
  plane(74+lift);draw(lids[j],0,0,900,h);c.clipPath(p,True)
  u=450+600*sin(t*.91+j*.8)+yaw*5
  rect(-5,0,910,h,grad(u-430,0,u+245,280,[(W,0),(W,.62),(W,.06),(W,.44),(W,0)]),0,.55)
  rect(0,0,900,h,grad(25,70,890,h*.6,[(C[j],.31),(C[j],0),(W,.35),('0e1725',.58)]),0,.46)
  if light:rect(0,0,900,h,'06090f',0,light)
  c.restore()
def pillow(x,y,w):halo(x,y,w*.69,w*.118,'152339',.19);halo(x,y,w*.45,w*.05,'152339',.085)
