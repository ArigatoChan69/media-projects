import subprocess as sp,json,sys
def process(src,dst,stem,target):
 cfg='loudnorm=I='+str(target)+':TP=-1.7:LRA=8:print_format=json'
 def ff(cmd,name):
  log=sp.run(['ffmpeg','-hide_banner','-nostats','-y','-i',src,'-af',cmd,'-ar','48000',*name],stderr=sp.PIPE,check=True).stderr.decode()
  q=json.loads(log[log.rfind('{'):log.rfind('}')+1]);print(q)
  json.dump(q,open('quality-control/'+stem+('1' if cmd==cfg else '2')+'.json','w'),indent=2)
  return q
 before=ff(cfg,['-f','null','-'])
 ff(cfg+':linear=true:measured_I={input_i}:measured_LRA={input_lra}:measured_TP={input_tp}:measured_thresh={input_thresh}:offset={target_offset}'.format(**before),['-c:a','pcm_s24le',dst])
process('intermediate/raw.wav','assets/audio/mix.wav','mix',-14)
process('intermediate/sting.wav','assets/audio/sting.wav','sting',-17)
