// The underside of a curled sheet of paper is the portal. The opening, the
// front lip and the actor are separate layers, all in the pet's own canvas.
const {PI,sin,cos}=Math
const bound=x=>Math.max(0,Math.min(1,x))
const ease=(x,a,b)=>{const f=bound((x-a)/(b-a));return f*f*(3-2*f)}
const star=new Path2D('M0 -16 Q2 -2 13 0 Q2 2 0 16 Q-2 2 -13 0 Q-2 -2 0 -16Z')
const petal=new Path2D('M0 12 Q-17 1 -9 -13 Q-3 -12 0 -8 Q3 -12 9 -13 Q17 1 0 12Z')
const heart=new Path2D('M0 12 C-31 -7 -8 -20 0 -9 C8 -20 31 -7 0 12Z')
function paint(g,p,base,{greet,k,palm,eyeY,other},returning){
 const ramp=(a,b)=>ease(p,a,b)
 // Contact first, then pull. The wave starts after the shoulders have
 // disappeared. A separate wrist track clears before the corner falls.
 const lift=ramp(.135,.314)-ramp(.881,.985)
 const open=ramp(.082,.143)*.105+.895*ramp(.135,.324)-ramp(.881,.985)
 const dive=ramp(.292,.468),sink=ramp(.786,.877)
 const wave=sin((returning?2:4)*PI*bound((p-.475)/.288))
 const duck=dive*(387-(greet?206:eyeY))+sink*310
 const turn=sin(PI*ramp(.265,.495)),reach=ramp(.028,.127)-ramp(.141,.313)
 // A seated pet rises to the same eye height before the hand comes
 // forward. The page itself is not yet visible at this point.
 const standing=!other||p>=.056
 const dragonReady=other?+standing:ramp(.013,.038)
 const rise=other?(eyeY-206)*.49*(1-ramp(.056,.119)):0
 const drop=5*reach*ramp(.05,.115)+rise
 const h=lift*126+8*sin(PI*ramp(.23,.354))
 // Let the dragon reach out past her elbow before peeling the corner.
 // The top of the fold settles at the same point for every character.
 const dragon=k===0
 const l=170-125*open-(dragon?39*(1-open):0),r=192+274*open-(dragon?39*(1-open):0)
 const tx=dragon?144-7*lift-6*sin(PI*lift):172-35*lift
 const ty=dragon?345-105*lift:329-h+37*lift
 const floor=374+165*open
 const brow=floor-95*lift,lip=floor-119*lift
 const rim='M '+l+' '+floor+' C '+(l+80*open)+' '+brow+' '+(r-108*open)+' '+lip+' '+r+' '+floor
 const opening=new Path2D(rim+' C '+(r-4*open)+' '+(floor-h*1.4)+' '+(tx+72*open)+' '+(ty-60*lift)+' '+tx+' '+ty+' Q '+(l+48*open)+' '+ty+' '+l+' '+floor+'Z')
 function path(d,fill,line,w=4){
  const a=typeof d==='string'?new Path2D(d):d
  if(fill){g.fillStyle=fill;g.fill(a)}
  if(line){g.lineWidth=w;g.strokeStyle=line;g.stroke(a)}
  return a
 }
 function shade(x,y,a,b,colors){
  const fill=g.createLinearGradient(x,y,a,b)
  colors.forEach((color,i)=>fill.addColorStop(i/(colors.length-1),color))
  return fill
 }
 function charm(symbol,x,y,rotation,scale,color){
  if(scale<.002)return
  g.save();g.translate(x,y);g.rotate(rotation);g.scale(scale,scale)
  path(symbol,color,'#fff5de',3);g.restore()
 }
 g.save()
 g.setTransform(g.canvas.width/512,0,0,g.canvas.height/576,0,0)
 g.clearRect(0,0,512,576);g.lineCap=g.lineJoin='round'
 if(open>0){
  g.save();g.globalAlpha=open
  g.shadowColor='#86415966';g.shadowBlur=13*open;g.shadowOffsetY=6
  path(opening,shade(200,ty,240,550,['#71385d','#a54d70','#ea8b94']),'#fff3db',9)
  g.shadowColor='transparent';path(opening,null,'#b56a75',3)
  g.clip(opening)
  for(let n=0;n<20;n++){
   const x=95+((n*97)%330),y=495-(n*37)%193-p*41
   charm(star,x,y,.6*sin(n),.21+.25*(1+cos(n+p*9)),'#ffce74')
  }
  g.restore()
 }
 if(p<.889){
  g.save()
  // The page covers her shoes first. No whole-body scale change.
  if(p>.3)g.clip(new Path2D(rim+' L512 552 L512 0 H0 V552Z'))
  g.translate(256-16*reach+47*dive-23*lift,521+duck)
  g.rotate(-.029*reach+.094*turn+.019*lift)
  g.translate(-256,-521)
  const hello=greet?(dragon?dragonReady:other?+standing:ramp(.005,.053)):0
  if(!standing&&greet)g.translate(0,-(eyeY-206)*.51*ramp(0,.056))
  if(hello<1)g.drawImage(base,0,0,512,576)
  if(hello>0){
   // Bring the raised hand forward before transferring the head. Both
   // drawings share the same collar line; never stack two faces.
   if(hello<1){
    if(dragon){g.beginPath();g.rect(151,252,230,174);g.clip()}
    else{g.beginPath();g.rect(129,243,245,154);g.clip()}
    g.globalAlpha=hello
   }
   greet(g,p,drop)
   if(dragon){
    // Replace the raised wrist left in the wave atlas with the same
    // shoulder from her idle pose. Leave the embroidered sleeve intact.
    g.save();g.translate(0,drop)
    g.clip(new Path2D('M199 284 H226 L223 302 L218 313 L204 313 Z'))
    g.drawImage(palm.idle,558,308,42,46,197,282,31,34)
    g.restore()
   }
  }
  g.restore()
 }
 let sheet
 if(open>.001){
  g.save();g.globalAlpha=ramp(.082,.135)-ramp(.938,.985)
  const fold='M '+l+' '+floor+' Q '+(l+41*open)+' '+(ty-7*lift)+' '+tx+' '+ty+
   ' C '+(tx-5*open)+' '+(ty+159*lift)+' '+(r-209*open)+' '+(lip+8*lift)+' '+r+' '+floor+
   ' Q '+(l+149*open)+' '+(floor+23*open)+' '+l+' '+floor+' Z'
  g.shadowColor='#97385e55';g.shadowBlur=9*open;g.shadowOffsetY=5
  path(new Path2D(rim),null,'#ae586f',11)
  g.shadowColor='transparent';path(new Path2D(rim),null,'#ffebc9',7)
  sheet=path(fold,shade(l+5,504,tx+80,ty+100,['#fffae9','#ffe9d0','#f7afa9','#fff8e5']),'#bc7175',4)
  path('M '+(l+6*open)+' '+(floor-4*lift)+' Q '+(l+48*open)+' '+(ty+6*lift)+' '+(tx-8*open)+' '+(ty+5*lift),null,'#fff9e9',6)
  g.setLineDash([5,8])
  path('M '+(l+20*open)+' '+(floor-21*lift)+' Q '+(l+60*open)+' '+(ty+19*lift)+' '+(tx-16*open)+' '+(ty+22*lift),null,'#e18a8b',3)
  g.setLineDash([])
  charm(heart,tx-31*open,ty+65*lift,-.36,lift*.93,'#e47081')
  g.restore()
 }
 if(palm&&p>.018&&p<.856){
  const grip=ramp(.071,.127)-ramp(.292,.337)
  const hook=ramp(.021,.112)-ramp(.292,.452)
  const release=ramp(.289,.463)
  const tuck=ramp(.766,.834)
  const mix=(a,b,t)=>a+(b-a)*t
  const angle=-.029*reach+.094*turn+.019*lift
  const offset=[213,202,214][k]-256,height=291+drop-521
  const sx=256-16*reach+47*dive-23*lift+offset*cos(angle)-height*sin(angle)
  const sy=521+duck+offset*sin(angle)+height*cos(angle)
  // The fist, palm and forearm share a single wrist. First pivot out
  // of the sleeve, then let the hand descend with the dipping shoulder.
  const stretch=ramp(other?.056:.032,.118)
  const clear=ramp(.298,.457)
  const uncurl=ramp(.301,.387)
  const pitch=.015+.70*lift-2.02*(1-stretch)
  const wristX=tx+20*cos(pitch)-3*sin(pitch)
  const wristY=ty+20*sin(pitch)+3*cos(pitch)
  const wx=dragon?mix(sx+31,wristX,stretch)-8*sin(PI*stretch)+
    (205+7*wave-wristX)*clear+13*sin(PI*clear)+20*tuck:
    mix(mix(sx,tx+19,hook),205+7*wave,release)+20*tuck
  const wy=dragon?mix(sy+68,wristY,stretch)+12*sin(PI*stretch)+
    (371+4*wave-wristY)*dive+14*sin(PI*dive)**2+65*tuck:
    mix(mix(sy,ty+10,hook),371+4*wave,release)+65*tuck
  const ex=dragon?sx+1-8*sin(PI*stretch)-7*lift:sx,ey=dragon?sy+24-13*lift:sy
  const hand=(dragon?dragonReady:ramp(other?.056:.018,.079))-ramp(.794,.853)

  g.save()
  g.globalAlpha=hand
  // Keep the elbow behind the paper while the palm clears the edge.
  g.save()
  if(p>(dragon?.353:.32)){
   g.clip(new Path2D(rim+' L512 552 L512 0 H0 V552Z'))
   const outside=new Path2D(sheet);outside.rect(0,0,512,576);g.clip(outside,'evenodd')
  }
  if(k===0){
   // Extend only the bare forearm from the embroidered dress. The stroke
   // stops under the palm and follows it during both the reach and the wave.
   const dx=wx-ex,dy=wy-ey,len=Math.max(.1,Math.hypot(dx,dy))
   const bend=Math.min(4,.09*len)*(1-release)
   g.save();g.translate(ex,ey);g.rotate(Math.atan2(dy,dx))
   const outline=new Path2D()
   outline.moveTo(len,-7)
   outline.bezierCurveTo(len*.64,-8-bend,len*.29,-9-bend,0,-9)
   outline.bezierCurveTo(-11,-9,-11,9,0,9)
   outline.bezierCurveTo(len*.29,9-bend,len*.64,8-bend,len,7)
   const fill=new Path2D(outline)
   fill.quadraticCurveTo(len+6,0,len,-7)
   path(fill,shade(0,-12-bend*.6,0,11-bend*.6,['#ffbdad','#ffddcb','#ffecde','#ffd2be']))
   path(outline,null,'#b47870',1.45)
   g.restore()
  }else{
   const hem=k===1?'#ce806a':'#8c5f9e',sleeve=k===1?'#ffba91':'#c49bea'
   const arm='M '+ex+' '+ey+' Q '+(wx+8)+' '+(ey+30*lift)+' '+wx+' '+wy
   path(arm,null,hem,27)
   path(arm,null,shade(wx-16,wy,wx+20,wy,[sleeve,'#fff7ef',sleeve]),24)
   g.save();g.translate(wx,wy)
   g.rotate(-.26-.23*grip+.15*wave)
   path('M-16 -2Q-20 0 -16 12Q-3 17 15 12Q19 4 15 -2Z',sleeve,hem,2.2)
   path('M-15 7Q-3 12 15 7',null,'#fff8f4',2)
   g.restore()
  }
  const waving=p>.412&&p<.774
  if(waving)g.restore()
  if(dragon){
   g.save()
   g.translate(wx,wy)
   // A single contour opens from the curled grip to the exact outline
   // of the original wave. Each point follows the same wrist.
   const size=.893
   const scale=.807+.193*uncurl
   g.scale(scale,scale)
   if(uncurl<1){
    g.rotate(mix(pitch,-.18,uncurl))
    const curl=1-ramp(.071,.12)
    const tip=3*curl
    const skin=shade(-15,-14,-18,11,['#fff1e1','#ffdfcc','#ffbaa8'])
    const line='#b66e68'
    const fist=[
     2,7.6, -4,8,-9,8,-13,5,
     -15,6+tip, -17,9+tip,-19,7+tip, -20,6,-19,2,
     -20,6+tip, -22,8+tip,-24,6+tip, -25,5,-24,0,
     -25,4+tip, -27,6+tip,-29,4+tip, -30,3,-29,-3,
     -30,1+tip, -32,2+tip,-32,-2, -32,-7,-27,-10,
     -21,-12, -15,-12, -21,-12,-20,-8, -19,-5,-14,-6,
     -9,-9, -5,-8,2,-7.6
    ]
    let i=0
    // Omit the two closing curves so there is no seam across the wrist.
    const outline=palm.spec.fingers.replace(/\d+/g,v=>{
     const target=(Number(v)-(i%2?palm.wy:palm.wx))*size
     return mix(fist[i++],target,uncurl)
    })
    path(outline,skin,line,1.5)
    g.globalAlpha=hand*(1-uncurl)
    path('M-11 -8 Q-20 -14 -21 -8 Q-21 -5 -15 -5',skin,line,1.4)
   }else{
    g.rotate(-.18+.605*wave);g.scale(size,size)
    g.drawImage(palm.layer,-palm.wx,-palm.wy)
   }
   g.restore()
  }else if(grip<1){
   g.save()
   g.translate(wx,wy);g.rotate(-.18-.37*hook+.605*wave)
   g.globalAlpha=hand*(1-grip)
   const size=.78+.113*release
   g.scale(size,size)
   g.drawImage(palm.layer,-palm.wx,-palm.wy)
   g.restore()
  }
  if(!dragon&&grip>0){
   // Three curled fingers drape over the paper; the thumb catches its lip.
   g.save();g.translate(tx,ty);g.rotate(-.28)
   g.globalAlpha=grip
   const skin=shade(-9,-15,20,9,['#fff0e3','#ffc3b1'])
   path('M-8 3Q-10 -15 2 -15Q19 -17 24 -6Q29 5 17 16Q12 21 5 13L-5 7Z',skin,'#ae625d',2.4)
   path('M-6 -10Q-16 -6 -12 6Q-9 11 -5 8L-5 1Q-4 10 1 8L3 3Q3 11 8 9Q13 7 11 -4',skin,'#bd7974',2)
   path('M18 -7Q6 -10 5 -5Q4 0 13 1',skin,'#be7774',2)
   g.restore()
  }
  if(!waving)g.restore()
  g.restore()
 }
 for(let i=0;i<9;i++){
  const f=bound((p-.088-.052*i)/.53),side=i%2?-1:1
  const x=252+side*(63+157*(1-(1-f)**3)),y=490-(117+(i%4)*56)*sin(2.32*f)
  charm(i%3?star:petal,x,y,f*2.6*i/4,(.72+.36*(i%3))*sin(PI*f),i%3?'#ffd166':'#f891ac')
 }
 const twinkle=ramp(.948,.979)-ramp(.979,1)
 charm(star,173,373,.25,twinkle*1.8,'#ffd166')
 g.restore()
}

