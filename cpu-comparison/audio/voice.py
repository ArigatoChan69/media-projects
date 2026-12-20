import numpy as np, soundfile as sf, os,json
from kokoro_onnx import Kokoro
lines=[
(.46,3,'Ten cores. Twelve threads.'),
(3,5.96,'Which processor actually performs better?'),
(6.38,10.32,'Meet the Intel Core Ultra 5 225F,'),
(10.4,13.94,'and the AMD Ryzen 5 7500F.'),
(14.25,18.86,'Intel pairs six performance cores with four efficient cores.'),
(19.04,24.7,'Each of AMD’s six Zen 4 cores handles two threads at once.'),
(25.38,29.94,'In Cinebench, Intel leads by about nineteen percent.'),
(30.8,34.55,'In V-Ray, the gap narrows to eleven percent.'),
(34.74,36.96,'Both are CPU rendering tests.'),
(37.68,41.58,'What happens when the scene gets more complex?'),
(41.82,45.41,'Intel leads in all three Blender benchmarks.'),
(45.54,48.96,'But look how close the two get in Classroom.'),
(49.36,51.86,'Gaming changes the picture.'),
(52,57.9,'Across twelve games, TechSpot found Ryzen thirteen percent faster at medium settings.'),
(58.16,61.74,'At ultra, that lead drops to nine percent.'),
(62.26,66.26,'Both chips carry a sixty-five watt rating.'),
(66.55,70.84,'Neither rating tells you what your system draws from the wall.'),
(71.29,73.49,'Which one lasts longer?'),
(73.7,77.45,'Cooling, power quality, and system settings all matter.'),
(77.57,80.99,'We lack long-term evidence to name a winner.'),
(81.28,84.41,'For these rendering tests, Intel leads.'),
(84.55,86.86,'For these games, AMD.'),
(87.02,89.49,'Choose for your workload.')]
k=Kokoro('audio/kokoro-v1.0.int8.onnx','audio/voices-v1.0.bin')
v=np.load('audio/voices-v1.0.bin')
voice=v['am_michael']*.72+v['am_fenrir']*.28
for i,(a,b,s) in enumerate(lines):
 text=s.replace('5 225F','five, two twenty five F').replace('5 7500F','five, seventy five hundred F').replace('4 cores','four cores').replace('Cinebench','Cinna bench').replace('TechSpot','Tech Spot')
 path=f'audio/vo{i:02}.wav'
 if not os.path.exists(path):
  x,sr=k.create(text,voice=voice,speed=.96,lang='en-us')
  nz=np.where(abs(x)>.004)[0];x=x[max(0,nz[0]-1200):nz[-1]+2300]
  sf.write(path,x,sr)
 d=sf.info(path).duration
 print(i,round(d,2),round(d/(b-a),2),s,flush=True)
json.dump(lines,open('data/cues.json','w'),indent=2)
