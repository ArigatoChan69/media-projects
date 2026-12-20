import fs from 'node:fs';
import {cubicBezier,interpolate} from 'motion';
const read=name=>JSON.parse(fs.readFileSync('data/'+name+'.json'));
const t=read('timeline'), path=read('camera_paths'), circuit=read('electrical_data');
const enter=cubicBezier(.18,.76,.22,1);
let output='';
for(let i=0;i<t.frames;i++){
 const [shot,f,d,pathT]=path[i];
 const r=interpolate([0,48,d-22,d],[0,1,1,0],{ease:enter})(f);
 const e=enter(Math.min(1,f/62));
 output+=[shot,f,d,pathT,r,e,...circuit.ac[i%600]].join(' ')+'\n';
}
fs.writeFileSync('data/motion.tsv',output);
