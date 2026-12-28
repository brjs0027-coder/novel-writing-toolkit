// The black-cat fallback has its own pencil and open pages. All coordinates
// below are in the source vector's 240-unit space or the 720-unit desk.
import {desk} from './desk.js'
const {sin,cos,PI}=Math
const ramp=t=>Math.min(1,Math.max(0,t))
const ease=t=>ramp(t)**2*(3-2*ramp(t))
const shapes=new Map()
function path(g,d,fill,stroke,w=2){
 let p=shapes.get(d)
 if(!p){p=new Path2D(d);shapes.set(d,p)}
 if(fill){g.fillStyle=fill;g.fill(p)}
 if(stroke){g.strokeStyle=stroke;g.lineWidth=w;g.stroke(p)}
}
function portrait(g,image,x,y,size,time,mood){
 g.save()
 g.translate(x,y);g.scale(size/240,size/240)
 g.drawImage(image,0,0,240,240)
 const phase=(time%3)/3
 const shut=mood==='rest'?1:Math.max(0,1-Math.abs(phase-.53)*16)
 if(shut>0){
  // Follow the same slanted brow to cover the whole lid, including its rim.
  g.save()
  g.lineJoin='round';g.lineCap='round'
  for(let r=0;r<2;r++){
   if(r){g.translate(236,0);g.scale(-1,1)}
   g.save()
   g.beginPath();g.moveTo(37,84);g.lineTo(106,99)
   g.lineTo(107,104+shut*20);g.lineTo(37,88+shut*32);g.closePath();g.clip()
   path(g,'M38 87L101 102L101 118L75 123L47 115Z','#40322c')
   path(g,'M37 89L101 105',null,'#241812',4.3)
   g.restore()
  }
  g.restore()
 }
 g.restore()
}
export function catAtRest(g,image,t,mood){
 g.translate(256,340)
 g.rotate(sin(t*2*PI/3)*.036)
 portrait(g,image,-188,-188,376,t,mood)
}
const paper='#fff9e9',outline='#63402d'
function page(g,phase){
 path(g,'M253 322Q297 303 360 319Q411 305 467 320L493 386Q427 370 363 393Q306 376 229 386Z','#ce7823',outline,3)
 path(g,'M256 314Q295 302 360 317Q412 301 466 313L485 379Q426 369 362 387Q309 369 239 379Z',paper,outline,2.2)
 path(g,'M360 317L362 387M255 366Q309 358 349 370M378 367Q411 360 464 364',null,'#c7a783',2.1)
 path(g,'M273 329Q305 326 341 335M269 341Q302 335 342 346M262 353Q304 346 346 357M378 333Q409 325 449 329M376 344Q414 336 450 340M382 353Q425 346 456 353',null,'#91755f',3.1)
 path(g,'M266 343Q280 339 311 342M404 343C401 331 455 329 453 340Q443 351 404 342',null,'#ed5933',2)
 path(g,'M393 378L407 375L412 406L403 401L398 408Z','#e34826','#77391d',1.7)
 const turn=(phase+.06)%1
 if(turn>.63&&turn<.96){
  const a=ease((turn-.63)/.33)*PI, c=cos(a),h=sin(a)
  g.save();g.beginPath();g.moveTo(360,317)
  g.quadraticCurveTo(360+c*56,301-42*h,360+c*106,313-49*h)
  g.lineTo(362+c*123,379-61*h)
  g.quadraticCurveTo(362+c*60,369-31*h,362,387)
  g.closePath();g.fillStyle=c>0?'#f9ebca':'#fffdf7';g.fill()
  g.strokeStyle='#bb8657';g.lineWidth=1.7;g.stroke();g.restore()
 }
}
function note(g,phase){
 path(g,'M255 317H465L486 386H234Z','#fbdda6',outline,2)
 path(g,'M255 313H465L483 381H237Z',paper,outline,2.2)
 path(g,'M268 326H432M265 341H451M261 357H455M254 370H388',null,'#b994643f',2)
 path(g,'M278 324H332M339 324H369M375 324H407M274 338H317M324 338H411M270 352H321M330 352H350M391 352H417M267 366H335',null,'#8a725c',3.2)
 const p=(phase*3)%1, line=Math.floor(phase*3)
 g.save();g.globalAlpha=1-ease((phase-.96)/.04)
 const pen=ease(p/.72)
 g.lineWidth=2.6;g.strokeStyle='#d7401b'
 for(let n=0;n<=line;n++){
  const q=n===line?pen:1, v=328+n*14
  g.beginPath();g.moveTo(307,v);g.quadraticCurveTo(307+40*q,v+2,307+87*q,v-1);g.stroke()
 }
 g.restore()
}
function arm(g,x,y,left){
 g.lineCap='round'
 const a=left?299:419
 for(const [width,color] of [[44,'#251915'],[37,'#45362f']]){
  g.beginPath();g.moveTo(a,277)
  g.quadraticCurveTo(left?273:448,286+(y-290)*.22,x,y)
  g.lineWidth=width;g.strokeStyle=color;g.stroke()
 }
}
function paw(g,x,y,roll){
 g.save();g.translate(x,y);g.rotate(roll)
 path(g,'M-20 -6C-15 -20 19 -19 21 -5C30 19 1 25 -15 17Q-26 12 -20 -6Z','#493831','#241714',3.5)
 path(g,'M-8 18Q-14 12 -8 6M6 19Q0 11 6 6',null,'#241714',2.6)
 path(g,'M-14 -6Q-7 -12 4 -11',null,'#836551',2)
 g.restore()
}
function reach(g,phase,entrance){
 // Pick the pencil up from the right ear, rotate it around the grip and
 // return it on the reverse trip. Both the tip and the paw share one pivot.
 const p=(phase*3)%1,line=Math.floor(phase*3)
 const pen=ease(p/.72),back=ease((p-.73)/.27)
 const u=ease((entrance-.66)/.32),reach=ease((entrance-.545)/.124)
 const angle=-2.392+(PI-.19+.06*sin(6*p))*u
 const x=307+87*pen*(1-back)
 const y=328+line*14+14*(line===2?-2:1)*back-10*sin(back*PI)+sin(6*PI*p)*.9
 const cx=461+(x+sin(angle)*46-461)*u+37*sin(u*PI)
 const cy=132+(y-cos(angle)*46-132)*u
 const hx=425+(cx-425)*reach,hy=281+(cy-281)*reach
 arm(g,hx,hy,false)
 g.save();g.translate(cx,cy);g.rotate(angle);g.translate(0,46)
 path(g,'M-7 -87L-7 -15L0 0L7 -15L7 -87Z','#ffce77','#41291d',2)
 path(g,'M-7 -86L-7 -14L-3 -17L2 -14L7 -17L7 -86Z','#e6441c','#57281a',2)
 path(g,'M-3 -80L-3 -21',null,'#ffa269',2.6)
 path(g,'M-7 -91Q0 -98 7 -91L7 -81H-7Z','#ffad79',outline,2)
 path(g,'M-2 -5L0 0L2 -5Z','#392315','#392315',1.8)
 g.restore()
 paw(g,hx,hy,.28+.67*(1-u))
}
export function catAtDesk(g,image,t,read,entrance){
 g.save();g.translate(256,538);g.scale(1.09,1.09);g.translate(-360,-462)
 g.lineJoin='round';g.lineCap='round'
 path(g,'M274 312Q268 259 311 228H403Q454 254 442 312Z','#382c26','#241714',4)
 path(g,'M334 262L354 294L359 285L364 296L384 260Z','#f8d2a0')
 portrait(g,image,213,68,294,t,read?'read':'write');desk(g,-1)
 const phase=entrance<1?0:((t-.4+8)%4)/4
 if(read)page(g,phase)
 else note(g,phase)
 arm(g,272,312,true);paw(g,272,312,-.2)
 if(read){
  const lift=Math.sin(PI*ease(((phase+.06)%1-.63)/.33))
  const x=448-24*lift,y=312-16*lift
  arm(g,x,y,false);paw(g,x,y,.18+lift*.4)
 }else reach(g,phase,entrance)
 g.restore()
}
