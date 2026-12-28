import {bind} from './rig.js'
import {desk} from './desk.js'

// 星笺角色台 · skeletal cutout animation, independent face controls and procedural paper interaction.
function makeStudioActor(canvas,club=false,layerOnly=false){
 let g=canvas.getContext('2d',{alpha:layerOnly}),bg=new Image()
 if(!layerOnly)bg.src=canvas.dataset.room||'/club.png'
 const sin=Math.sin,cos=Math.cos,PI=Math.PI,TAU=PI*2,abs=Math.abs,mix=(a,b,k)=>a+(b-a)*k,
 clamp=(n,a=0,b=1)=>Math.max(a,Math.min(n,b)),ease=x=>clamp(x)**2*(3-2*clamp(x)),
 ramp=(t,a,b)=>ease((t-a)/(b-a)),pulse=(t,a,b,c,d)=>ramp(t,a,b)*(1-ramp(t,c,d)),
 gauss=(n,s)=>Math.exp(-n*n/s/s),clock=()=>performance.now()/1000
 const pals=[
  {edge:'#524471',shade:'#8382ba',low:'#89cddb',mid:'#c4c5eb',light:'#f1f4ff',hi:'#fffefa',rim:'#e0fffa',dark:'#1d3554',iris:'#157f98',iris2:'#72f8d3',iris3:'#b9fff2',coat:'#37617e',coat2:'#26415f',trim:'#85e5da',gem:'#2db7b2',accent:'#97ffff'},
  {edge:'#6f3745',shade:'#9e3948',low:'#de5761',mid:'#ed815b',light:'#ffb26d',hi:'#ffdf97',rim:'#fff3c5',dark:'#4e2436',iris:'#b64e31',iris2:'#ffaa47',iris3:'#ffe998',coat:'#923752',coat2:'#56213b',trim:'#ffd599',gem:'#d93b57',accent:'#ffdc91'},
  {edge:'#443065',shade:'#4d47a4',low:'#fb8cc7',mid:'#8582e3',light:'#c4a7ff',hi:'#e5d8ff',rim:'#ffe6fe',dark:'#311e57',iris:'#8d3f97',iris2:'#ff80c1',iris3:'#ffdcce',coat:'#605497',coat2:'#302c70',trim:'#b5c4ff',gem:'#8c6de6',accent:'#f6c7ff'}
 ]
 let snooze=0,k=0,c=pals[0],t=0,dt=0,px=0,py=0,bend=0,look=0,roll=0,blink=0,happy=0,nap=0,surprise=0,smile=0,front=0,
     w=0,r=0,idle=0,wave=0,think=0,drink=0,flip=0,reach=0,rest=0,fix=0,tipX=0,tipY=0,strokeTime=0,gesture=0,flick=0,gaze=0,
     scene='idle',elapsed=0,last=0,play=true,mx=0,my=0,mouseTime=-5,touchTime=-50,cheer=-50,fail=-50,dx=0,dy=0,greet=0
 const outline='#3e2a4e',skin='#fff1df',warm='#ffc7ae',rose='#c17576',gold='#ffd682',cream='#fff1bf',bronze='#945533',brown='#5c3443'
 function group(x,y,angle,fn,sx=1,sy=1){
  g.save();g.translate(x,y);if(angle)g.rotate(angle);if(sx!==1||sy!==1)g.scale(sx,sy);fn();g.restore()
 }
 function alpha(a,fn){if(a<=.003)return;g.save();g.globalAlpha*=clamp(a);fn();g.restore()}
 function paint(path,f,s,z=2){
  if(f){g.fillStyle=f;g.fill(path)}
  if(s&&z){g.lineWidth=z;g.strokeStyle=s;g.stroke(path)}
 }
 const paths=new Map()
 function shape(d,f,s,z){
  let p=paths.get(d)
  if(!p){p=new Path2D(d);if(paths.size<750&&d.length<800&&!d.includes('.00')&&!/\d\.\d{4}/.test(d))paths.set(d,p)}
  paint(p,f,s,z)
 }
 function line(d,s,z){shape(d,null,s,z)}
 function oval(x,y,rx,ry,f,s,z=2,a=0){
  if(rx<=0||ry<=0)return
  let p=new Path2D();p.ellipse(x,y,rx,ry,a,0,TAU);paint(p,f,s,z)
 }
 function grad(obj,colors){colors.forEach((color,i)=>obj.addColorStop(i/(colors.length-1),color));return obj}
 function linear(x,y,X,Y,...colors){return grad(g.createLinearGradient(x,y,X,Y),colors)}
 function v(y,Y,...colors){return linear(0,y,0,Y,...colors)}
 function glow(x,y,size,...colors){return grad(g.createRadialGradient(x,y,0,x,y,size),colors)}
 function star(x,y,z,f=cream,angle=0){
  group(x,y,angle,()=>shape('M0 -1 Q.11 -.13 .81 0 Q.11 .1 0 1 Q-.12 .1 -.81 0 Q-.12 -.13 0 -1',f),z,z)
 }
 function mirror(s,fn){group(0,0,0,fn,s,1)}
 function scenery(){
  g.clearRect(0,0,720,layerOnly?480:420)
  if(layerOnly)return
  g.fillStyle='#f4e5cc';g.fillRect(0,0,720,420)
  if(bg.naturalWidth)g.drawImage(bg,0,158,1499,868,0,0,720,420)
 }
 // Separate painted parts occupy fixed atlas coordinates; all joint positions are in stage space.
 const handSheet=new Image(),queen=new Image(),fabric=new Image()
 const sleeves=document.createElement('canvas')
 sleeves.width=0
 const tools=new Image()

 const props=document.createElement('canvas');props.width=0
 const feature=[
  {eyes:[[946,260,32,11,-.22],[1034,221,32,11,-.37]],ink:'#45243c',skin:'#ffe8de'},
  {eyes:[[1622,260,35,12,-.19],[1718,216,34,12,-.34]],ink:'#503025',skin:'#ffe5d7'},
  {eyes:[[276,300,39,18,-.16],[383,272,39,18,-.22]],ink:'#492035',skin:'#ffe3d2'}
 ]
 // Each gesture has a wrist origin. Keep the nib, lip of the cup and
 // fingertip constraints in the same units as the source illustration.
 const handArt=club?[
  [32,146,425,352,86,389,.186],
  [538,261,443,190,593,349,.17],
  [1137,19,325,454,1275,414,.168],
  [8,612,486,315,430,869,.185],
  [630,508,280,450,703,891,.189],
  [1031,606,420,234,1385,763,.163]
 ]:[
  [12,19,454,481,86,393,.27],
  [520,235,483,218,580,335,.236],
  [1130,2,335,505,1276,440,.222],
  [7,619,497,333,431,863,.254],
  [598,514,310,501,712,944,.232],
  [1027,623,504,298,1458,810,.223]
 ]
 let chinX=360,chinY=170,mouthX=360,mouthY=150,tilt=0,hairPhase=0,clearance=0,neckGap=0
 function prepareArt(orig,props,threshold){
  // Alpha test only at render time to remove the transparent halo around very fine lace.
  props.width=orig.naturalWidth;props.height=orig.naturalHeight
  const p=props.getContext('2d')
  p.drawImage(orig,0,0)
  try{
   const m=p.getImageData(0,0,props.width,props.height)
   for(let i=3;i<m.data.length;i+=4)m.data[i]=Math.min(255,Math.max(0,(m.data[i]-threshold)*255/(241-threshold)))
   p.putImageData(m,0,0)
  }catch{}
  draw()
 }
 tools.onload=draw

 tools.src=canvas.dataset.tools||'/quillbook.png'
 queen.onload=draw
 handSheet.onload=()=>prepareArt(handSheet,props,club?24:206)
 fabric.onload=()=>prepareArt(fabric,sleeves,28)
 fabric.src=canvas.dataset.fabric||'/atlas-sleeve.png'
 queen.src=canvas.dataset.pose||(club?'/friends.png':'/atelier-figure.png')
 handSheet.src=canvas.dataset.gestures||(club?'/desk-hands.png':'/gestures.png')
 function clip(d,fn){
  g.save();g.clip(new Path2D(d));fn();g.restore()
 }
 function eyelids(d,i){
  const [x,y,a,h,rad]=d.eyes[i],dir=i?1:-1
  const shut=Math.max(blink,snooze,ease((drink-.59)/.39),gesture*(i?1:0),happy*(k===0?.12:1),greet*.48)
  const b=clamp(shut+(1-shut)*bend*.57),sx=clamp(px*.84+gaze*.68+think*.5,-1,1),sy=py*.64+bend*1.18-think*.34
  group(x,y,rad,()=>{
   g.scale(dir,1)
   if(abs(sx)+abs(sy)>.05){
    clip('M-'+a*.72+' 4 Q-6 '+(-h*1.49)+' '+a*.75+' -6 Q7 '+h*1.61+' -'+a*.72+' 4',()=>{
     g.translate(sx*5*dir,sy*h*.36);g.scale(dir,1);g.rotate(-rad)
     g.drawImage(queen,x-68,y-55,136,110,-68,-55,136,110)
    })
   }
   if(b>.04){
    const q=-(h+4)+(h*2+4)*b-9*smile*b,tip=-8+13*b
    alpha(ramp(b,.035,.3),()=>{
     const skin=v(-h-10,-h+4,d.skin+'00',d.skin)
     shape('M-'+a+' '+(-h-12)+' Q-8 '+(-h-22)+' '+(a+5)+' '+(-h-19)+' L'+(a+5)+' '+tip+' Q8 '+(q*1.5)+' -'+(a-8)+' 6Z',skin)
     alpha(ramp(b,.56,.9),()=>oval(0,4,a*.90,h+5,d.skin))
     const edge=a-5
     shape('M-'+(a-10)+' 7 Q0 '+(q*1.65-8)+' '+edge+' '+(tip-5)+' l8 -7 l-9 14 Q0 '+(q*1.65)+' -'+(a-10)+' 7',d.ink)
     line('M'+(edge-7)+' '+(tip-1)+' l5 -9',d.ink,2.4)
    })
   }
   alpha((1-shut)*(1-bend)*(.28+.27*sin(t*3)),()=>star(-7*dir,-5,k===2?6:4,'#fffef5'))
   alpha(smile*.6,()=>oval(8,37,46,26,glow(8,37,43,'#fc7e757a','#ff947d00')))
  })
 }
 // Facial actions live on the skinned face texture, in the coordinates of the new artwork.
 const features=[
  {eyes:[[959,337,51,24,-.20],[1092,302,50,25,-.23]],lips:[1042,387,-.22],color:'#ffe6de',ink:'#512c42'},
  {eyes:[[1631,334,48,26,-.19],[1767,301,49,26,-.23]],lips:[1716,387,-.20],color:'#ffe6da',ink:'#582c28'},
  {eyes:[[278,343,51,28,-.21],[409,317,51,29,-.17]],lips:[358,405,-.16],color:'#ffe8dc',ink:'#59273a'}
 ]
 function cuteFace(){
  const d=features[k],pat=pulse(t-touchTime,0,.17,.89,1.45),chuckle=clamp(happy+smile*.53)
  d.eyes.forEach(([x,y,a,h,ang],i)=>{
   let shut=Math.max(blink,snooze,ease((drink-.55)/.39),pat*((i===1||k===1)?1:0),happy*(i||k!==0?1:0),gesture*(i?1:0))
   const b=clamp(shut+(1-shut)*bend*(k===2?.63:.61))
   group(x,y,ang,()=>{
    g.scale(i?1:-1,1)
    const sx=(i?1:-1)*clamp(px*.67+gaze*.63,-1,1),sy=bend*.9+think*.34+py*.5
    if(shut<.87){
     g.save()
     g.beginPath();g.ellipse(0,2,33,h*.79,0,0,TAU);g.clip()
     g.translate(sx*5,sy*4.5+bend*8);g.scale(i?1:-1,1);g.rotate(-ang)
     g.drawImage(queen,x-62,y-55,124,110,-62,-55,124,110);g.restore()
    }
    if(b>.025){
     const smileEye=clamp(smile+chuckle+pat)
     let q=-h-9+(h+19)*b-19*b*smileEye
     const top=-h-14,wing=-h+6+b*(h+6),rampAlpha=ramp(b,.025,.28)
     alpha(rampAlpha,()=>{
      g.beginPath();g.moveTo(-a+5,2)
      g.bezierCurveTo(-a+14,-h-30,a-12,-h-32,a+13,-h-8)
      g.lineTo(a+7,wing)
      g.quadraticCurveTo(0,q*1.75,-a+5,2);g.closePath()
      g.fillStyle=v(top-14,-h+3,d.color+'00',d.color);g.fill()
      alpha(ramp(b,.55,.95),()=>{
       oval(0,1,a*.95,h+8,d.color)
       oval(0,10,a+7,h+13,glow(0,2,a+7,d.color,d.color,d.color+'00'))
      })
      g.beginPath();g.moveTo(-a+7,7);g.quadraticCurveTo(-3,q*1.85-6,a-9,wing-6)
      g.lineTo(a+8,wing-15);g.quadraticCurveTo(a-3,wing+5,a-15,wing+4)
      g.quadraticCurveTo(-4,q*1.85+6,-a+7,7);g.fillStyle=d.ink;g.fill()
      g.beginPath();g.moveTo(a-13,wing);g.lineTo(a,wing-16);g.strokeStyle=d.ink;g.lineWidth=3;g.stroke()
     })
    }
    const warmth=clamp(chuckle+smile+pat*.68)
    alpha(warmth*.72,()=>{oval(2,42,48,24,glow(2,40,41,'#ff797678','#fa796900'))
     for(let j=0;j<3;j++)line('M'+(j*10+4)+' 41l-4 8','#db605a',2.1)})
   })
  })
  const [mx,my,angle]=d.lips
  const closing=k===2?clamp(bend*1.5+think+snooze):0
  const expression=clamp(pat+chuckle+surprise+closing)
  if(expression>.01)group(mx,my,angle,()=>{
   alpha(expression,()=>{
    oval(0,0,43,36,glow(0,0,43,d.color,d.color,d.color,d.color+'00'))
    if(closing>.65)line('M-16 -1Q-6 6 0 -1Q6 6 16 -1','#a64e4b',3.1)
    else if(surprise>.2)oval(0,0,9,13,'#b06564','#9e424b',2)
    else{
     const open=k===0?7:k===2?26:13
     shape('M-24 -5 Q0 -1 24 -5 Q17 '+(open*1.76)+' 0 '+open+' Q-15 '+(open+1)+' -24 -5','#ae525b','#a14646',2)
     oval(0,open*.6,11,open*.32,'#ff9a91')
     line('M-16 -4Q0 -2 15 -4','#fff7ea',3)
    }
   })
  })
 }
 function expressions(layer){
  const screen=g
  g=layer
  try{
   if(club)return cuteFace()
   let d=feature[k]
   eyelids(d,0);eyelids(d,1)
   if(k===2)alpha(clamp(bend*1.25+think+snooze),()=>{
    const soft=glow(345,352,38,'#ffe5da','#ffe5da','#ffe5da','#ffe5da00')
    oval(345,352,38,34,soft)
    line('M331 349Q340 353 344 347Q350 351 357 343','#933f43',2)
   })
  }finally{g=screen}
 }
 function artHand(i,x,y,ang=0,flipX=false,amount=1,size=1){
  if(!props.width)return
  let [a,b,u,h,ox,oy,z]=handArt[i]
  alpha(amount,()=>group(x,y,ang,()=>{
   g.drawImage(props,a,b,u,h,a-ox,b-oy,u,h)
  },(flipX?-1:1)*z*size,z*size))
 }
 function emotes(){
  if(snooze>.1)for(let n=0;n<3;n++){
   let f=(t*.68+n/3)%1
   alpha(snooze*sin(f*PI),()=>group(500+48*f,157-80*f,.3*f,()=>{
    line('M-8 -7H8L-8 8H9',outline,7);line('M-8 -7H8L-8 8H9',cream,3.5)
   },.6+f,.6+f))
  }
  if(think>.05)for(let j=0;j<3;j++){
   alpha(think*(.5+.4*sin(t*3.5-j)),()=>oval(494+14*j,147-3*sin(t*5-j),3.5,3.5,cream,'#bb74a3',.7))
  }
  for(let j=0;j<4;j++){
   let u=(t*.63+j*.45)%1
   alpha(smile*sin(u*PI),()=>group(360+(j%2?1:-1)*(134+j*14),226-180*u,.29*sin(t+j),()=>{
    if(j%2)oval(0,0,4,4,cream)
    else shape('M0 12C-34 -8 -9 -24 0 -10C10 -24 34 -8 0 12','#ff8ca8','#fff0d8',2)
   },.7+u*.35,.7+u*.35))
  }
 }
   const verse=[
    ['晚风吹进窗子','风吹起一页纸','她提笔写下了','故事的第一行'],
    ['檐下落了一场雨。','书架最深处的信里','夹着一片枫树叶子','像有人曾在这里','悄悄写过一句话。']
   ]
 // A turn is a ruled surface bent along a moving line parallel to the binding.
 // The finger uses the same position function as the paper. Thickness accumulates at the spine.
 let pathBack=321,pageTurn=0
 function sheet(u,vv){
  let q=pageTurn,base=q*PI,portion=sin(base),angle=base+portion*(.61*(.45-u)+.18*(vv-.55))
  let leaf=109+24*vv
  let x=leaf*u*cos(angle),y=leaf*u*sin(angle)
  return [360+x,mix(pathBack+8,385,vv)-4*sin(u*PI)-y*.73+portion*5*vv,y]
 }
 function pageLayer(){
  if(pageTurn<=.001||pageTurn>=.999)return
  let h=sin(pageTurn*PI)
  // Integrate the tangent instead of stretching the paper at the peak.
  const seg=24,pts=(j,v)=>sheet(j/seg,v)
  alpha(r,()=>{
   let edge=new Path2D(),front=pts(0,0)
   edge.moveTo(front[0],front[1])
   for(let i=1;i<=seg;i++){let p=pts(i,0);edge.lineTo(p[0],p[1])}
   for(let i=seg;i>=0;i--){let p=pts(i,1);edge.lineTo(p[0],p[1])}
   edge.closePath()
   g.save();g.shadowColor='#5f302577';g.shadowOffsetX=4;g.shadowOffsetY=6;g.shadowBlur=8
   paint(edge,'#fff5e8','#9f734f',1.1);g.restore()
   g.save();g.clip(edge)
   for(let i=0;i<seg;i++){
    let a=pts(i,0),b=pts(i+1,0),c1=pts(i+1,1),d=pts(i,1)
    let tone=.42+.24*cos(pageTurn*PI*2)+.27*sin(PI*i/seg)
    let col='hsl(35 71% '+(80+18*tone)+'%)'
    g.beginPath();g.moveTo(a[0],a[1]);g.lineTo(b[0],b[1]);g.lineTo(c1[0],c1[1]);g.lineTo(d[0],d[1]);g.closePath()
    g.fillStyle=g.strokeStyle=col;g.lineWidth=1;g.fill();g.stroke()
   }
   const reverse=pageTurn>.5,rows=verse[reverse?0:1]
   g.textBaseline='middle';g.font='12px STKaiti,KaiTi,"Noto Serif SC",serif'
   g.fillStyle='#725064'
   for(let row=0;row<rows.length;row++){
    let v=.09+.71*row/(rows.length-1)
    let str=rows[row]
    for(let col=0;col<str.length;col++){
     let u=reverse?.835-col*.092:.09+col*.093
     let f=sheet(u,v),q=sheet(u+(reverse?-.087:.087),v),xx=(q[0]-f[0])/11,yy=(q[1]-f[1])/11
     if(xx<.024)continue
     g.save();g.transform(xx,yy,0,.95,f[0],f[1]);g.fillText(str[col],0,0);g.restore()
    }
   }
   for(let m of [.025,.95]){
    g.beginPath()
    for(let i=1;i<seg;i++){let [x,y]=pts(i,m);g.lineTo(x,y)}
    g.strokeStyle='#c69965a0';g.lineWidth=.73;g.stroke()
   }

   g.restore()
  })
 }
 // Distinct desk items make the three silhouettes readable even while resting.
 function journal(back){
  const depth=381-back
  group(0,back,0,()=>{
   shape('M-134 0L-149 64Q-151 72 -137 73L138 73Q150 73 148 64L134 0Z','#bba2d9','#93759e',1.8)
   shape('M-133 -2L-145 62Q-145 68 -139 68H138Q145 68 144 62L133 -2Z','#ecd8c1','#b69291',1.4)
   for(let side of [-1,1])mirror(side,()=>{
    shape('M4 2L128 -3Q132 -4 133 0L143 57Q143 61 139 61L5 64Z',v(0,62,'#f4e4d0','#fff8e9','#fff6ea'),'#b49499',1.3)
    for(let i=0;i<4;i++)line('M18 '+(13+i*12)+'l105 -1','#d0b5c9aa',.9)
   })
   for(let n=0;n<6;n++)group(0,7+n*10,0,()=>{
    oval(-7,0,2.7,2,'#ae8b78');oval(7,0,2.7,2,'#ae8b78')
    line('M-7 0Q0 -8 7 0','#997875',3.1);line('M-7 -1Q0 -9 7 -1','#fff2d6',1.9)
   })
   shape('M59 64H82V81L71 76L59 81Z','#e9a1ac','#b87089',1)
   shape('M105 -4L126 -4L129 4L108 4Z','#a2cdb9')
   if(idle>.01)alpha(idle,()=>group(57,17,-.09,()=>{
    shape('M-27 -3L-25 -22L-12 -14Q0 -18 12 -14L25 -22L27 -3Q34 19 0 18Q-34 19 -27 -3','#ffdfa6','#9d6d5e',2.5)
    line('M-14 -3v4M14 -3v4M-5 6Q-3 8 0 5Q3 8 5 6M0 -13v6','#8b6154',2.6)
    oval(-19,5,5,2,'#f39892');oval(19,5,5,2,'#f39892')
    shape('M34 -12C21 -23 30 -30 34 -22C43 -31 47 -21 34 -12','#ea8e95')
   },.73,.68))
  },1,depth/60)
 }
 function book(){
  let back=pathBack,room=382-back
  group(360,0,0,()=>{
   oval(0,383,147,15,'#753f303f')
   if(k===2)journal(back)
   else {
    g.drawImage(tools,0,60,864,265,-154,back,311,room)
    g.drawImage(tools,0,325,864,86,-154,381.25,311,21)
    if(k===1){
     shape('M-105 383H-81V407L-93 401L-105 407Z','#e49177','#aa654d',1)
     shape('M97 '+(back-3)+'h18v16l-9 -4-9 4Z','#e4ac52')
    }
   }
   const poems=verse
   g.textBaseline='middle'
   g.font='12px STKaiti,KaiTi,"Noto Serif SC",serif'
   // Only decorative original lines are used. No draft content enters the renderer.
   for(let n=0;n<2;n++){
    let rows=poems[n]
    alpha(n?(k===2?.65*(1-idle):.65):.74*r,()=>rows.forEach((str,i)=>{
     let yy=mix(back+15,367,i/(rows.length-1))
     group(n?12:-99,yy,n?.012:-.016,()=>{
      g.fillStyle='#644452'
      group(0,0,0,()=>g.fillText(str,0,0),.98,.7+.34*r)
      if(i===1||i===3)alpha(r,()=>line('M12 8q23 -1 52 0','#bf6952',1.32))
     })
    }))
   }
   for(let j=0;j<4;j++){
    let part=clamp(strokeTime-j),x=-80-2*j
    if(w<.01||part<=0)continue
    alpha(w,()=>{
     g.beginPath();g.rect(x-2,329+j*10,4+66*part,13);g.clip()
     g.fillStyle='#42304b'
     for(let l=0;l<6;l++)group(x+l*11,335+j*10+.6*cos(l+j),.034*sin(l+j),()=>g.fillText(poems[0][j][l],0,0),.98,.78)
    })
   }
  })
  pageLayer()
 }
 function inkY(j,u){return 335+j*10+1.5*sin(u*37)+1.62*sin(u*92)+.8*sin(u*73)}

 const rig=bind(queen,club)
 let paperGrab=0,sip=0,lineup=0,curiosity=0
 function score(){
  pageScale=[.9,.82,.76][k]+(k?.07:0)*Math.max(w,r)
  let progress=readTime%8.75
  let lift=ramp(progress,.76,2.51)
  pageTurn=lift
  flip=lift
  paperGrab=r*pulse(progress,.22,.78,1.67,2.29)
  pathBack=321-33*r+[0,-4,6][k]*idle
  let pen=(writeTime/[2.06,2.28,1.84][k])%4
  let row=Math.floor(pen),s=pen-row,a=ease(s/.84),b=ramp(s,.84,1)
  tipX=360+mix(-80-2*row+66*a,-80-2*((row+1)%4),b)
  tipY=mix(inkY(row,a),335+((row+1)%4)*10,b)-12*sin(PI*b)
  strokeTime=row+a
  gaze=(tipX-334)/65*w+(.48*sin(readTime*3.2)+paperGrab*.6*cos(flip*PI))*r
  sip=ease((drink-.24)/.76)
  const sway=px*5+1.7*Math.sin(t*[.77,1.24,1.53][k]+k*1.72)+bend*(gaze*2-4*w)-4*think
  lineup=sway*.4
  tilt=roll+.029*paperGrab-.095*sip
  hairPhase=.025*sin(t*1.46)+.39*(headLag-roll)
  const points=rig.pose(k,{t,bend,read:r,write:w,shift:sway,roll:tilt,look:px,sip,think,nap,smile,gaze,grab:paperGrab,wave,greet,lag:hairPhase,flick})
  chinX=points.chin.x;chinY=points.chin.y
  mouthX=points.mouth.x;mouthY=points.mouth.y
  clearance=points.clearance;neckGap=points.neck.y-chinY
 }
 const wristOrigin=handArt.map(a=>a.slice(4,6))
 const zHand=club?handArt.map(a=>a[6]):[.184,.16,.151,.177,.18,.157]
 function fromPoint(x,y,a,id,X,Y){
  const [ox,oy]=wristOrigin[id],z=zHand[id],dx=(X-ox)*z,dy=(Y-oy)*z
  return [x-dx*cos(a)+dy*sin(a),y-dx*sin(a)-dy*cos(a)]
 }
 let pageScale=.89
 function hands(){
  // The script provides constraints, then joints are solved once for both arms.
  let up=clamp(wave+greet)*(1-think)*(1-w)*(1-drink)
  let left={x:282+[-8,-16,12][k]*idle,y:346-9*r+[4,-5,7][k]*idle,ex:[234,234,232][k]+lineup,ey:342,id:1,a:.013+idle*[.05,-.15,.12][k]}
  let right={x:441+[10,4,-5][k]*idle,y:341-13*r+[6,-3,19][k]*idle,ex:[490,482,479][k]+lineup,ey:345,id:1,a:.11+idle*[-.08,.15,.02][k],flip:true}
  function shift(h,x,y,ex,ey,a,id,f,flip=false){
   h.x=mix(h.x,x,f);h.y=mix(h.y,y,f);h.ex=mix(h.ex,ex,f);h.ey=mix(h.ey,ey,f)
   const swing=sin(PI*f)
   let lift=(id===4||id===2)
   let offset=lift?(h.id===1?-.93:.45)*(flip?-1:1):0
   h.a=mix(h.a,a,f)+(f>.445?-offset:offset)*swing*(lift?.81:0)
   if(f>.445){
    h.id=id;h.flip=flip
   }
  }
  if(up>.001){
   const amount=[.12,.17,.29][k]
   shift(left,227+amount*19*sin(t*5),[250,247,231][k]+4*cos(t*5.8),238,339,-.23+amount*sin(t*[3.7,4.2,6.8][k]),2,up)
   if(k===2)shift(right,491,238+4*sin(t*6.5),482,339,.24+.21*sin(t*6.2),2,greet*up,true)
  }
  if(think>.001){
   let angle=-.014+.038*sin(t*2)+tilt*.3
   const [x,y]=fromPoint(chinX-11,chinY-4,angle,4,club?881:885,club?533:526)
   shift(left,x,y,251+lineup,341,angle,4,think)
  }
  if(w>.001){
   let angle=-.01+.071*sin(writeTime*12.9)+.066*sin(t*4)
   const [x,y]=fromPoint(360+(tipX-360)*pageScale,tipY,angle,0,club?421:451,club?472:488)
   shift(left,x,y,203+.24*(x-230),343+2*cos(t*1.7),angle,0,w)
  }
  if(paperGrab>.001){
   let at=sheet(.924,.53),a=mix(-.32,.55,ease(pageTurn*1.6))
   let [x,y]=fromPoint(360+(at[0]-360)*pageScale,at[1],a,5,club?1060:1048,club?794:789)
   left.x-=24*paperGrab
   left.y+=8*paperGrab
   shift(right,x,y,512-38*ease(pageTurn*1.48),345-16*sin(PI*pageTurn),a,5,paperGrab)
  }
  if(drink>.001){
   // Cup and gripping hand share one rigid transform, including during the pause at the lips.
   const a=.014+.046*sip
   const [x,y]=fromPoint(mix(402,mouthX,sip),mix(302,mouthY,sip)-12*sin(sip*PI),a,3,club?127:119,club?682:667)
   shift(right,x,y,494-52*sip,346-43*sip,a,3,ease(drink/.26))
  }
  return [left,right]
 }
 function knit(extension){
  const [fill,shine,edge,shadow]=[['#f7eff5','#ffffff','#bca1b4','#e2cddc'],['#f6a387','#ffd6af','#af5751','#d78172'],['#b797dc','#ead4ff','#6f5797','#9876bc']][k]
  const L=-extension
  g.save()
  g.beginPath();g.moveTo(L,-26)
  g.bezierCurveTo(L-18,-25,L-26,-12,L-23,3)
  g.bezierCurveTo(L-26,17,L-14,26,L+1,25)
  g.bezierCurveTo(L*.7,28,-32,24,-26,21)
  g.bezierCurveTo(-19,23,-14,20,-7,14)
  g.lineTo(-9,-13);g.quadraticCurveTo(-15,-24,-27,-23)
  g.bezierCurveTo(-36,-28,L*.7,-24,L,-26);g.closePath()
  g.fillStyle=v(-26,25,shine,fill,fill,fill,shadow,edge);g.fill()
  g.lineWidth=1.0;g.strokeStyle=edge+'ad';g.stroke();g.clip()
  group(0,0,0,()=>{
   // Folds converge on the cuff. A second crease catches light near the elbow.
   shape('M-11 12Q-24 8 -24 -14Q-25 -6 -34 -3Q-31 10 -50 18L-36 15Q-44 21 -64 22L-45 28L-2 26Z',shadow+'c7')
   shape('M-26 -24Q-30 -17 -44 -15Q-25 -15 -27 -4Q-27 -13 -18 -15Z',shadow+'9c')
   line('M-31 -21Q-27 -19 -33 -14M-28 15Q-24 12 -25 3M-22 21Q-19 19 -23 10',edge+'aa',1.1)
   line('M-40 -18Q-31 -17 -32 -26M-40 14Q-30 10 -30 1',shine+'92',2)
  })
  group(L,0,0,()=>{
   shape('M-25 4Q-15 16 -6 17L-13 14Q0 18 18 17Q8 22 29 21L22 27L-21 29Z',shadow+'99')
   line('M-12 -19Q2 -9 5 6M-18 -8Q-4 -7 0 -3',edge+'6e',1.3)
   line('M-18 -14Q-11 -17 -7 -16M-2 -18Q8 -19 17 -16',shine+'98',2.6)
  })
  // The folds retain detail when the moving forearm points toward the viewer.
  // Use a common fabric shading layer along the arm, underneath the cuff.
  g.save()
  g.globalCompositeOperation='multiply';g.globalAlpha=k===0?.3:.39
  g.drawImage(sleeves,338,26,740,268,L-29,-32,extension+33,61)
  g.restore()
  if(k===0){
   line('M-22 -24Q-12 0 -22 24 M-26 -25Q-16 0 -26 25',edge+'b8',1.15)
   line('M-31 9C-38 21 -52 3 -42 -1C-34 -3 -35 6 -41 5M-42 -1Q-47 -12 -55 -5Q-65 8 -71 1',edge+'9e',1.7)
  }
  g.restore()
  shape('M-18 -17L-1 -14Q5 0 -1 15L-18 17Q-12 -2 -18 -17',v(-16,17,shine,fill,shadow),edge,1.2)
  for(let v1=-11;v1<14;v1+=4)line('M-15 '+v1+'l14 0',edge+'90',.85)
 }
 function forearm(i,h,j){
  const [x,y,u,v]=[j.x,j.y,j.u,j.v]
  let a=Math.atan2(v-y,u-x),len=Math.hypot(u-x,v-y)
  let [xx,yy,ww,hh,ox,oy,end]=[
    [172,0,1432,300,360,206,1579],
    [172,301,1432,292,360,502,1579],
    [172,594,1432,293,360,800,1579]
  ][k]
  // At high foreshortening the tuck folds over the cuff rather than flattening the whole sleeve.
  let depth=clamp(j.z/150)
  let extension=Math.max(30,len+4)
  let thickness=[.154,.16,.158][k]*(1+.044*depth)
  if(club&&y>284){
   const cx=(x+u)*.5
   oval(cx,Math.max(y,v)+23,Math.max(42,Math.abs(x-u)*.68+19),12,glow(cx,y+20,65,'#74412d40','#61251000'))
  }
  group(u,v,a,()=>{
   if(club)return knit(extension)
   // Keep a round cuff at the elbow even when the lower arm points toward the viewer.
   const middle=18,rad=22,cut=520
   g.drawImage(sleeves,xx,yy,cut-xx+3,hh,-extension-rad,(yy-oy)*thickness,rad+middle+.6,hh*thickness)
   g.drawImage(sleeves,cut,yy,end-cut+17,hh,-extension+middle,(yy-oy)*thickness,extension-middle+3,hh*thickness)
  },1,i?-1:1)
  if(h.id===0||h.id===1)oval(u+(i?-32:30),v+16,39,5,glow(u+(i?-32:30),v+16,39,'#65416538','#59365000'))
  const size=zHand[h.id]/handArt[h.id][6]
  artHand(h.id,u,v,h.a,h.flip,1,size)
  if(!club&&i===1&&k===1&&drink>.015&&drink<.25){
   let power=sin(PI*ease(drink/.26))
   let ax=u-56,ay=v-27
   alpha(power,()=>{
    oval(ax,ay,43,43,glow(ax,ay,43,'#fffcead9','#ffd97b00'))
    for(let j=0;j<5;j++){
     let a=j*TAU/5+drink*3
     star(ax+23*cos(a),ay+20*sin(a),6+3*sin(t*4+j),'#fff5ae',a)
    }
   })
  }
  if(h.id===3&&sip<.88){
   const xx=u-57,yy=v-37
   for(let n=0;n<2;n++){
    let f=(n*.5+t*.64)%1
    alpha(.64*(1-sip)*sin(f*PI),()=>line('M'+(xx+12*n)+' '+(yy-25*f)+'q'+(4*sin(t*3+n))+' -7 0 -12t1 -10','#fff5d9',1.1))
   }
  }
 }
 function draw(){
  g.setTransform(canvas.width/720,0,0,canvas.height/(layerOnly?480:420),0,0)
  g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high'
  g.lineJoin=g.lineCap='round'
  scenery()
  if(!loaded())return
  score()
  let plan=hands()
  let joints=rig.solve(plan)
  oval(360,354,159,16,'#6b372448')
  if(layerOnly)desk(g,k)
  rig.paint(g,expressions)
  group(360,0,0,()=>{g.translate(-360,0);book()},pageScale,1)
  forearm(0,plan[0],joints[0])
  forearm(1,plan[1],joints[1])

  emotes()
 }

 // Timed gestures mix continuously between task states. Inactive time never advances the actor.
 let readTime=0,writeTime=0,headLag=0,quiet=false,offset=0
 function motion(step){
  dt=step;t+=step;elapsed+=step
  let settle=1-Math.exp(-step*6.4)
  const release = scene==='idle'?1:1-ramp(drink,.06,.5)
  const readyToWrite=release*(1-ramp(think,.1,.65))
  w=mix(w,+(scene==='write')*readyToWrite,settle)
  r=mix(r,+(scene==='read')*release,settle)
  idle=clamp(1-w-r)
  if(w>.1)writeTime+=step
  if(r>.1)readTime+=step
  let u=(t+offset)%[19.7,25.9,22.4][k]
  let touched=t-touchTime,ok=t-cheer,no=t-fail
  let joy=pulse(ok,0,.21,1.12,2.13)
  let pat=pulse(touched,0,.15,1,1.7)
  const iw=idle*ease(elapsed/.5)
  const f=readTime%8.75
  // Each sitter has a different way of pausing. Only the active reader
  // moves pages and only the active writer picks up a pen.
  const ponder=k===0&&!quiet?Math.max(pulse(u,3.8,4.86,7.95,9.03),pulse(u,14,14.9,16.4,17.5)):0
  const nod=k===1?pulse(u,14.42,15.01,15.22,15.94):0
  const hold=k===1?Math.max(.33,
                           pulse(u,4.45,5.87,7.24,8.87),pulse(u,20.4,21.84,22.6,24.16)):0
  const hello=k===2?Math.max(pat,pulse(u,.02,.68,1.93,2.69),pulse(u,15.4,16.3,17.82,18.6)):0
  const grin=k===2?pulse(u,.51,.83,1.8,2.29):0
  const thinking=r*pulse(f,3.31,4.19,6.17,7.17)+iw*ponder
  think=mix(think,scene==='write'?0:thinking,settle)
  drink=mix(drink,scene==='idle'?hold*iw:0,settle)
  wave=mix(wave,iw*hello,settle)
  greet=mix(greet,k===2?Math.max(joy,pat*idle*.83):0,settle)
  snooze=k===2?iw*pulse(u,7.88,8.86,11.74,12.62)*(1-pat):0
  nap=clamp(snooze+drink*.24+iw*nod*.48)
  gesture=Math.max(pat*idle,iw*grin,iw*(k===2?pulse(u,12.72,13.16,13.55,14.21):0))
  smile=clamp(joy+pat+gesture*.75+iw*nod*.48)
  happy=Math.max(joy,pat*.29)
  surprise=pulse(no,0,.15,1.4,2.3)
  const eyeTime=t+[.14,2.15,1.5][k]
  blink=Math.max(gauss(eyeTime%[4.2,4.88,3.7][k]-2.62,.091),gauss(eyeTime%[8.4,7.1,5.11][k]-2.89,.082),nod*iw*.9)
  flick=gauss(t%4.9-3.7,.11)+gauss(t%4.9-4.09,.09)+.87*gesture
  let prog=(writeTime/[2.06,2.28,1.84][k])%4,j=Math.floor(prog),part=prog-j,a=ease(part/.84),returning=ramp(part,.84,1)
  strokeTime=j+a
  let lift=sin(returning*PI)
  tipX=360+mix(-100-j*5+a*(79+j*5),-100-((j+1)%4)*5,returning)
  tipY=mix(inkY(j,a),344+((j+1)%4)*11,returning)-14*lift
  gaze=clamp((tipX-360)/81,-1,1)*w+sin(3.9*readTime)*r
  bend=clamp(w*(.89+.08*sin(writeTime*6)-.13*lift)+r*(.8-.79*think+.065*cos(readTime*4))+nap*.75+drink*.23)
  let following=clamp(1-(t-mouseTime-1)*.82)*idle
  let outX=mx*following+idle*(1-following)*[.31,.27,.38][k]*sin(t*[.77,.51,1.15][k]+k*1.7)
  let outY=my*following+idle*(1-following)*.21*sin(t*[.96,.78,1.43][k]+k*1.33)
  px=mix(px,outX,settle);py=mix(py,outY,settle)
  const drift=[.018,.029,.04][k]*sin(t*[1.07,.78,1.42][k]+k*2)
  roll=drift+(club?[.078,.11,.216][k]:.13)*gesture-.155*think+.04*wave-.13*w-.05*r+.135*nap+px*.045+sin(6.2*t)*.017*bend
  headLag=mix(headLag,roll,1-Math.exp(-dt*4))
 }
 function setScene(v,otherReading=false){
  quiet=otherReading
  if(v===scene)return
  scene=v;elapsed=0
  if(scene==='write')writeTime=0
  if(scene==='read')readTime=0
 }
 function actor(i){
  k=i;c=pals[i];t=elapsed=offset=0;scene='idle';quiet=false;touchTime=cheer=fail=-50;mouseTime=-5
  w=r=think=drink=wave=greet=px=py=readTime=writeTime=headLag=roll=0
  motion(.01);draw()
 }
 function tick(now){
  if(!play||document.hidden||!canvas.isConnected||!canvas.offsetWidth){last=0;return}
  if(last&&now-last<(canvas.width>1100?21:30))return
  let d=last?Math.min(.07,(now-last)*.001):.016
  last=now;motion(d);draw()
 }
 function follow(x,y){mx=clamp(x,-1,1);my=clamp(y,-1,1);mouseTime=t}
 function aim(e){
  let rect=canvas.getBoundingClientRect()
  if(!rect.width)return
  mx=clamp(((e.clientX-rect.left)/rect.width-.5)*1.7,-1,1)
  my=clamp(((e.clientY-rect.top)/rect.height-.35)*1.8,-1,1)
  mouseTime=t
 }
 bg.addEventListener('load',draw)
 function pause(v){play=!v;last=0;if(!play)draw()}
 function step(v){while(v>0){let d=Math.min(v,1/30);motion(d);v-=d}draw()}
 function react(type='pet'){if(type==='pet')touchTime=t;else if(type==='done')cheer=t;else fail=t}
 actor(0)
 function idleShow(){ t=Math.max(2.5,t);wave=0;greet=0;
   scene='idle';elapsed=.5;offset=[4.1,4.2,8.1][k]-t;cheer=touchTime=-50
 }
 // A progressive image exposes dimensions before drawImage can copy its pixels.
 // The first pose snapshots the whole portrait, subsequent frames refresh only the face.
 function loaded(){return !!((layerOnly||bg.complete&&bg.naturalWidth)&&props.width&&tools.complete&&tools.naturalWidth&&sleeves.width&&queen.complete&&queen.naturalWidth)}
 return {actor,setScene,tick,aim,follow,pause,react,step,idleShow,loaded,frame:()=>({backend:rig.backend(),joints:rig.joints(),scene,t,chinX,chinY,mouthX,mouthY,clearance,neckGap,tipX,tipY,flip,think,drink,bend,elapsed,wave,greet,nap,readTime})}
}


window.makeStudioActor=makeStudioActor
