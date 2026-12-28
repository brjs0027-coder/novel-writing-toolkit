'use strict';
(()=>{
 addWords(`
玩一会儿|Play a bit|遊ぶ
白龙拾晶|Ice crystals|白竜の宝石
大小姐的茶会|Tea party|お嬢様の茶会
猫爪追星|Star paws|星あつめ
本局得分|Score|スコア
个人最佳|Best|ベスト
连击|Streak|連続
轮次|Round|ラウンド
看顺序|Watch|見る
轮到你啦|Your turn|あなたの番
再看一次|Replay|もう一度見る
读秒|Time|残り
开始游戏|Start|スタート
再玩一局|Play again|もう一度
重新开始|Restart|やり直す
暂停游戏|Pause|一時停止
继续游戏|Resume|再開
游戏暂停|Paused|一時停止中
这轮记对了|Perfect round|正解！
全部记对啦|Perfect tea party|全問正解！
新纪录！|New best!|新記録！
这局结束啦|Round over|おしまい
换个玩法|Choose a game|遊びを選択
草莓挞|Strawberry tart|いちごタルト
红茶|Black tea|紅茶
猫猫饼干|Cat biscuit|猫クッキー
薄荷马卡龙|Mint macaron|ミントマカロン
星星|Star|星
墨团|Ink blob|インク
第 {0} 格|Tile {0}|マス {0}
移动或拖动小篮接冰晶，避开墨团。也可用左右方向键。|Move or drag the basket to catch crystals. Avoid ink. You can use ← and →.|かごを動かして宝石を集め、インクを避けよう。← → キーも使えます。
记住亮起的茶点，按顺序点回去。也可按数字 1–4。|Watch the treats light up. Repeat the order by tapping or using 1–4.|光った順におやつをタップ。数字キー 1〜4 でも遊べます。
点星星躲墨团，也可按数字 1–9。|Tap stars, dodge the ink. You can also use keys 1–9.|星をタップしてインクを避けよう。数字キー 1〜9 も使えます。
每次 +10，连击有加成。碰到墨团 −5。|+10 per hit, plus streak bonuses. Ink costs 5.|成功で＋10、連続ボーナスあり。インクは−5。
每轮可重播一次、答错一次。两者均重算本轮，答错另扣 5 分。|One replay and one retry per round. Both reset the round’s points. Mistakes cost 5.|各回で再生と再挑戦が 1 度ずつ可能。その回の得点はリセットされ、間違いはさらに −5 点。
我藏的冰晶，找得到吗？|Can you find my hidden crystals?|私の宝石、見つけられる？
奶茶要热的，谜题也要趁热。|Tea and puzzles are best served warm.|紅茶も謎解きも、温かいうちに。
星星跑掉啦！快伸爪！|Stars on the loose! Paws out!|星が逃げたよ！おててを出して！
左边的口袋，装得下整个冬天。|My left pocket holds a whole winter.|左のポケットには冬が丸ごと入るの。
茶还没凉，先玩一局吧。|One round before the tea gets cold?|紅茶が冷める前に、ひと遊び。
我的爪爪准备好了！|My paws are ready!|肉球の準備はできたよ！
闪闪发亮，收好啦。|Another sparkle for you.|きらきら、大切にしてね。
这颗星星送给你！|A little star for you!|この星、あげるね！
沾到墨了，拍拍手再来。|Inky fingers! Shake it off.|インクがついた。手を払って、もう一度。
先看我点，别急哦。|Watch me first.|まずは見ていてね。
这次换你请客。|Your turn to host.|今度はあなたがおもてなし。
再给你看一遍。|One more look.|もう一度見せるね。
差一点，记住开头。|So close! Remember the first one.|惜しい！ 最初のひとつ、覚えてね。
这份点心就归你啦。|You earned this treat.|このおやつはあなたのもの。
呼，等你回来。|I'll wait right here.|ここで待ってるね。
休息好了，继续写故事吧。|Ready for the next page?|次のページ、書こうか。
{0} 连击！|{0} in a row!|{0} 連続！
`)
 const names=['白龙拾晶','大小姐的茶会','猫爪追星']
 const instructions=['移动或拖动小篮接冰晶，避开墨团。也可用左右方向键。','记住亮起的茶点，按顺序点回去。也可按数字 1–4。','点星星躲墨团，也可按数字 1–9。']
 const treats=['草莓挞','红茶','猫猫饼干','薄荷马卡龙']
 const intros=['我藏的冰晶，找得到吗？','奶茶要热的，谜题也要趁热。','星星跑掉啦！快伸爪！']
 const hellos={GPT:'左边的口袋，装得下整个冬天。',Claude:'茶还没凉，先玩一局吧。',Gemini:'我的爪爪准备好了！'}
 const W=360,H=240,tau=2*Math.PI
 const clamp=(n,lo,hi)=>Math.max(lo,Math.min(n,hi)),rand=n=>Math.floor(Math.random()*n)
 // All artwork uses a single logical coordinate system shared by pointer and keyboard input.
 function path(g,d,color,line,width=1.6){
  const p=new Path2D(d)
  if(color){g.fillStyle=color;g.fill(p)}
  if(line){g.lineWidth=width;g.strokeStyle=line;g.stroke(p)}
 }
 function oval(g,x,y,rx,ry,c,line,width=1.5){
  g.beginPath();g.ellipse(x,y,rx,ry,0,0,tau)
  if(c){g.fillStyle=c;g.fill()}
  if(line){g.lineWidth=width;g.strokeStyle=line;g.stroke()}
 }
 function gradient(g,from,to,y=H,top=0){
  const v=g.createLinearGradient(0,top,0,y)
  v.addColorStop(0,from);v.addColorStop(1,to);return v
 }
 function at(g,x,y,size,draw,tilt=0){
  g.save();g.translate(x,y);g.scale(size,size);g.rotate(tilt);draw(g);g.restore()
 }
 function text(g,s,x,y,size,c){
  g.textAlign='center';g.textBaseline='middle'
  g.fillStyle=c;g.font='bold '+size+'px "Segoe UI","Microsoft YaHei",sans-serif';g.fillText(s,x,y)
 }
 function gleam(g){path(g,'M0 -9Q1 -1 7 0Q1 1 0 9Q-1 1 -7 0Q-1 -1 0 -9','#fff')}
 function face(g,x=0,y=0,ink='#774454'){
  for(const s of [-1,1]){
   oval(g,x+s*7,y,1.65,2.5,ink);oval(g,x+s*11,y+3,2.5,1.6,'#f89091')
  }
  at(g,x,y+1,1,c=>path(c,'M-2 0Q0 3 2 0',null,ink,1.2))
 }
 function halo(g,x,y,r,color){
  const glow=g.createRadialGradient(x,y,1,x,y,r)
  glow.addColorStop(0,color);glow.addColorStop(1,color.slice(0,7)+'00')
  g.fillStyle=glow;g.fillRect(x-r,y-r,r*2,r*2)
 }
 function pine(g){
  for(let i=0;i<3;i++){
   at(g,0,i*7,1+i*.21,c=>{
    path(c,'M0 -9L-8 5L0 7L8 5Z','#84abcf')
    path(c,'M0 -9V7L-8 5Z','#b2d7ef')
    path(c,'M0 -9L-6 2L-3 1L0 3L2 1L6 2Z','#f4feff')
   })
  }
 }
 function flake(g){
  for(let n=0;n<6;n++){
   path(g,'M0 0V-7M-2 -6L0 -4L2 -6',null,'#fff9',1.2)
   g.rotate(tau/6)
  }
 }
 function crystal(g){
  path(g,'M0 -18L12 -8L10 7L0 18L-10 7L-12 -8Z','#82e5ff','#fff',3)
  path(g,'M0 -18L12 -8L5 -5L-5 -5Z','#d2fbff')
  path(g,'M-12 -8L-5 -5L0 -18Z','#a8d8f5')
  path(g,'M0 18L-10 7L-5 -5L6 -5Z','#51bbeb')
  path(g,'M0 18L5 -5L12 -8L10 7Z','#618ae0')
  path(g,'M-5 -5L0 18L5 -5Z','#9df3ff')
  path(g,'M-12 -8L-5 -5H5L12 -8M-5 -5L0 18L5 -5',null,'#fff9',1)
  at(g,-4,-6,.54,gleam)
 }
 function blot(g){
  path(g,'M-15 3Q-18 -7 -7 -11Q0 -13 0 -21Q20 -10 15 5C11 21 -14 20 -15 3Z','#463766','#fbf3ff',2)
  oval(g,-9,-5,3,1.8,'#8773b7')
  for(let s of [-1,1])oval(g,s*6,1,2,3,'#e8eaff')
  path(g,'M-3 7Q0 3 3 7',null,'#fff',1.5)
  oval(g,14,-12,2.4,2.6,'#614b81')
 }
 function star(g){
  path(g,'M-4 -19Q0 -29 4 -19L10 -10L20 -8Q30 -7 22 1L15 8L16 18Q17 27 9 22L0 17L-9 22Q-17 27 -16 18L-15 8L-22 1Q-30 -7 -20 -8L-10 -10Z',gradient(g,'#fff4ae','#ffa949',20,-20),'#fff6ca',2.6)
  face(g,0,2)
  path(g,'M-2 -15Q-4 -10 -8 -7',null,'#fff',2.4)
 }
 function basket(g){
  path(g,'M-23 -3Q-16 -29 0 -26Q16 -29 23 -3',null,'#9c644b',4)
  path(g,'M-23 -3Q-16 -29 0 -26Q16 -29 23 -3',null,'#f9c689',2)
  path(g,'M-31 -5 L-25 13Q-25 18 -20 18H20Q25 18 25 13L31 -5Z','#ffd594','#b56c4d',1.6)
  for(let i=-2;i<=2;i++)path(g,'M'+(i*10)+' 0l'+(-i)+' 17',null,'#e8a05d',2)
  path(g,'M-26 9H26',null,'#f3ae63',2)
  path(g,'M-30 -8H30Q36 -8 33 0L30 1H-30Q-36 1 -33 -6Z','#fff0bd','#b56c4d')
  for(let side of [-1,1])at(g,0,-5,1,c=>{
   c.scale(side,1)
   path(c,'M-1 -1L10 -9L14 -1L11 4Z','#aadfff','#5c8cc3',1.6)
   path(c,'M0 1L11 3L15 14L10 10L7 14Z','#88bef1')
  })
  at(g,0,2,.46,star)
 }

 function tea(g,i){
  const edge='#a66349'
  if(i===0){
   path(g,'M-31 1L-26 17Q0 25 26 17L31 1Z','#f7b553',edge)
   for(let x=-20;x<=20;x+=8)path(g,'M'+x+' 5v12',null,'#d08342',2)
   oval(g,0,0,32,10,'#ffde92',edge)
   for(let x=-21;x<=21;x+=7)oval(g,x,-4,8,9,'#fff9ed','#f6c5b3')
   for(let x=-15;x<=15;x+=15)at(g,x,-12-(x===0?5:0),.9,c=>{
    path(c,'M0 13C-20 -2 -9 -17 0 -12C9 -17 20 -2 0 13Z','#fa6176','#b4415e')
    path(c,'M0 -8L-10 -14L-3 -13L0 -18L3 -13L10 -14Z','#65ad73')
    for(let j=0;j<3;j++)oval(c,(j-1)*5,j===1?4:-2,1,1.8,'#fff2b2')
   },x/31)
  }else if(i===1){
   oval(g,0,19,33,7,'#fff8f8',edge)
   oval(g,25,-1,10,9,null,edge,6);oval(g,25,-1,10,9,null,'#fff',3)
   path(g,'M-25 -14Q-24 19 -5 19H5Q24 19 25 -14Z','#fffdf6',edge)
   oval(g,0,-14,25,8,'#ffdc93',edge);oval(g,0,-13,22,6,'#cf7952')
   path(g,'M-15 -14Q-10 -18 0 -17',null,'#ffcf99',2.5)
   path(g,'M-6 -24Q-12 -28 -6 -34M5 -24Q0 -29 6 -34',null,'#fff',2.5)
   face(g,0,2)
  }else if(i===2){
   path(g,'M-22 -9Q-27 -36 -20 -30L-7 -20Q0 -22 8 -20L21 -30Q27 -35 23 -8C46 35 -46 35 -22 -9Z','#f6b363',edge,2)
   path(g,'M-20 -10L-20 -25L-9 -16Q0 -18 10 -16L20 -25L20 -9C38 30 -38 30 -20 -10Z','#ffe0a1')
   at(g,0,0,1.45,c=>face(c))
   path(g,'M-16 5L-22 4M16 5L22 4M-16 8L-22 10M16 8L22 10',null,edge,1.2)
  }else{
   at(g,0,-1,1,c=>{
    oval(c,0,7,29,15,'#80cebb','#458477')
    oval(c,0,2,30,12,'#fff7db','#58a290')
    path(c,'M-29 -5C-30 -32 30 -32 29 -5C27 9 -27 9 -29 -5Z','#b6eed6','#489886')
    for(let k=-24;k<=24;k+=6)oval(c,k,3-k*k/110,2.4,1.6,'#73c7ac')
    path(c,'M-18 -14Q-12 -19 -4 -19',null,'#f3ffff',3)
    face(c,0,-8)
   },-.18)
  }
 }
 const tile=(mode,i)=>mode===1?
  {x:99+i%2*162,y:67+Math.floor(i/2)*108,w:151,h:98}:
  {x:77+i%3*103,y:44+Math.floor(i/3)*76,w:94,h:69}
 function backdrop(g,mode){
  g.fillStyle=mode===0?gradient(g,'#799fe5','#e2f7ff'):mode===1?gradient(g,'#ffdcbf','#f8ae96'):gradient(g,'#443886','#b277ba')
  g.fillRect(0,0,W,H)
  if(mode===1){
   g.fillStyle='#fff4da38'
   for(let n=0;n<360;n+=22){g.fillRect(n,0,11,H);g.fillRect(0,n,W,11)}
  }else{
   for(let i=0;i<80;i++){
    let x=(i*117.39)%W,y=(i*41.85)%H
    if(i%7===1)at(g,x,y,.3+(i%5)/20,gleam)
    else oval(g,x,y,.6+i%2*.4,.6+i%2*.4,'#ffffffaa')
   }
   if(mode===0){
    halo(g,194,51,83,'#ecffffcc')
    oval(g,194,51,31,31,'#ffffff75')
    for(let i=0;i<3;i++)at(g,0,i*12,1,c=>path(c,'M-12 10Q114 88 224 36T390 46',null,'#b3fff02c',15))
    for(const [x,y,s] of [[0,51,1.3],[325,80,1],[29,130,.7],[72,87,.55],[295,24,.6]]){
     at(g,x,y,s,c=>path(c,'M-37 0Q-39 -15 -20 -15C-16 -41 14 -40 18 -18Q38 -19 39 0Z','#ffffff68'))
    }
    path(g,'M0 173L20 161L47 182L88 135L143 184L177 165L220 171L288 117L318 149L360 134V240H0Z','#adcae7')
    path(g,'M61 166L88 135L121 165L92 154L85 161L81 153ZM251 147L288 117L318 149L293 136L282 144L279 135Z','#ecfaff')
    path(g,'M0 177Q50 194 114 186T267 192Q318 163 360 166V240H0Z','#e6f4fa')
    for(let j=0;j<9;j++)at(g,j<4?16+21*j:365-(j-4)*21,189-(j%3)*4,.52+j%4*.14,pine)
    path(g,'M0 215Q88 185 211 216Q314 200 360 196V240H0Z','#f6fbff')
   }else{
    path(g,'M-2 43L35 20L68 57L117 29L136 59L169 6M248 212L298 146L325 196L351 172',null,'#fff4',1)
    for(const [x,y] of [[35,20],[68,57],[117,29],[136,59],[248,212],[298,146],[325,196],[351,172]])at(g,x,y,.53,gleam)
    halo(g,332,31,47,'#ffd7a66e')
    path(g,'M333 11C309 33 332 56 352 38C337 43 326 25 333 11Z','#ffedbf')
    at(g,343,23,.95,gleam)
    path(g,'M0 210Q17 183 44 202Q77 165 118 224Q215 199 244 229Q311 164 329 201Q341 195 360 180V240H0Z','#f1cbff69')
   }
  }
 }
 function drawTreat(g,i,lit,selected){
  const {x,y}=tile(1,i)
  at(g,x,y,lit?1.07:1,c=>{
   if(lit){c.shadowColor='#fffbd0';c.shadowBlur=18}
   oval(c,0,5,61,43,'#c175613e')
   oval(c,0,0,61,43,lit?'#fff289':'#fffbef',selected?'#f97a8c':lit?'#fff':'#cd8c68',lit?4:1.5)
   c.shadowBlur=0
   oval(c,0,0,55,38,null,lit?'#fbaa4a':'#eccb97',1.3)
   for(let n=0;n<20;n++){
    let phase=n*tau/20,x=50*Math.cos(phase),y=34*Math.sin(phase)
    if(n%5===0)at(c,x,y,.9,t=>path(t,'M0 3C-8 -3 -3 -5 0 -2C3 -5 8 -3 0 3',lit?'#dd8954':'#efaf94'))
    else oval(c,x,y,1.4,1.4,lit?'#fffefb':'#e8c48e')
   }
   oval(c,0,2,43,28,lit?'#f5a32746':'#ffd6a455')
   oval(c,0,18,28,7,'#c27a5933')
   at(c,0,lit?-6:0,1.15,t=>tea(t,i))
   if(lit){at(c,40,-20,.93,gleam);at(c,-39,16,.72,gleam)}
   oval(c,-49,-24,11,11,lit?'#d35f52':'#9b5a45','#fff',1.7)
   text(c,String(i+1),-49,-24,12,'#fff')
  })
 }
 function drawSky(g,i,lit,bad,scale){
  const {x,y}=tile(2,i)
  oval(g,x,y+4,43,33,'#3a24683b')
  oval(g,x,y,43,33,gradient(g,lit?'#fff1c799':'#f1e0fc63','#473275ab',y+34,y-33),lit?'#fff7e0':'#ecdcff93',1.4)
  at(g,x,y,1,c=>{
   path(c,'M-27 -19Q-17 -28 1 -28',null,'#ffffff9f',2.2)
   path(c,'M18 23Q25 20 30 15',null,'#ffffff80',1.3)
  })
  if(lit){
   if(!bad)halo(g,x,y,35,'#fff8bcc0')
   at(g,x,y,scale,bad?blot:star)
  }else at(g,x,y,.58,c=>{c.globalAlpha=.37;gleam(c)})
  oval(g,x-33,y-21,9,9,'#5d478f','#fff6',.8)
  text(g,String(i+1),x-33,y-21,11,'#fffcff')
 }
 function bestKey(actor,game){return 'writingRoom.pet.best.'+actor+'.'+game}
 function best(actor,game){
  try{const score=Number(localStorage.getItem(bestKey(actor,game)));return Number.isSafeInteger(score)&&score>=0?score:0}
  catch{return 0}
 }

 acts.petPlay=()=>{
  if(!live||!$('stage')||!dlg.open)return
  const actor=live.actor
  modal(ui('玩一会儿')+' · '+ui(petNames[actor]),`
  <section id="petPlay">
   <div class="playModes" role="group" aria-label="${E(ui('换个玩法'))}">${names.map((name,i)=>'<button data-game="'+i+'"><canvas width="86" height="86" aria-hidden="true"></canvas><span>'+E(ui(name))+'</span></button>').join('')}</div>
   <div id="playCoach"><div id="playBuddy"></div><span id="playTalk" role="status"></span></div>
   <div id="playStats">${['本局得分','连击','个人最佳','读秒'].map((key,i)=>'<div><small>'+E(ui(key))+'</small><b id="playStat'+i+'"></b></div>').join('')}</div>
   <div id="playField">
    <canvas id="playBoard" width="1080" height="720" tabindex="0" aria-describedby="playHint"></canvas>
    <div id="playCells"></div>
    <div id="playCurtain" hidden><div id="playMedals"></div><b id="playVerdict"></b><span id="playResult"></span></div>
   </div>
   <div id="playHint"></div>
   <div class="playButtons">
    <button id="playRestart">${icon('sync')}${E(ui('重新开始'))}</button>
    <button id="playAgain" hidden>${E(ui('再看一次'))}</button>
    <button id="playToggle" class="primary"></button>
   </div>
  </section>`)
  const root=$('petPlay'),board=$('playBoard'),g=board.getContext('2d'),cells=$('playCells')
  const talk=$('playTalk'),toggle=$('playToggle'),again=$('playAgain'),restart=$('playRestart'),curtain=$('playCurtain')
  const modes=[...root.querySelectorAll('[data-game]')]
  const stats=[0,1,2,3].map(i=>$('playStat'+i)),events=new AbortController()
  const on=(el,name,fn)=>el.addEventListener(name,fn,{signal:events.signal})
  const paper=document.createElement('canvas')
  paper.width=board.width;paper.height=board.height
  const bg=paper.getContext('2d')
  let game,state,t,dt,last,raf=0,score,run,high,fx,stars,record,painted
  let basketX,targetX,objects,next,starsAt,lastStar,bomb,spawn,arrow
  let sequence,phase,phaseStart,index,flashes,light,litUntil,mistakes,replayed,base,passed
  const motion=()=>!paused&&live.actor===actor&&!['running','pausing'].includes((active()||window.outsideJob)?.state)
  const say=(key,reaction)=>{
   talk.textContent=ui(key)
   if(reaction&&motion())live.perform(reaction,reaction==='cheer'?1.5:1)
  }
  $('playBuddy').append($('actor'))
  root.dispose=()=>{
   events.abort()
   cancelAnimationFrame(raf)
   if(motion())live.cancel()
   $('scene').append($('actor'))
   root.remove()
   updateDock()
  }
  function scorecard(){
   const metric=game===1?Math.min(5,passed+1)+' / 5':Math.max(0,Math.ceil(30-t))+' s'
   ;[score,run,high,metric].forEach((v,i)=>{if(stats[i].textContent!==String(v))stats[i].textContent=v})
  }
  function refresh(){
   root.dataset.play=state
   const ready=state==='ready',play=state==='play',end=state==='done'
   const title=ready?'开始游戏':play?'暂停游戏':end?'再玩一局':'继续游戏'
   toggle.innerHTML=icon(play?'pause':'play')+E(ui(title))
   restart.hidden=ready||end
   again.hidden=game!==1||!play
   again.disabled=replayed||phase!=='input'
   stats[3].previousElementSibling.textContent=ui(game===1?'轮次':'读秒')
   curtain.hidden=ready||play
   if(!curtain.hidden){
    $('playVerdict').textContent=ui(!end?'游戏暂停':record?'新纪录！':passed===5?'全部记对啦':'这局结束啦')
    $('playResult').textContent=ui('本局得分')+'  '+score+'   ·   '+ui('个人最佳')+'  '+high
    $('playMedals').innerHTML=end?[0,1,2].map(i=>i<stars?'<span>★</span>':'<i>☆</i>').join(''):icon('pause')
   }
   scorecard()
   for(const b of cells.children)b.disabled=!play||game===1&&phase!=='input'
  }
  function reset(i){
   cancelAnimationFrame(raf)
   game=i;state='ready';score=run=t=passed=stars=0;fx=[];arrow=0;high=best(actor,game);painted=null
   root.dataset.kind=String(i)
   basketX=targetX=180;next=.15;objects=[]
   sequence=[];phase='ready';light=-1;litUntil=0;replayed=record=false
   starsAt=lastStar=bomb=-1;spawn=0
   modes.forEach((b,j)=>b.setAttribute('aria-pressed',game===j))
   bg.setTransform(3,0,0,3,0,0);backdrop(bg,i)
   board.setAttribute('aria-label',ui(names[game]))
   $('playHint').innerHTML='<b>'+E(ui(instructions[game]))+'</b><small>'+E(ui(game===1?'每轮可重播一次、答错一次。两者均重算本轮，答错另扣 5 分。':'每次 +10，连击有加成。碰到墨团 −5。'))+'</small>'
   cells.replaceChildren()
   if(game)for(let j=0;j<(game===1?4:9);j++){
    const el=document.createElement('button'),{x,y,w,h}=tile(game,j)
    el.dataset.slot=j
    el.style.cssText='left:'+(x-w/2)/W*100+'%;top:'+(y-h/2)/H*100+'%;width:'+w/W*100+'%;height:'+h/H*100+'%'
    el.setAttribute('aria-label',game===1?ui(treats[j]):ui('第 {0} 格',j+1))
    el.onclick=()=>choose(j)
    cells.append(el)
   }
   say(intros[i]);refresh();draw()
  }
  function start(){
   reset(game)
   state='play'
   if(game===1)teach()
   else say(hellos[actor]||intros[game],'pet')
   if(game===2){next=0;skyStep()}
   refresh();draw();resume()
  }
  function finish(){
   state='done'
   const limits=[[60,160,280],[1,3,5],[60,150,260]][game]
   stars=limits.filter(v=>(game===1?passed:score)>=v).length
   high=Math.max(high,best(actor,game))
   record=score>high
   if(record){
    high=score
    try{localStorage.setItem(bestKey(actor,game),String(score))}catch{}
   }
   say(stars>=2?(game===1?'这份点心就归你啦。':game===2?'这颗星星送给你！':'闪闪发亮，收好啦。'):'休息好了，继续写故事吧。',stars>=2?'cheer':'pet')
   refresh();draw()
  }
  function resume(){
   state='play';last=performance.now()
   board.focus({preventScroll:true});cancelAnimationFrame(raf);raf=requestAnimationFrame(frame)
  }
  function pause(){
   if(state!=='play')return
   state='pause';arrow=0
   cancelAnimationFrame(raf)
   say('呼，等你回来。');refresh()
  }
  function toggleGame(){
   if(state==='play')return pause()
   if(state!=='pause')return start()
   say(game!==1?intros[game]:phase==='input'?'轮到你啦':'先看我点，别急哦。')
   resume();refresh()
  }
  function points(good,x,y){
   const gain=good?10+Math.min(6,2*Math.floor(++run/3)):-5
   score=Math.max(0,score+gain)
   if(!good)run=0
   fx.push({x,y,t,gain})
   if(game!==1){
    if(!good)say('沾到墨了，拍拍手再来。','think')
    else if(run%3===0)say(ui('{0} 连击！',run),'cheer')
    else if(run===1)say(game===2?'这颗星星送给你！':'闪闪发亮，收好啦。','pet')
   }
   scorecard()
  }
  function teach(retry=false){
   if(!retry){
    base=[score,run];mistakes=0;replayed=false
    if(!sequence.length)sequence=[rand(4),rand(4)]
    sequence.push(rand(4))
   }
   index=0;light=-1;flashes=0;phase='watch';phaseStart=t+.6
   say(!retry?'先看我点，别急哦。':mistakes?'差一点，记住开头。':'再给你看一遍。',!retry?'think':null)
   refresh()
  }
  function replay(wrong){
   ;[score,run]=base
   if(wrong){
    run=0;score=Math.max(0,score-5);base=[score,0]
    if(++mistakes>1)return finish()
   }else replayed=true
   teach(true)
  }
  function teaStep(){
   if(phase==='watch'){
    const elapsed=t-phaseStart,count=Math.floor(elapsed/.78)
    light=elapsed>=0&&elapsed% .78<.51?sequence[count]??-1:-1
    if(count>=sequence.length){
     phase='input';say('这次换你请客。');refresh()
    }else if(light>=0&&flashes!==count+1){
     flashes=count+1;talk.textContent=ui('看顺序')+'   '+flashes+' / '+sequence.length+'   ·   '+ui(treats[light])
    }
   }else if(phase==='next'&&t>=phaseStart){
    if(passed===5)finish()
    else teach()
   }else if(phase==='input'&&t>litUntil)light=-1
  }
  function choose(i){
   if(state!=='play'||game===0)return
   const {x,y}=tile(game,i)
   if(game===1){
    if(phase!=='input')return
    if(sequence[index]!==i){
     fx.push({x,y,t,gain:-5})
     return replay(true)
    }
    points(true,x,y)
    light=i;litUntil=t+.22
    index++
    if(index===sequence.length){
     phase='next';phaseStart=t+1;passed++;say('这轮记对了','cheer');refresh()
    }else talk.textContent=ui('轮到你啦')+'   '+index+' / '+sequence.length
   }else if(i===starsAt||i===bomb){
    points(i===starsAt,x,y)
    starsAt=bomb=-1;next=t+.17
   }
   draw()
  }
  function catchStep(){
   if(arrow)targetX=clamp(targetX+arrow*dt*294,34,W-34)
   basketX+=clamp(targetX-basketX,-dt*650,dt*650)
   if(t>=next){
    const bad=t>2&&Math.random()<.23
    const delta=.68-.24*t/30
    const vx=rand(27)-13, speed=110+2.3*t
    const x=clamp(33+Math.random()*(W-66),20-vx*2,W-20-vx*2)
    objects.push({x,y:-18,vx,speed,bad})
    next=t+delta
   }
   objects=objects.filter(item=>{
    item.y+=item.speed*dt;item.x+=item.vx*dt
    if(item.y>=188&&item.y<=211&&Math.abs(item.x-basketX)<40){
     points(!item.bad,item.x,191);return false
    }
    if(item.y>229){
     if(!item.bad)run=0
     return false
    }
    return true
   })
  }
  function skyStep(){
   if(t<next)return
   if(starsAt>=0)run=0
   starsAt=lastStar<0?rand(9):(lastStar+1+rand(8))%9
   lastStar=starsAt
   bomb=t>1.5?(starsAt+1+rand(8))%9:-1
   spawn=t;next=t+1.2-.57*t/30
  }

 function draw(){
  const demo=state==='ready'
  // Leave stationary trays and star grids on the canvas while waiting for input.
  const still=!fx.length&&game===1?[state,phase,sequence.length,light,flashes,index].join('/'):
   !fx.length&&game===2&&t-spawn>.1?[state,starsAt,bomb].join('/'):null
  if(still&&painted===still)return
  painted=still
  g.setTransform(3,0,0,3,0,0);g.lineJoin='round';g.lineCap='round'
  g.drawImage(paper,0,0,W,H)
  if(game===0){
   const falling=demo?[{x:74,y:53},{x:282,y:97,bad:true},{x:165,y:131},{x:229,y:37},{x:46,y:161}]:objects
   for(let i=0;i<7;i++)at(g,(i*97+13)%W,((i*59+15+t*12)%(H+20))-10,.65+i%3*.19,flake,t*.34+i)
   for(const o of falling){
    if(!o.bad){
     halo(g,o.x,o.y,27,'#ffffffa0')
     for(let n=0;n<3;n++)at(g,o.x+4*Math.sin(n*2+t*4),o.y-22-7*n,.44-.11*n,gleam)
    }
    at(g,o.x,o.y,o.bad?1.03:1.14,o.bad?blot:crystal,Math.sin(2.3*t+o.x)*.23)
   }
   oval(g,basketX,229,32,5,'#90bce166')
   const catchAge=t-(fx[fx.length-1]?.t??-10)
   const dip=catchAge<.3&&fx[fx.length-1].gain>0?Math.sin(Math.PI*catchAge/.3):0
   at(g,basketX,209+dip*3,1,basket,clamp((targetX-basketX)/300,-.1,.1))
  }else if(game===1){
   for(let i=0;i<4;i++){
    drawTreat(g,i,i===light,phase==='input'&&i===light)
    cells.children[i].setAttribute('aria-pressed',String(i===light))
   }
   if(!demo)for(let i=0;i<sequence.length;i++)oval(g,180+(i-(sequence.length-1)/2)*15,120,4.5,4.5,i<index?'#be485c':i<flashes&&phase==='watch'?'#fb9651':'#fff7ed','#d88564',1.1)
  }else{
   const target=demo?4:starsAt,ink=demo?2:bomb
   for(let i=0;i<9;i++){
    const lit=i===target||i===ink
    drawSky(g,i,lit,i===ink,(i===ink?1.33:1.05)*(demo?1:clamp(.75+(t-spawn)*3,.75,1)))
    const role=i===target?'star':i===ink?'ink':'blank'
    if(cells.children[i].dataset.item!==role){
     cells.children[i].dataset.item=role
     cells.children[i].setAttribute('aria-label',ui('第 {0} 格',i+1)+(lit?' · '+ui(i===ink?'墨团':'星星'):''))
    }
   }
  }
  fx=fx.filter(f=>t-f.t<.63)
  for(const f of fx){
   const p=(t-f.t)/.63
   g.globalAlpha=1-p*p
   for(let i=0;i<6;i++)at(g,f.x+Math.sin(i*tau/6)*p*44,f.y+Math.cos(i*tau/6)*p*39,.56*(1-p),gleam)
   const x=f.x,y=Math.max(13,f.y-17-32*p)
   oval(g,x,y,19,11,f.gain>0?'#705197':'#b54b68','#fff')
   text(g,(f.gain>0?'+':'')+f.gain,x,y,13,'#fff')
  }
  g.globalAlpha=1
 }
 function frame(now){
  if(!dlg.open||!root.isConnected||actor!==live.actor){
   if(root.isConnected)closePane()
   return
  }
  if(state!=='play')return
  if(now-last>1400){pause();return}
  if(now-last<16){raf=requestAnimationFrame(frame);return}
  dt=Math.max(0,(now-last)/1000);last=now
  if(game===1){t+=Math.min(.075,dt);teaStep()}
  else{
   // Sweep in small steps so a falling item cannot tunnel through the basket.
   let left=Math.min(30-t,dt)
   while(left>0){
    dt=Math.min(.016,left);left-=dt;t+=dt
    if(game===0)catchStep();else skyStep()
   }
   if(t>=29.999)return finish()
  }
  if(state==='play'){scorecard();draw();raf=requestAnimationFrame(frame)}
 }
 function move(e){
  if(game!==0||state!=='play')return
  const box=board.getBoundingClientRect()
  targetX=clamp((e.clientX-box.left)*W/box.width,34,W-34)
  if(motion())live.aim(targetX/W*2-1,.55)
 }
 on(board,'pointerdown',e=>{
  if(game===0&&state==='play'&&e.isPrimary){
   board.setPointerCapture(e.pointerId);move(e)
  }
 })
 on(board,'pointermove',e=>{if(e.isPrimary)move(e)})
 on(dlg,'keydown',e=>{
  if(e.ctrlKey||e.altKey||e.metaKey)return
  if(state==='play'&&game===0&&['ArrowLeft','ArrowRight'].includes(e.key)){
   e.preventDefault();arrow=e.key==='ArrowLeft'?-1:1
   if(!e.repeat)targetX=clamp(targetX+arrow*15,34,W-34)
  }else if(state==='play'&&game&&+e.key>=1&&+e.key<=cells.childElementCount&&!e.repeat){
   e.preventDefault();choose(+e.key-1)
  }else if(!e.repeat&&e.code==='Space'&&e.target===board){
   e.preventDefault();toggleGame()
  }
 })
 on(dlg,'keyup',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight')arrow=0})
 on(window,'blur',pause)
 on(document,'visibilitychange',()=>{if(document.hidden)pause()})
 on(toggle,'click',toggleGame)
 on(restart,'click',start)
 on(again,'click',()=>{if(state==='play'&&!replayed&&phase==='input')replay(false)})
 modes.forEach((el,i)=>{
  const c=el.querySelector('canvas').getContext('2d')
  c.translate(43,43);c.scale(1.6,1.6)
  if(i===0)at(c,0,0,1.24,crystal,.18)
  else if(i===1)at(c,0,3,.76,x=>tea(x,1))
  else star(c)
  on(el,'click',()=>{if(game!==i)reset(i)})
 })
 reset(actor==='Claude'?1:actor==='Gemini'?2:0)
 }
})()

