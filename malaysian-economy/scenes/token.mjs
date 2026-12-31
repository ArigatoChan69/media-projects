import * as T from '../node_modules/three/build/three.module.js'
const cam=new T.PerspectiveCamera(34,9/16,.1,60), V=T.Vector3, geom=new T.CylinderGeometry(1,1,.115,96),mesh=new T.Mesh(geom)
const ring=Array.from({length:96},(_,i)=>new V().fromBufferAttribute(geom.attributes.position,i))
export function coin(c,t,y,size,label='100'){
 cam.position.set(0,0,5.8);cam.lookAt(0,0,0);cam.updateMatrixWorld()
 mesh.rotation.set(1.46+.16*Math.sin(t*1.9),0,.78*Math.cos(t*1.57),'XYZ')
 mesh.updateMatrixWorld()
 const pr=v=>{let p=v.clone().applyMatrix4(mesh.matrixWorld).project(cam);return [p.x*size*.97,-p.y*size*1.73]}
 const pt=(i,s,h)=>pr(new V(ring[i].x*s,h,ring[i].z*s))
 function face(s,h,color){c.beginPath();ring.forEach((v,i)=>c.lineTo(...pt(i,s,h)));c.closePath();c.fillStyle=color;c.fill()}
 c.save();c.translate(510,y+15*Math.sin(3*t));c.shadowColor='#0009';c.shadowBlur=28;c.shadowOffsetY=30;face(1,-.057,'#71420b');c.shadowColor='transparent'
 for(let i=0;i<96;i++){let k=(i+1)%96;c.fillStyle='hsl(39 87% '+(27+20*Math.sin(i*.21+t)+i%2*20)+'%)';c.beginPath();for(let q of [pt(i,1,.057),pt(i,1,-.057),pt(k,1,-.057),pt(k,1,.057)])c.lineTo(...q);c.fill()}
 let x=size*.36*Math.cos(t*2),g=c.createLinearGradient(x-size,-size*.6,x+size,size*.5);['#905207','#ffbe29','#fff9b6','#e3970c','#ffeb81','#a35d06'].forEach((col,i)=>g.addColorStop(i/5,col))
 face(1,.057,g);face(.953,.058,'#a36912');face(.936,.059,g)
 for(let i=0;i<96;i++){c.beginPath();c.moveTo(...pt(i,.89,.061));c.lineTo(...pt(i,i%4?.855:.795,.061));c.strokeStyle='#673500aa';c.lineWidth=3;c.stroke()}
 let O=pr(new V(0,.064,0)),X=pr(new V(.1,.064,0)),Y=pr(new V(0,.064,.1));c.transform((X[0]-O[0])/10,(X[1]-O[1])/10,(Y[0]-O[0])/10,(Y[1]-O[1])/10,...O)
 c.textAlign='center';c.textBaseline='middle'
 for(let d of [1,0]){c.fillStyle=d?'#fff4a9':'#653804';c.font='23px Title';c.fillText('RM',0,-38+d);c.font='65px Title';c.fillText(label,0,10+d,142);c.font='10px Small';c.fillText('KUASA BELI',0,54+d)}
 c.restore()
}
