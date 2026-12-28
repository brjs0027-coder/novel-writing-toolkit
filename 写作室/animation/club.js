import {study} from './seated.js'
import {bindDoll} from './doll.js'
import {catAtRest,catAtDesk} from './ayan.js'
import {magic} from './summon.js'
import {paperCurtain} from './curtain.js'
import {greetingHand} from './greeting.js'

// Only the deployment can set the identity. Keep this compatible with older
// running services, which identify every Ollama model as GPT.
function identity(spec){
 const fixed={codex:'GPT',openai:'GPT',claude:'Claude',gemini:'Gemini'}
 if(Object.hasOwn(fixed,spec.host))return fixed[spec.host]
 const family=(spec.model||'').toLowerCase().split('/').pop().split(':')[0]
 if(spec.host==='antigravity'||spec.host==='ollama'){
  if(/^(?:openai[-_.])?(gpt|chatgpt|codex)(?:$|[-_.0-9])/.test(family))return 'GPT'
  if(/^(?:anthropic[-_.])?claude(?:$|[-_.0-9])/.test(family))return 'Claude'
  if(/^(?:google[-_.])?gemini(?:$|[-_.0-9])/.test(family))return 'Gemini'
  return spec.host==='antigravity'?'Gemini':'Local'
 }
 return 'Local'
}
const sin=Math.sin,cos=Math.cos,pi=Math.PI,clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x))
const ease=x=>clamp(x)**2*(3-2*clamp(x))
const working=m=>m==='read'||m==='write'
function makeWritingPet(canvas,host,exportRaw=false){
 const actor=identity(host),k=['GPT','Claude','Gemini'].indexOf(actor)
 const ctx=canvas.getContext('2d',{alpha:true}),local=k<0
 const images=(local?['mark.svg','mark.svg#at-desk','mark.svg#read']:['pet-idle.png','pet-play.png','pet-hello.png','pet-work.png']).map(name=>{
  const image=new Image()
  if(actor!=='GPT'||exportRaw){image.src='/'+name;return image}
  // Match the dragon's porcelain highlights and faint lilac folds in Sprites.cs.
  // Decode each texture once. Keep the original art, warm skin, eyes and props intact.
  const texture=document.createElement('canvas')
  image.onload=()=>{
   texture.width=image.naturalWidth;texture.height=image.naturalHeight
   const g=texture.getContext('2d')
   g.drawImage(image,0,0)
   const work=name==='pet-work.png',x=work?549:418,w=work?450:420
   const patch=g.getImageData(x,0,w,texture.height),d=patch.data
   for(let i=0;i<d.length;i+=4){
    const r=d[i],green=d[i+1],b=d[i+2]
    if(!d[i+3]||green<45||r<=green||b-green< -5)continue
    const amount=Math.min(1,(green-45)/50,(b-green+5)/8,(75-(Math.max(r,b)-green))/20,(r-green)/9)
    if(amount<=0)continue
    const v=(3*r+3*green+2*b)/8+.12*(r-green)
    const mid=clamp((v-130)/82),light=clamp((v-205)/46)
    const ivory=Math.min(255,v+21*mid-19*light)
    d[i]=r+amount*(ivory-r)
    d[i+1]=green+amount*(ivory-9+4*mid+4*light-green)
    d[i+2]=b+amount*(ivory+12-6*mid-7*light-b)
   }
   g.putImageData(patch,x,0)
   texture.complete=true;texture.naturalWidth=texture.width
  }
  image.src='/'+name
  return texture
 })
 const artist=local?null:study(k,images[3])
 const previous=document.createElement('canvas'),fresh=document.createElement('canvas')
 for(const surface of [previous,fresh]){surface.width=canvas.width;surface.height=canvas.height}
 let fade=1,lastPose='',ink=0,joyTime=0,lean=0,impulse=0,tilt=0,land=20,touch=0
 // Track the visible eye line, not the bounding box of hair, props or the page.
 // An interrupted action starts at the current height, never the previous goal.
 const anchor=pose=>local?206:pose==='rest'?324:pose==='snack'?304:pose==='read'?336:pose==='write'?340:206
 let eyeY=206,fromY=206,toY=206,poseGoal='',progress=1,span=.5
 function settlePose(goal,dt,snap,desk,drop){
  let prior=lastPose
  if(snap||!prior||desk){
   eyeY=desk?206+drop:anchor(goal)
   fromY=toY=eyeY
   poseGoal=lastPose=goal;progress=fade=1
   return
  }
  if(goal!==poseGoal){
   poseGoal=goal
   fromY=eyeY;toY=anchor(goal)
   const big=Math.abs(fromY-toY)>32
   span=big?(goal==='drag'?.255:.52):.16
   progress=0
  }
  progress=clamp(progress+dt/span)
  eyeY=fromY+(toY-fromY)*ease(progress)
  const seated=Math.abs(fromY-toY)>32
  if(!seated||progress>=.5)lastPose=goal
  if(prior!==lastPose){
   // At the bottom of a blink the incoming pose already has the same
   // eye line. A dissolve here would briefly draw both faces and both legs.
   if(seated){fade=1;return}
   const storage=previous.getContext('2d')
   storage.clearRect(0,0,previous.width,previous.height)
   storage.drawImage(canvas,0,0)
   fade=0
  }
  fade=clamp(fade+dt/.125)
 }
 function blendFrame(){
  if(fade>=1)return
  const g=fresh.getContext('2d')
  g.clearRect(0,0,fresh.width,fresh.height);g.drawImage(canvas,0,0)
  const w=ease(fade)
  ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,canvas.width,canvas.height)
  ctx.globalAlpha=1-w;ctx.drawImage(previous,0,0)
  ctx.globalCompositeOperation='lighter';ctx.globalAlpha=w
  ctx.drawImage(fresh,0,0)
  ctx.restore()
 }
 const doll=local?null:bindDoll(k,images)
 let t=0,age=0,base='idle',kind='idle',last=0,playing=true,wasReady=false
 let mouseX=0,mouseY=0,mx=0,my=0,hover=-100,dragging=false
 let gesture='',until=0,deskLevel=0,fromWork=false,workPose='write',manual=false
 let idleTime=0,delay=local?12:[6,9,6][k],count=0
 const loaded=()=>images.every(a=>a.complete&&a.naturalWidth)
 function aim(x,y){
  mouseX=clamp(x,-1,1);mouseY=clamp(y,-1,1);hover=t

 }
 function select(next){
  if(kind===next)return
  if(working(next)&&next!==workPose){workPose=next;ink=0}
  fromWork=working(kind);kind=next;age=0
 }
 function setScene(mode){
  if(base!==mode){base=mode;idleTime=0
   if(mode!=='idle'){gesture='';manual=false}
  }
 }
 function perform(mode,duration=2.3,force=false){
  if(!force&&working(base)){
   if(mode==='pet'||mode==='cheer')touch=1
   return false
  }
  gesture=mode;manual=force;until=t+duration;idleTime=0
  return true
 }
 function react(type){
  if(type==='error'){perform('think',2.7,true);return}
  if(type==='done'){perform('cheer',2.15,true);return}
  perform(kind==='rest'?'cheer':'pet',1.65)
 }
 function modeAt(dt){
  if(gesture&&t>=until){gesture='';manual=false}
  if(!gesture&&base==='idle'&&!dragging){
   idleTime+=dt
   if(idleTime>delay){
    const cycles=[['wonder','savor','think','wonder','pet','savor','rest','snack'],
                  ['savor','wonder','snack','savor','think','wonder','rest','pet'],
                  ['wonder','savor','pet','wonder','snack','savor','think','rest'],['pet','rest']]
    let next=cycles[local?3:k][count%cycles[local?3:k].length];count++
    const accent=next==='wonder'||next==='savor'
    perform(next,accent?3:next==='rest'?8:next==='snack'?4.8:2.3)
    delay=local?19:9+((count*5+4*k)%9)
   }
  }
  select(dragging?'drag':gesture||base)
 }
 function shadow(y,w){
  ctx.save();ctx.translate(256,y);ctx.scale(w,13)
  const grad=ctx.createRadialGradient(0,0,0,0,0,1)
  grad.addColorStop(0,'#82583244');grad.addColorStop(1,'#83512f00')
  ctx.fillStyle=grad;ctx.fillRect(-1,-1,2,2);ctx.restore()
 }
 // Both accents return to the exact idle pose and velocity before the
 // three-second seam. The shoulders and soles stay put throughout.
 function drift(t){
  const f=clamp((t-.18)/2.62)
  return {f,weight:ease(f*4)*ease((1-f)*4),side:k===1?-1:1}
 }
 function curiosity(){
  const {f,weight,side}=drift(age)
  if(weight<.001)return
  ctx.save()
  ctx.globalAlpha=weight;ctx.lineCap='round';ctx.lineJoin='round'
  const trail=(phase)=>{
   const wave=sin(phase*pi*2)
   return [256+side*(166+22*wave),251-143*phase+16*sin(phase*3.45*pi)]
  }
  for(let j=1;j<5;j++){
   let [x,y]=trail(f-j*.019)
   ctx.fillStyle=['#abedff','#ffa878','#ffceb6'][k];ctx.beginPath()
   ctx.arc(x,y,(5-j)*.92,0,pi*2);ctx.fill()
  }
  ctx.translate(...trail(f));ctx.rotate(.2*sin(f*4*pi))
  ctx.shadowColor=['#73beff','#ffb57f','#ffe08f'][k];ctx.shadowBlur=7
  if(k===0){
   // A six-point snow crystal.
   ctx.strokeStyle='#518dcd';ctx.lineWidth=6
   const shape=new Path2D('M0 0V-21M-6 -17L0 -11L6 -17')
   for(const [c,w] of [['#5b96d1',6],['#e9ffff',3]]){
    ctx.strokeStyle=c;ctx.lineWidth=w
    for(let j=0;j<6;j++){ctx.stroke(shape);ctx.rotate(pi/3)}
   }
  }else if(k===1){
   // Butterfly wings shut together but the body remains in front.
   for(let j of [-1,1]){
    ctx.save();ctx.scale(j*(.71+.29*cos(13.8*age)),1)
    const wing=new Path2D('M0 1C16 -33 35 -21 16 -1C26 14 8 23 0 1')
    ctx.strokeStyle='#fdfff4';ctx.lineWidth=4
    ctx.fillStyle='#f88967';ctx.stroke(wing);ctx.fill(wing)
    ctx.fillStyle='#ffdf83';ctx.beginPath();ctx.ellipse(11,-8,5,3,-.87,0,pi*2);ctx.fill()
    ctx.restore()
   }
   ctx.strokeStyle='#975545';ctx.lineWidth=3
   ctx.stroke(new Path2D('M0 6V-5M-5 -10L0 -4L5 -10'))
  }else{
   const star=new Path2D('M0 -20L7 -8L20 -6L11 5L13 18L0 12L-13 18L-11 5L-20 -6L-7 -8Z')
   ctx.lineWidth=5;ctx.strokeStyle='#fff9db';ctx.fillStyle='#ffc466';ctx.stroke(star);ctx.fill(star)
   ctx.fillStyle='#714c75';for(const s of [-1,1]){ctx.beginPath();ctx.arc(s*5,0,2,0,pi*2);ctx.fill()}
  }
  ctx.restore()
 }
 function delight(){
  const {f,weight,side}=drift(age)
  if(weight<.001)return
  const heart=new Path2D('M0 13C-29 -7 -9 -19 0 -8C9 -19 29 -7 0 13')
  for(let n=0;n<3;n++){
   const p=clamp(f*1.68-n*.25)
   if(!p||p>=1)continue
   ctx.save()
   ctx.globalAlpha=weight*sin(p*pi)
   const scale=.67+.45*sin(p*pi)
   ctx.translate(256+side*(146+26*sin(p*4.4+n*.8)),256-160*p)
   ctx.scale(scale,scale);ctx.rotate(-.3+sin(5*p)*.5)
   ctx.strokeStyle='#fff7f0';ctx.lineWidth=4
   ctx.fillStyle=['#89c7f9','#ff906e','#db99df'][k];ctx.stroke(heart);ctx.fill(heart)
   ctx.restore()
  }
 }
 function decorate(){
  if(!local&&kind==='wonder')curiosity()
  if(!local&&kind==='savor')delight()
  ctx.save();ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round'
  if(kind==='rest'||kind==='think'){
   const sleep=kind==='rest'
   for(let n=0;n<3;n++){
    const f=(t*.55+n/3)%1
    ctx.globalAlpha=sin(f*pi);ctx.font='bold '+(sleep?23+f*18:36)+'px Georgia'
    const x=sleep?340+36*f:370+26*n,y=sleep?231-f*87:99-8*sin(5*t-n)
    ctx.lineWidth=5;ctx.strokeStyle='#fff6ed';ctx.fillStyle=sleep?'#75638b':'#c0885f'
    ctx.strokeText(sleep?'z':'•',x,y);ctx.fillText(sleep?'z':'•',x,y)
   }
  }
  if(kind==='cheer'||kind==='pet'||kind==='snack'){
   const heart=kind!=='cheer'
   for(let n=0;n<5;n++){
    const f=(age*.88+.23*n)%1
    ctx.save();ctx.globalAlpha=sin(pi*f)
    ctx.translate(256+(n%2?1:-1)*(117+71*f),eyeY+10-156*f+30*sin(4*n))
    ctx.rotate(.21*cos(t*4+n));const r=(1-.45*f)*(n%2?1.18:.89)
    ctx.scale(r,r)
    const p=new Path2D(heart?'M0 11Q-24 -4 -11 -12Q-5 -15 0 -8Q8 -17 14 -9Q21 -2 0 11':'M0 -18Q2 -3 13 0Q2 2 0 18Q-3 2 -13 0Q-2 -2 0 -18')
    ctx.strokeStyle='#fff7e8';ctx.lineWidth=4;ctx.fillStyle=heart?'#f191a0':'#f5b143';ctx.stroke(p);ctx.fill(p)
    ctx.restore()
   }
  }
  ctx.restore()
 }

 function wavingRow(m){return m==='pet'?4:m==='cheer'?1:m==='rest'?2:m==='snack'?3:0}
 function draw(dt,snap=false,poseAt=null){
  if(!loaded())return
  wasReady=true;t+=dt;age+=dt;modeAt(dt)
  const atDesk=working(kind),factor=1-Math.exp(-dt*6)
  const looking=clamp(2.1-(t-hover))
  mx+=(mouseX*looking-mx)*factor;my+=(mouseY*looking-my)*factor
  const work=atDesk?1:0
  deskLevel=poseAt??(snap?work:clamp(deskLevel+(work?dt/1.5:-dt/1.05)))
  // Let the knees finish straightening before the desk starts to open.
  if(!snap&&poseAt==null&&atDesk&&deskLevel<.28&&eyeY>207&&!working(lastPose)){
   deskLevel=Math.min(.2,deskLevel)
  }
  const u=deskLevel,fx=u>0&&u<1?magic(ctx,k,u):null
  const visible=u>=.545
  const entering=u>0&&u<1
  const pose=visible?workPose:entering?'idle':kind
  // Desk entry and exit have their own prescribed path. Briefly resolve a
  // sleeping pose before starting it, so opening a book cannot teleport her.
  const deskMotion=entering&&(u>.28||working(lastPose)||!lastPose||Math.abs(eyeY-206)<1)
  settlePose(pose,dt,snap||poseAt!=null,deskMotion,fx?.drop||0)
  const sitting=lastPose==='rest'||lastPose==='snack'
  const row=lastPose==='drag'?5:wavingRow(lastPose)
  const tuck=!visible&&!local?clamp(eyeY-anchor(lastPose),-64,75):0
  const blink=deskMotion?ease((u-.46)/.08):Math.abs(toY-fromY)>40?sin(pi*progress)**8:0
  touch*=Math.exp(-dt*3.6)
  land+=dt
  if(visible)ink+=dt
  if(local&&entering&&atDesk)ink=.4
  if(!u)ink=0
  let remaining=dt
  while(remaining>0){
    const h=Math.min(remaining,1/90)
    impulse+=((lean-tilt)*152-18*impulse)*h
    tilt+=impulse*h
    lean*=Math.exp(-h*7)
    remaining-=h
  }
  // One short, soft knee flex on release. The torso never bounces twice.
  const cushion=land<.22?2.4*sin(pi*land/.22)**2:0
  ctx.setTransform(canvas.width/512,0,0,canvas.height/576,0,0)
  ctx.clearRect(0,0,512,576)
  const happy=lastPose==='cheer'&&!entering
  // Start the action when she is actually upright, including after the desk
  // has folded away. One arc with zero velocity at takeoff and landing.
  joyTime=happy&&kind==='cheer'&&Math.abs(eyeY-206)<1?joyTime+dt:0
  const arc=sin(pi*clamp((joyTime-.245)/.51))**2
  const jump=happy?14*arc:0
  if(!dragging&&kind!=='drag')shadow(543,visible?158:sitting?136:108+50*(fx?.size||0))
  ctx.save()
  if(visible){
   ctx.translate(0,-(fx?.lift||0))
   if(!local)artist.draw(ctx,{t,age:ink,read:workPose==='read',mx,my,pat:touch*sin(pi*touch)})
   else catAtDesk(ctx,images[workPose==='read'?2:1],ink,workPose==='read',u)
  }else{
   ctx.translate(256,526-jump)
   if(lastPose==='drag'){ctx.translate(0,-410);ctx.rotate(tilt+.06*sin(age*4.71));ctx.translate(0,410)}
   ctx.translate(-256,-526)
   if(local)catAtRest(ctx,images[0],t,lastPose)
   else doll(ctx,row,{t,age,mx,my,kind:lastPose,drop:tuck+cushion,arc,blink,sleepTurn:!entering&&(poseGoal==='rest'||fromY===324)})
  }
  ctx.restore()
  if(!visible)fx?.tinyDesk()
  fx?.effects()
  if(!u&&lastPose===kind)decorate()
  blendFrame()
 }
 const curtain=paperCurtain(canvas,()=>playing&&loaded(),()=>{
  if(!wasReady)draw(0,true)
  last=0
  const hand=!local&&deskLevel===0&&['idle','think','pet','wonder','savor'].includes(lastPose)
  return {k,eyeY,other:!hand,palm:local?null:greetingHand(k,images),
   greet:!local?(g,p,drop)=>doll(g,4,{t:t+p*2.24,age:p,mx:-.52+.9*ease((p-.26)/.12),my:.4,kind:'pet',drop,separatePalm:true}):null}
 })
 function tick(ts){
  if(curtain.active()){last=0;return}
  if(!canvas.isConnected||document.hidden||!canvas.offsetWidth){last=0;return}
  if(!playing&&wasReady)return
  if(last&&ts-last<(fade<1||progress<1||kind==='drag'||deskLevel>0&&deskLevel<1?14:kind==='rest'?84:kind==='idle'?45:32))return
  const dt=last?Math.min(.1,(ts-last)/1000):.015
  last=ts;draw(dt)
 }
 function still(mode,dt=0){
  base=mode;gesture='';dragging=false;idleTime=0
  select(mode)
  draw(dt,true)
 }
 return {loaded,actor,aim,react,perform,tick,setScene,step:draw,still,curtain:curtain.play,
  summon(u){base='write';gesture='';dragging=false;select('write');draw(1/24,false,u)},
  pull(dx,dy,ms){lean=clamp(dx/Math.max(8,ms)*.27,-.27,.27);my=clamp(dy/Math.max(8,ms)*.24,-.35,.35)},
  drag(x){
   if(dragging&&!x){lean=0;land=0;perform('pet',1.2)}
   dragging=x;idleTime=0
  },
  cancel(){gesture='';manual=false;idleTime=0},
  pause(v){playing=!v;last=0},
  frame(){return {...artist?.frame(),fade,eyeY,progress,tilt,backend:artist?.frame().backend||'canvas',actor,scene:kind,t,age,desk:deskLevel,base,manual,paused:!playing}}
 }
}
window.makeWritingPet=makeWritingPet
window.petIdentity=identity
