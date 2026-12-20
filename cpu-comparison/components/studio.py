import skia as k,numpy as np,sys,json,os,subprocess,functools
from math import *
from contextlib import contextmanager
D=json.load(open('data/Benchmark_Data.json'))
app=D['application']['scores'];game=D['gaming']['scores']
def diff(row):return (max(row[1:3])/min(row[1:3])-1)*100
W='ffffff';B='101114';gray='656a74';ink='343944';blue='0068ff';red='e63238';C=[blue,red];deep=['003c9e','a51924'];hi=['56b4ff','ff716c'];pearl='f5f5f7'
fonts=[k.Typeface.MakeFromFile('assets/'+f) for f in ['InterDisplay-Regular.otf','InterDisplay-Medium.otf','InterDisplay-SemiBold.otf','InterDisplay-Bold.otf','DejaVuSansMono.ttf']]
sample=k.SamplingOptions(k.FilterMode.kLinear)
def clamp(x):return max(0,min(1,x))
def sm(x):x=clamp(x);return x*x*(3-2*x)
def e(t,a=0,d=.75):return 1-(1-clamp((t-a)/d))**4
def s(t,a=0,d=1):return sm((t-a)/d)
def mix(x,y,t):return x+(y-x)*t
def color(h,a=1):return int(clamp(a)*255+.5)<<24|int(h,16)
A=1
@contextmanager
def alpha(a):
 global A
 old=A;A*=clamp(a);yield;A=old
@contextmanager
def tr(x=0,y=0,r=0,z=1,h=None):
 c.save();c.translate(x,y)
 if r:c.rotate(r)
 if z!=1 or h is not None:c.scale(z,z if h is None else h)
 yield;c.restore()
def paint(h,a=1,b=0):
 p=k.Paint(AntiAlias=True)
 if isinstance(h,str):p.setColor(color(h,A*a))
 else:p.setShader(h);p.setAlphaf(clamp(A*a))
 if b:p.setStyle(k.Paint.kStroke_Style);p.setStrokeWidth(b);p.setStrokeCap(k.Paint.kRound_Cap);p.setStrokeJoin(k.Paint.kRound_Join)
 return p
def grad(x,y,u,v,cols,pos=None):
 return k.GradientShader.MakeLinear([(x,y),(u,v)],[color(*q) if isinstance(q,tuple) else color(q) for q in cols],pos)
def rect(x,y,w,h,d,r=0,a=1,b=0):
 if w>0 and h>0 and a*A>.001:c.drawRoundRect(k.Rect.MakeXYWH(x,y,w,h),r,r,paint(d,a,b))
def circ(x,y,r,d,a=1,b=0):c.drawCircle(x,y,r,paint(d,a,b))
def line(x,y,u,v,d,w=2,a=1):c.drawLine(x,y,u,v,paint(d,a,w))
def path(pts,d,a=1,b=0,close=True):
 p=k.Path();p.addPoly(pts,close);c.drawPath(p,paint(d,a,b))
def halo(x,y,w,h,d,a):
 if w<=0 or h<=0 or a*A<.002:return
 with tr(x,y,0,w,h):
  p=k.GradientShader.MakeRadial((0,0),1,[color(d),color(d,.48),color(d,0)],[0,.43,1]);circ(0,0,1,p,a)
@functools.lru_cache(None)
def font(f,n):
 q=k.Font(fonts[f],n);q.setSubpixel(True);q.setHinting(k.FontHinting.kNone);q.setEdging(k.Font.Edging.kAntiAlias);return q
def txt(st,x,y,n,h=B,f=1,align=0,a=1,track=0):
 if A*a<.002:return
 q=font(f,n);st=str(st);w=q.measureText(st)+track*(len(st)-1);x-=(align+1)*w/2;y+=.347*n
 p=paint(h,a)
 if track:
  for ch in st:
   c.drawString(ch,x,y,q,p);x+=q.measureText(ch)+track
 else:c.drawString(st,x,y,q,p)
def reveal(st,x,y,n,t,h=B,f=2,align=0,track=0):
 if t<=0:return
 v=e(t,0,.86);c.save();c.clipRect(k.Rect.MakeXYWH(0,y-n,1920,n*1.75))
 txt(st,x,y+n*(1-v),n,h,f,align,s(t,0,.49),track);c.restore()
def draw(im,x,y,w,h,a=1):
 if A*a>.002:c.drawImageRect(im,k.Rect.MakeXYWH(x,y,w,h),sample,paint(W,a))
def img(f):return k.Image.open('assets/'+f+'.png').makeRasterImage()
def glass(x,y,w,h,t,r=36,dark=False):
 # refracted rim and inset reflection
 r=min(r,h/2);R=k.Rect.MakeXYWH(x,y,w,h)
 for i in (1,2,4,7,11,16,23,31):
  rect(x-i*.52,y+i*.16+6,w+i*1.04,h+i*.83,'142338',r+i*.55,.014 if not dark else .024)
 if A>.95 and c.getTotalMatrix().isIdentity():
  c.save();c.clipRRect(k.RRect.MakeRectXY(R,r,r),True);snap=c.getSurface().makeImageSnapshot(k.IRect.MakeXYWH(int(x),int(y),int(w),int(h)))
  if snap:draw(snap,x-4,y-3,w+8,h+6,.43)
  c.restore()
 rect(x,y,w,h,grad(x,y,x+w*.42,y+h,['424958','151a26','262e39'] if dark else [W,'edf1f7',W]),r,.8)
 g=x+w*(.5+.58*sin(t*.93));rect(x,y,w,h,grad(g-150,y,g+120,y+95,[(W,0),W,(W,0)]),r,.085 if dark else .44)
 rect(x+1,y+1,w-2,h-2,grad(x,y,x+w,y+h,[W,('c6cfe2',.38),W,('92a1b4',.6),W]),r, .56 if dark else .94,1.8)
def tag(st,x,y,t,col=B):
 circ(x-13,y,5,col);txt(st,x+6,y,23,col,4,-1)
def base(dark=False):
 c.clear(color('08090b' if dark else pearl))
 if not dark:
  draw(bg,0,0,1920,1080)
def ambient(t):
 for j,x in enumerate([465,1455]):halo(x+90*sin(t*.7),620,590,450,C[j],.084)
def surface(w,h):
 return k.Surface.MakeRaster(k.ImageInfo.MakeN32Premul(w,h))
def cached(w,h,fn):
 global c
 old=c;q=surface(w,h);c=q.getCanvas();c.clear(0);fn();c=old;return q.makeImageSnapshot()
c=None
def backdrop():
 rect(0,0,1920,1080,grad(70,35,1610,1320,['e9ebf0','fafafa','f3f4f7','e3e6ec']))
 halo(950,510,990,710,W,.84)
bg=cached(1920,1080,backdrop)