// Reversals start at the last rendered frame. Pause normal ticks without
// altering task state, user pause settings or time in the writing loop.
export function paperCurtain(canvas,canPlay,prepare){
 const ctx=canvas.getContext('2d')
 let request=null,position=0,snapshot=null,actor=null,returning=false
 const available=()=>canPlay()&&canvas.isConnected&&!document.hidden&&canvas.offsetWidth&&canvas.offsetHeight
 function complete(ok){
  if(!request)return
  cancelAnimationFrame(request.frame)
  clearTimeout(request.timer)
  document.removeEventListener('visibilitychange',check)
  if(ok){
   position=request.to
   if(!position&&snapshot){
    ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,canvas.width,canvas.height)
    ctx.drawImage(snapshot,0,0);ctx.restore()
   }
   if(!position){snapshot=null;actor=null}
  }
  request.resolve(ok);request=null
 }
 function check(){if(!available())complete(true)}
 function play(hiding){
  const to=+!!hiding
  if(request?.to===to)return request.promise
  if(request)complete(false)
  else {position=1-to;returning=!hiding}
  const from=position,span=(to?2240:1340)*Math.abs(to-from)
  const state={to}
  state.promise=new Promise(resolve=>state.resolve=resolve)
  request=state
  if(!available()||!span||matchMedia('(prefers-reduced-motion: reduce)').matches){
   complete(true);return state.promise
  }
  if(!snapshot){
   actor=prepare()
   snapshot=document.createElement('canvas');snapshot.width=canvas.width;snapshot.height=canvas.height
   snapshot.getContext('2d').drawImage(canvas,0,0)
  }
  const start=performance.now()
  function animate(now){
   if(request!==state)return
   if(!available()){complete(true);return}
   const progress=bound((now-start)/span)
   position=from+(to-from)*progress
   paint(ctx,position,snapshot,actor,returning)
   if(progress===1)complete(true)
   else state.frame=requestAnimationFrame(animate)
  }
  document.addEventListener('visibilitychange',check)
  state.timer=setTimeout(()=>{if(request===state)complete(true)},span+240)
  animate(start)
  return state.promise
 }
 return {play,active:()=>!!request}
}
