// The desk exists only while the pet is working. Units are the author's
// 720-wide writing stage; the body is behind it, paper and wrists above it.
export function desk(g,character=0,plain=false){
 const line='#9d654b'
 function path(d,c,b=line,w=1.8){
  let p=new Path2D(d)
  if(c){g.fillStyle=c;g.fill(p)}
  if(b){g.strokeStyle=b;g.lineWidth=w;g.stroke(p)}
 }
 function wood(a,b,y,h){const grad=g.createLinearGradient(0,y,0,y+h);grad.addColorStop(0,a);grad.addColorStop(1,b);return grad}
 g.save();g.lineJoin='round';g.lineCap='round'
 for(let x of [181,509]){
  g.save();g.translate(x,0)
  path('M0 396h28l-4 64q-9 7-19 1Z',wood('#986042','#d3926c',410,48))
  path('M7 431l3 24',null,'#f5c291',2.8);g.restore()
 }
 path('M179 394H540L532 437Q363 445 184 437Z',wood('#aa694c','#d79265',400,38))
 path('M169 312Q171 304 186 304H534Q549 304 552 314L577 392L576 406Q576 415 565 416H155Q144 415 144 406L143 392Z',wood('#d89b6d','#bb7552',386,33))
 path('M171 311Q174 300 186 300H533Q546 300 550 311L577 390Q579 400 565 400H155Q140 400 143 390Z',wood('#ebaf78','#ffdcaa',300,100))
 path('M147 394Q156 397 184 396H563Q569 396 573 392',null,'#ffebc4',4)
 path('M157 407H273M286 407H335M366 411H472M553 405H484M187 323H427M177 357H544M166 384H312M496 390H548',null,'#aa604147',1.7)
 path('M282 421H442V435H282Z','#df9d70','#af6948',1.3)
 path('M351 426q9 10 18 0',null,'#8b5641',4)
 path('M351 425q9 8 18 0',null,'#ffdf9e',2.9)
 if(plain){g.restore();return}
 // Manuscript tabs tucked into the edge.
 path('M471 400h28v37l-14-10-14 10Z',['#9bbfac','#eb9b77','#ae93ce'][character]||'#f7bc84','#895945',1.4)
 path('M478 407h13',null,'#fff5cd',2)
 g.restore()
}
