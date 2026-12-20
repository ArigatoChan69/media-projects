for mod in ['components/studio','components/packages','scenes/story']:
 exec(compile(open(mod+'.py').read(),mod+'.py','exec'))
cuts=[0,6,14,25,37,49,62,71,81,90]
acts=[hook,prod,architecture,productivity,work,gaming,power,reliability,verdict]
def frame(f,q,thumb=False):
 global c
 c=q.getCanvas();c.resetMatrix();c.scale(q.width()/1920,q.width()/1920)
 if thumb:verdict(87,True);return
 t=f/60;i=sum(t>=x for x in cuts)-1
 acts[i](t)
 for m in [i,i+1]:
  if m==0 or m>=9:continue
  mid=cuts[m];dt=t-mid
  if abs(dt)>.54:continue
  u=sm((dt+.54)/1.08);rev=m in [2,4,6,8]
  if m in [1,2,5,6]:
   col=[None,W,'e4eaf2',None,None,'0b1422','eaf4ff'][m]
   v=sin(pi*u)**2
   rect(0,0,1920,1080,col,0,v)
   x=-700+3300*u;rect(0,0,1920,1080,grad(x-380,225,x+380,648,[(W,0),W,(W,0)]),0,.42*v)
   if m in [5,6]:
    for j in [0,1]:streak(x,510+j*43,620,j,v)
  else:
   # shared bridge anchored to the cut
   a=1-abs(u*2-1);a=sm(a)
   if m==3:
    rect(0,0,1920,1080,pearl,0,a)
    with alpha(a):
     for j,x in enumerate(xs):track(x-343,594,686,1-u,j)
   elif m==4:
    rect(0,0,1920,1080,pearl,0,a)
    with alpha(a):
     for j in range(2):
      y=715+j*48+u*170;track(185,y,1550,.78,j)
     for i in range(55):line(190+i*28,y+48,190+i*28,y+59+9*(i%5==0),gray,2)
     line(270+1220*u,y-61,270+1220*u,y+68,B,3)
   else:
    rect(0,0,1920,1080,pearl,0,a)
    with alpha(a):
     if m==7:
      for j in range(6):circ(960,488,118+8*j,'9eafc4',.66,2)
     else:
      for d in [-1,1]:glass(960+d*u*447-(38+320*u),236,76+640*u,540,t)
if __name__=='__main__' and len(sys.argv)>1:
 mode=sys.argv[1]
 if mode=='thumb':
  q=surface(1920,1080);frame(5250,q,True);q.makeImageSnapshot().save('output/Intel_vs_AMD_Thumbnail.png',k.kPNG);quit()
 if mode=='draft':w=960;frames=[int(60*(a+(b-a)*m/34)) for a,b in zip(cuts,cuts[1:]) for m in range(34)]
 elif mode=='stills':w=960;frames=[round(float(t)*60) for t in sys.argv[2:]]
 else:w=1920;frames=range(int(sys.argv[2]),int(sys.argv[3]))
 q=surface(w,w*9//16);buf=np.zeros((w*9//16,w,4),np.uint8)
 for f in frames:
  frame(f,q)
  if mode=='stills':q.makeImageSnapshot().save(f'previews/s{f:04}.jpg',k.kJPEG,94)
  else:
   q.readPixels(k.ImageInfo.MakeN32Premul(w,w*9//16),buf,4*w,0,0);sys.stdout.buffer.write(buf)
