import * as T from 'three'
// Project the silhouette and cap rings of a rack of 20 one-litre measures.
const cam=new T.PerspectiveCamera(35,9/16,.1,100), V=T.Vector3;
const bottles=[]
for(let j=0;j<4;j++)for(let i=0;i<5;i++)bottles.push(new V((i-2)*1.04,0,(j-1.5)*1.04))
export function rack(c,u,t,focus=0){
 const yaw=.3+u*.66+focus*1.5,d=focus?17.8:18.5
 cam.position.set(d*Math.sin(yaw),8+u*4,d*Math.cos(yaw));cam.lookAt(0,0,0);cam.updateMatrixWorld()
 function proj(v){let p=v.clone().project(cam);return [510+p.x*540,865-p.y*960,p.z]}
 let all=bottles.map((v,i)=>[...proj(v),v,i]).sort((a,b)=>b[2]-a[2])
 for(let [x,y,z,v,i] of all){
  const [X,Y]=proj(v.clone().add(new V(0,1,0))),r=(y-Y)*.48,h=(y-Y)*1.72,ry=r*cam.position.y/Math.hypot(d,cam.position.y)
  let a=Math.min(1,Math.max(.015,(t-i*.028)*2.5)),f=1-(1-a)**3
  c.save();c.translate(x,y+h*.55); c.scale(1,.995)
  function ellipse(yy,rr,col){c.fillStyle=col;c.beginPath();c.ellipse(0,yy,r*rr,ry*rr,0,0,Math.PI*2);c.fill()}
  ellipse(7,1.12,'#0008')
  function tube(top,bottom,colors,cap){
   let g=c.createLinearGradient(-r,0,r,0);colors.forEach((s,j)=>g.addColorStop([0,.08,.18,.22,.47,.82,.95,1][j],s))
   c.fillStyle=g;c.beginPath();c.ellipse(0,bottom,r,ry,0,0,Math.PI);c.lineTo(-r,top);c.ellipse(0,top,r,ry,0,Math.PI,2*Math.PI);c.closePath();c.fill();ellipse(top,1,cap)
  }
  tube(-h,0,['#92acb6','#385268','#556d7b','#dae8ec','#263c4c','#0c1926','#5a7784','#142632'],'#90a6af')
  tube(-h*.94*f,0,['#7e4206','#bf6502','#ffda61','#fff3ab','#ffb507','#d27800','#fbb400','#824103'],'#ffda55')
  ellipse(-h,1,'#ecf5f6aa');ellipse(-h,.94,'#23394566');ellipse(-h,.88,f>.98?'#ffd658':'#172a3444')
  c.fillStyle='#fff9';for(let k=1;k<10;k++)c.fillRect(-r*.66,-h*k/11+ry*.66,k%5?9:19,2)
  c.restore()
 }
}
