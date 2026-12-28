import {desk} from './desk.js'
const {sin,cos,PI}=Math
const clamp=x=>Math.min(1,Math.max(0,x))
const smooth=x=>(x=clamp(x),x*x*(3-2*x))
const ramp=(v,a,b)=>smooth((v-a)/(b-a))
// A tiny star leaves the pet's hands, sweeps around her and plants the desk.
// The desk itself is procedural, so feet and top land before the writing loop.
export function magic(ctx,id,u){
 const tint=['#b398e3','#ef8759','#b38ae8','#6eb99e'][id]||'#ed9620'
 const soft=['#f6eafa','#ffe9d7','#f0e7ff','#e2f6ed'][id]||'#ffeaaf'
 function star(x,y,r,a,fill,angle=0,heart=false){
  if(r<.1||a<.006)return
  ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.scale(r/20,r/20)
  ctx.globalAlpha=clamp(a);ctx.lineJoin='round'
  const p=new Path2D(heart?'M0 17C-44 -13 -11 -26 0 -10C11 -26 44 -13 0 17Z':'M0 -22Q4 -5 18 0Q3 4 0 22Q-3 4 -18 0Q-4 -5 0 -22Z')
  ctx.lineWidth=6;ctx.strokeStyle='#fffdf6';ctx.fillStyle=fill;ctx.stroke(p);ctx.fill(p)
  ctx.restore()
 }
 function halo(x,y,r,c){
  const grad=ctx.createRadialGradient(x,y,0,x,y,r)
  grad.addColorStop(0,c);grad.addColorStop(1,'#ffebbd00')
  ctx.fillStyle=grad;ctx.fillRect(x-r,y-r,r*2,r*2)
 }
 const power=ramp(u,.02,.15)-ramp(u,.38,.57)
 function wand(){
  if(!power)return
  let v=ramp(u,.065,.46)
  const pos=t=>[256+202*sin(t*2*PI),361-76*sin(t*PI*1.8)+55*t-14*sin(t*PI)]
  const [x,y]=pos(v)
  ctx.save()
  ctx.lineCap='round'
  for(let i=21;i>=1;i--){
   let f=1-i/23,a=pos(clamp(v-i*.01)),b=pos(clamp(v-(i-1)*.01))
   ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b)
   ctx.globalAlpha=power*f
   ctx.strokeStyle='#fffbed';ctx.lineWidth=11*f;ctx.stroke()
   ctx.strokeStyle=i%4?'#ffcd66':tint;ctx.lineWidth=5*f;ctx.stroke()
  }
  ctx.globalAlpha=power;halo(x,y,66,'#ffe593ee')
  star(x,y,33*power,power,'#ffd66c',v*PI*2)
  ctx.restore()
 }
 const open=ramp(u,.255,.515)
 const kick=sin(PI*clamp((u-.32)/.205))
 const size=open+.045*kick
 const sit=ramp(u,.33,.76)
 const drop=id<0?0:134*sit
 const lift=id<0?64*kick:134-drop
 function tinyDesk(){
  if(size<.004)return
  ctx.save()
  ctx.translate(256,540-lift+38*(1-open)-12*kick)
  ctx.rotate(-.108*(1-open))
  ctx.scale((id<0?1.09:.645)*size,(id<0?1.09:.54)*size);ctx.translate(-360,-462)
  desk(ctx,id,true)
  ctx.restore()
 }
 function effects(){
  if(!u||u>=1)return
  ctx.save()
  wand()
  const impact=ramp(u,.365,.526)-ramp(u,.576,.753)
  if(impact>0){
   // A little cloud hides the change from standing to sitting.
   for(let n=0;n<12;n++){
    const x=256+(n-5.5)*(22+12*ramp(u,.46,.75))
    const y=482-lift+sin(n*4.3)*13-32*ramp(u,.59,.81)
    const radius=impact*(40+8*cos(n*3.8))
    ctx.globalAlpha=.96*impact
    const plume=ctx.createRadialGradient(x,y,0,x,y,radius*1.27)
    plume.addColorStop(0,'#fffcf2');plume.addColorStop(.68,n%3?'#fff9e9':soft)
    plume.addColorStop(1,soft+'00')
    ctx.fillStyle=plume
    ctx.fillRect(x-radius*1.3,y-radius*1.3,radius*2.6,radius*2.6)
   }
  }
  for(let i=0;i<19;i++){
   let f=clamp((u-.31-(i%5)*.043)/(.42+.084*(i%3)))
   const s=i%2?1:-1,a=sin(PI*f)
   const x=256+s*(42+(90+(i*17)%114)*(1-(1-f)**2))
   const y=443-(108+(i*53)%251)*Math.sin(f*2.12)+28*f
   star(x,y,(11+(i*7)%12)*a,a,[tint,'#ffd66b','#ff9fa8'][i%3],s*(f-.53)*1.5,i%5===0)
  }
  ctx.restore()
 }
 return {tinyDesk,effects,lift,drop,size,sit}
}
