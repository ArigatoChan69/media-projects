from pathlib import Path
import subprocess as sp,sys
def sheets(f):
 base=Path('quality-control')
 vert='Vertical' in f
 tag='portrait' if vert else 'master'
 cuts=[240,480,720,960,1380,1740,2100,2400]
 close=sorted(set([x+y for x in cuts for y in [-16,-4,-1,0,4,16]]))
 detail=list(range(480,730,10))+list(range(960,1400,20))+list(range(1700,1920,10))+list(range(2070,2190,10))+list(range(2340,2460,10))
 def select(xs):return '+'.join('eq(n,'+str(i)+')' for i in xs)
 def tile(name,xs,columns,width):
  h=(len(xs)+columns-1)//columns
  return (f"[{name}]select='{select(xs)}',scale={width}:-2:flags=lanczos,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='%{chr(123)}eif\\:round(t*60)\\:d{chr(125)}':x=3:y=h-th-3:fontsize=13:fontcolor=white:box=1:boxcolor=black@0.68,tile={columns}x{h}:padding=3:color=gray[{name}o]",['-map','['+name+'o]','-frames:v','1','-q:v','2',str(base/(tag+'-'+name+'.jpg'))])
 groups=[tile('seconds',range(30,2700,60),9 if vert else 5,165 if vert else 352),tile('seams',close,6,187 if vert else 292),tile('motion',detail,9,139 if vert else 246)]
 fc='[0:v]split=3[seconds][seams][motion];'+';'.join(a[0] for a in groups)
 sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',f,'-filter_complex',fc,*sum([a[1] for a in groups],[])],check=True)
for f in sys.argv[1:]:sheets(f)
