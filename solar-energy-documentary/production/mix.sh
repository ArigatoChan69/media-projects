#!/bin/bash
set -e
ffmpeg -y -v error -i audio/narration/voice.flac -i audio/music/meridian.flac -i audio/sfx/foley.flac -filter_complex '[0]pan=stereo|c0=c0|c1=c0,acompressor=threshold=0.16:ratio=2:attack=9:release=120:makeup=1.24[v];[v][1][2]amix=inputs=3:normalize=0:weights=1 0.79 0.85,afade=in:d=0.5,afade=out:st=298.9:d=1.1' -ar 48000 -c:a flac /var/tmp/sun/sum.flac
ffmpeg -hide_banner -i /var/tmp/sun/sum.flac -af loudnorm=I=-14:TP=-1.65:LRA=9:print_format=json -f null - 2>qa/prelevel.log
F=$(python - <<'PY'
import json
x=open('qa/prelevel.log').read();m=json.loads(x[x.rindex('{'):x.rindex('}')+1])
print('loudnorm=I=-14:TP=-1.65:LRA=9:linear=true:print_format=json:'+':'.join('measured_'+k+'='+m['input_'+k.lower()] for k in ['I','TP','LRA','thresh'])+':offset='+m['target_offset'])
PY
)
ffmpeg -hide_banner -y -i /var/tmp/sun/sum.flac -af "$F,aresample=48000,atrim=end_sample=14400000" -c:a flac -sample_fmt s16 audio/mix.flac 2>qa/loudnorm.log
