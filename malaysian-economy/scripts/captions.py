from PIL import ImageFont
import json
C=json.load(open('timeline/words.json'))
f=ImageFont.truetype('assets/InterDisplay-ExtraBold.otf',67)
def stamp(x):
 n=round(x*100);return f'0:{n//6000:02}:{n//100%60:02}.{n%100:02}'
with open('subtitles/mobile.ass','w') as out:
 print("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,Inter Display ExtraBold,79,&H00FFFFFF,&H00FFFFFF,&H00140E07,&H90000000,0,0,0,0,100,100,0,0,1,4,3,5,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text""",file=out)
 for item in C:
  w=[x[0].replace('ron','RON').replace('budi','BUDI') for x in item['words']]
  times=[round(1000*(x[1]-item['start'])) for x in item['words']]+[9999]
  split=-1
  if f.getlength(' '.join(w))>800:split=min(range(1,len(w)),key=lambda k:max(f.getlength(' '.join(v)) for v in (w[:k],w[k:])))
  line=r'{\move(505,1422,505,1400,0,165)\fscx85\fscy85\t(0,98,\fscx105\fscy105)\t(98,180,\fscx100\fscy100)}'
  if 42<item["start"]<52 or 88<item["start"]<96:line=line.replace("1422","1440").replace("1400","1418")
  if any(x in w for x in ["penengah","inflasi","ringgit"]): line=line.replace("105","107")
  for i,s in enumerate(w):
   if i:line+=r'\N' if i==split else ' '
   line+=r'{\1c&HFFFFFF&\t(%d,%d,\1c&H26CFFF&)\t(%d,%d,\1c&HFFFFFF&)}'%(times[i],times[i]+22,times[i+1],times[i+1]+22)+s
  print('Dialogue: 0,'+stamp(item['start'])+','+stamp(item['end'])+',Main,,0,0,0,,'+line,file=out)
