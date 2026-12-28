// Temporarily park the existing character at the nearest viewport edge.
// This never writes the visibility preference or the user's drag position.
;(() => {
 const style=document.createElement('style')
 style.textContent=`
  body.petPeek #dock,body.noPet #edgePet {display:none!important}
  #edgePet{position:fixed;z-index:17;top:0;left:0;width:272px;height:244px;
   display:block;padding:0;margin:0;overflow:visible;transform-origin:0 0;
   border:0;border-radius:50%;background:none;transition:none;outline:none;
   touch-action:none;user-select:none;cursor:pointer;-webkit-tap-highlight-color:transparent}
  #edgePet #actor{position:absolute;left:-120px;width:512px;height:576px;
   pointer-events:none;filter:drop-shadow(0 4px 4px #76224c38)}
  body.dark #edgePet #actor{filter:drop-shadow(0 0 5px #fff4e68a)}
  #edgePet::before,#edgePet::after{content:'';position:absolute;bottom:23px;width:42px;height:33px;
   border-radius:53% 53% 35% 35%;background:linear-gradient(90deg,transparent 27%,#c881825e 28% 31%,transparent 32% 62%,#c881825e 63% 66%,transparent 67%) 0 100%/100% 42% no-repeat,radial-gradient(ellipse at 50% 100%,#fbbea5,#ffebdb 80%);
   border:2.6px solid #b97773;border-bottom:0;box-shadow:1px -2px 0 1px #fff9;opacity:var(--grip,0);z-index:2}
  #edgePet::before{left:31px}
  #edgePet::after{right:31px}
  #edgePet:focus-visible{box-shadow:inset 0 0 0 8px var(--rose,#cb526e)}
 `
 document.head.append(style)
 const id=s=>document.getElementById(s)
 const clamp=(n,a,b)=>Math.min(b,Math.max(a,n))
 const ease=t=>t*t*(3-2*t)
 const mix=(a,b,t)=>a+(b-a)*t
 let node=null,pet=null,home=null,edge='',fraction=0,progress=0
 let current=null,raf=0,dimensions=null,oldTab,oldAria,lastY
 function viewport(){
  const v=window.visualViewport
  return {x:v?.offsetLeft||0,y:v?.offsetTop||0,w:v?.width||innerWidth,h:v?.height||innerHeight}
 }
 function choose(rect){
  const v=viewport(),x=rect.left+rect.width/2-v.x,y=rect.top+rect.height/2-v.y
  const distances=[['left',x,y/v.h],['right',v.w-x,y/v.h],['top',y,x/v.w],['bottom',v.h-y,x/v.w]]
  ;[edge,,fraction]=distances.sort((a,b)=>a[1]-b[1])[0]
 }
 function layout(){
  const v=viewport(),vertical=edge==='left'||edge==='right',end=edge==='right'||edge==='bottom'
  const scale=clamp(home.height/576,.237,v.w<580?.275:.345)
  const margin=Math.min((vertical?v.h:v.w)/2,scale*146+6)
  let along=clamp((vertical?v.h:v.w)*fraction,margin,(vertical?v.h:v.w)-margin)
  // Keep the forehead and both eyes visible, including on a bottom-edge peek.
  const inset=scale*92
  // Prefer gaps in the toolbar over covering a control. For a phone's
  // bottom navigation use the spaces between tab glyphs as landing points.
  if(!vertical){
   const hitY=v.y+(end?v.h-inset:inset)
   const controls=[...document.querySelectorAll('header button,footer button,#mobile button,#actions button')]
    .map(b=>b.getBoundingClientRect()).filter(r=>r.width&&r.top<hitY+scale*98&&r.bottom>hitY-scale*98)
   const free=x=>controls.every(r=>Math.abs(x+v.x-r.left-r.width/2)>Math.min(21,r.width/2)+scale*121)
   if(!free(along))for(let i=1;i<v.w/2;i++){
    if(along-i>=margin&&free(along-i)){along-=i;break}
    if(along+i<=v.w-margin&&free(along+i)){along+=i;break}
   }
  }
  return {x:v.x+(vertical?(end?v.w-inset:inset):along),
          y:v.y+(vertical?along:(end?v.h-inset:inset)),scale,
          rotation:vertical?(end?-90:90):end?0:180}
 }
 function paint(){
  const f=live.frame(),t=ease(progress),dest=dimensions
  // Follow changes of eye height during writing, sleep and desk transitions.
  const y=live.actor==='Local'?270-63*f.desk:f.eyeY-66
  if(!current&&progress===1&&lastY===y)return
  lastY=y
  const s=mix(home.height/576,dest.scale,t)
  const x=mix(home.left+home.width/2,dest.x,t)
  const top=mix(home.top+home.height*y/576,dest.y,t)
  const tilt=dest.rotation*t+Math.sin(Math.PI*progress)*(edge==='left'?-6:6)
  const extra=360*(1-ease(clamp(progress/.916,0,1)))
  node.style.setProperty('--grip',clamp((progress-.83)/.17,0,1))
  node.style.transform='translate3d('+x+'px,'+top+'px,0) rotate('+tilt+'deg) scale('+s+') translate(-136px,-122px)'
  node.style.clipPath='ellipse('+(136+extra)+'px '+(122+extra)+'px at center)'
  pet.style.top=(122-y)+'px'
 }
 function finish(ok){
  if(!current)return
  clearTimeout(current.timer)
  const {goal,resolve}=current
  current=null
  if(ok){
   progress=goal
   if(goal){lastY=null;paint()}
   else clear()
  }
  resolve(ok)
 }
 function frame(ts){
  raf=0
  if(current){
   const u=clamp((ts-current.start)/current.span,0,1)
   progress=mix(current.from,current.goal,u)
   if(u>=1)finish(true)
  }
  if(node){paint();raf=requestAnimationFrame(frame)}
 }
 function resize(){
  if(!node)return
  if(current?.goal===0)home=id('scene').getBoundingClientRect()
  dimensions=layout();lastY=null;paint()
 }
 function clear(){
  if(!node)return
  finish(false)
  cancelAnimationFrame(raf);raf=0
  const focus=document.activeElement===node
  if(node.contains(pet))id('scene').prepend(pet)
  for(const [key,value] of [['tabindex',oldTab],['aria-hidden',oldAria]]){
   if(value===null)pet.removeAttribute(key)
   else pet.setAttribute(key,value)
  }
  pet.style.removeProperty('top')
  node.remove();node=pet=null;lastY=null;progress=0
  document.body.classList.remove('petPeek')
  updateDock()
  if(focus)id('actor').focus({preventScroll:true})
 }
 function attach(){
  pet=id('actor')
  // A menu preview may have borrowed the single canvas.
  if(pet.parentElement.id==='stage')closePane()
  if(pet.parentElement.id!=='scene')return false
  updateDock()
  home=pet.getBoundingClientRect()
  if(!home.width||!home.height)return false
  choose(home)
  oldTab=pet.getAttribute('tabindex');oldAria=pet.getAttribute('aria-hidden')
  pet.tabIndex=-1;pet.setAttribute('aria-hidden','true')
  node=document.createElement('button')
  node.id='edgePet';node.type='button';node.dataset.edge=edge
  node.title=ui('点我回来');node.setAttribute('aria-label',ui('叫桌宠回来'))
  node.addEventListener('click',()=>slide(0))
  node.addEventListener('contextmenu',e=>e.preventDefault())
  document.body.append(node);node.append(pet)
  return true
 }
 function slide(goal){
  if(current?.goal===goal)return current.promise
  if(goal&&(!live||document.body.classList.contains('noPet')||localStorage.xjHidePet==='1'))return Promise.resolve(false)
  if(!node&&(!goal||!attach()))return Promise.resolve(!goal)
  if(current)finish(false)
  document.body.classList.toggle('petPeek',!!goal)
  if(goal)dimensions=layout()
  else{updateDock();home=id('scene').getBoundingClientRect()}
  const span=(goal?545:460)*Math.abs(goal-progress)
  const job={goal,span,start:performance.now(),from:progress}
  job.promise=new Promise(resolve=>job.resolve=resolve)
  current=job
  if(!span||document.hidden||!home.height||matchMedia('(prefers-reduced-motion: reduce)').matches)finish(true)
  else{paint();job.timer=setTimeout(()=>{if(current===job)finish(true)},span+300)}
  if(node&&!raf)raf=requestAnimationFrame(frame)
  return job.promise
 }
 window.addEventListener('resize',resize)
 window.visualViewport?.addEventListener('resize',resize)
 window.visualViewport?.addEventListener('scroll',resize)
 document.addEventListener('visibilitychange',()=>{if(document.hidden)finish(true)})
 window.edgePet={hide:()=>slide(1),restore:()=>slide(0),clear,resize,get hidden(){return !!node}}
})()

