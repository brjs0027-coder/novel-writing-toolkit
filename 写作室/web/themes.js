'use strict'
// 本机偏好优先，未选时使用当前写作室部署的配色。
const roomThemes={
 ayan:['Max','#ffba12','#fffefd','soft'],
 calm:['暖纸','#b35970','#fffefb','soft'],
 cute:['可爱风','#cb5178','#fffafd','full'],
 classic:['青柠书房','#427562','#fffefa','none'],
 violet:['雾紫','#7557ab','#fefeff','soft']
}
const themeKey='xjRoomTheme',personalKey='xjRoomPalette'
const scheme=(name,night=false)=>{
 const [,accent,paper,decor]=roomThemes[name]
 return {name,accent,paper,decor,night}
}
function cleanTheme(obj){
 if(!obj||(!Object.hasOwn(roomThemes,obj.name)&&obj.name!=='custom'))return
 if(![obj.accent,obj.paper].every(c=>typeof c==='string'&&/^#[0-9a-f]{6}$/i.test(c))||!['none','soft','full'].includes(obj.decor))return
 return {name:obj.name,accent:obj.accent,paper:obj.paper,decor:obj.decor,night:!!obj.night}
}
function savedTheme(slot=themeKey){try{return cleanTheme(JSON.parse(localStorage.getItem(slot)))}catch{}}
const deployedTheme=()=>cleanTheme(H?.theme)||scheme('ayan',localStorage.xjTheme==='dark')
const roomTheme=()=>savedTheme()||deployedTheme()
function tint(a,b,t){
 const parts=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16))
 const x=parts(a),y=parts(b)
 return '#'+x.map((v,i)=>Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')).join('')
}
function luminance(hex){
 return [1,3,5].reduce((sum,p,i)=>{
  const x=parseInt(hex.slice(p,p+2),16)/255
  return sum+[.2126,.7152,.0722][i]*(x<=.04045?x/12.92:((x+.055)/1.055)**2.4)
 },0)
}
function applyRoomTheme(override){
 const v=override||roomTheme(),d=document.body,s=d.style
 d.classList.toggle('dark',v.night);d.dataset.decor=v.decor;d.dataset.theme=v.name
 const a=v.accent,p=v.paper
 $('themes').title=ui('主题与排版')+' · '+ui(roomThemes[v.name]?.[0]||'我的配色')
 // Keep ink legible on pale or highly saturated user colours.
 const rose=luminance(a)>.185?tint(a,'#150b16',.32):a
 const color=luminance(rose)>.18?tint(rose,'#1c1120',.28):rose
 const set=(k,val)=>s.setProperty('--'+k,val)
 const vars=['paper','garden','bg','soft','soft2','pur','violet','ribbon','line','tab','wash','haze','rose','accent','dim','ink','cream','peach','wood']
 for(const k of vars)s.removeProperty('--'+k)
 if(v.name==='custom'||v.name==='violet'){
  const base=v.night?tint(a,'#191821',.90):luminance(p)<.68?tint(p,'#ffffff',.86):p
  const tone=v.night?tint(a,'#ffffff',.65):color
  const wash=f=>tint(base,tone,f)
  Object.entries({paper:base,garden:wash(.085),bg:wash(.04),soft:wash(.14),soft2:wash(.055),pur:tone,violet:tone,ribbon:wash(.56),line:wash(.18),tab:wash(.10),wash:wash(.07),haze:wash(.16)+'90',rose:color,accent:tone,dim:v.night?'#d1c7d1':'#655b65',ink:v.night?'#fff6fc':'#362f3b',cream:wash(.06),peach:wash(.13),wood:tone}).forEach(([k,c])=>set(k,c))
 }
 document.querySelector('meta[name="theme-color"]').content=getComputedStyle(d).getPropertyValue('--paper').trim()
 // Keep the author's mark stable across colour schemes and language changes.
 requestAnimationFrame(resize)
}
function rememberTheme(v){
 if(v){
  localStorage.setItem(themeKey,JSON.stringify(v))
  if(v.name==='custom')localStorage.setItem(personalKey,JSON.stringify(v))
 }else{localStorage.removeItem(themeKey);localStorage.removeItem('xjTheme')}
 applyRoomTheme()
}
function switchNight(){const v=roomTheme();rememberTheme({...v,night:!v.night})}
window.addEventListener('storage',e=>{if(e.key===themeKey&&!$('themeEditor'))applyRoomTheme()})
acts.cuteToggle=()=>{
 const v=roomTheme()
 if(v.name==='cute'){
  const last=savedTheme('xjPreviousLook')
  rememberTheme(last&&last.name!=='cute'?last:scheme('ayan',v.night))
 }else{
  localStorage.setItem('xjPreviousLook',JSON.stringify(v))
  rememberTheme(scheme('cute',v.night))
 }
}
acts.themes=tab=>{
 let v=roomTheme(),custom=savedTheme(personalKey)||{...v,name:'custom'},confirmed=false
 const swatches=Object.entries(roomThemes).map(([name,[label,a,p,decor]])=>
  `<button type="button" ${name==='cute'?'id="cuteToggle"':''} data-scheme="${name}" style="--sw:${a};--base:${p}"><span class="sample"><i></i><b></b><em></em></span>${E(ui(label))}</button>`).join('')
 modal('主题与排版',`<section class="stack" id="themeEditor">
 <div class="schemes">${swatches}</div>
 <div class="themeDIY"><button id="personal">${E(ui('我的配色'))}</button>
 <label>${E(ui('主色'))}<input id="colorInk" type="color"></label><label>${E(ui('纸色'))}<input id="colorPage" type="color"></label></div>
 <div class="themeRow"><label>${E(ui('插画装饰'))}<select id="adorn"><option value="none">${E(ui('素净'))}</option><option value="soft">${E(ui('轻点缀'))}</option><option value="full">${E(ui('可爱满格'))}</option></select></label>
 <label class="check"><input type="checkbox" id="night">${E(ui('夜间模式'))}</label></div>
 <small>${E(ui('深色纸张会自动调浅，夜间模式会单独调整亮度。'))}</small>
 <details class="typePanel" ${tab==='type'?'open':''}>
  <summary>${E(ui('纸张与排版'))}<span id="typeSummary"></span></summary>
  <div class="typeDefaults">${field('fs','字号',localStorage.xjFs||19,'range','min="15" max="28" step="1"')}
  ${field('lh','行距',localStorage.xjLh||1.9,'range','min="1.4" max="2.5" step=".1"')}${check('sans','无衬线字体',localStorage.xjSans==='1')}</div>
  <p id="typePreview"></p>
  <small>${E(ui('字号、行距和字体只在本机应用。'))}</small>
 </details>
 <div class="themeFoot"><button id="followTheme">${E(ui('跟随部署'))}</button>${H?.local&&Object.hasOwn(H,'theme')?'<button id="themeAll">' +E(ui('设为部署默认'))+'</button>':''}<em></em><button class="primary" id="themeHere">${E(ui('应用到本机'))}</button></div>
 <small>${E(ui(savedTheme()?'当前使用本机偏好。':'当前跟随部署。'))} ${E(ui(H?.local?'设为默认后，跟随此部署的设备刷新即可生效。':'你可以为这台设备单独设置外观。'))}</small>
 </section>`)
 const sample=$('typePreview')
 sample.textContent=Array.from(body.value.slice(0,160).trim()||ui('写下一句灵感，让故事从这里开始。')).slice(0,64).join('')
 function previewType(){
  const size=value('fs'),line=value('lh')
  sample.style.fontSize=size+'px';sample.style.lineHeight=line
  sample.style.fontFamily=$('sans').checked?'var(--sans)':'var(--serif)'
  $('typeSummary').textContent=size+' px · '+Number(line).toFixed(1)
 }
 for(const id of ['fs','lh','sans'])$(id).oninput=previewType
 previewType()
 function show(){
  for(const b of document.querySelectorAll('[data-scheme]'))b.setAttribute('aria-pressed',b.dataset.scheme===v.name)
  $('personal').setAttribute('aria-pressed',v.name==='custom')
  $('colorInk').value=v.accent;$('colorPage').value=v.paper
  $('adorn').value=v.decor;$('night').checked=v.night
  applyRoomTheme(v)
 }
 for(const b of document.querySelectorAll('[data-scheme]'))b.onclick=()=>{v=scheme(b.dataset.scheme,v.night);show()}
 $('personal').onclick=()=>{v={...custom,night:v.night};show()}
 function edit(){
  v={name:'custom',accent:$('colorInk').value,paper:$('colorPage').value,decor:$('adorn').value,night:$('night').checked}
  custom={...v};show()
 }
 $('night').onchange=()=>{v.night=$('night').checked;show()}
 $('colorInk').oninput=$('colorPage').oninput=edit
 $('adorn').onchange=()=>{
  // Illustration density is independent of the preset, including the dark shelf.
  v={...v,decor:$('adorn').value}
  if(v.name==='custom')custom={...v}
  show()
 }
 function done(local,text){
  if(v.name==='custom')localStorage.setItem(personalKey,JSON.stringify(v))
  for(const [key,entry] of Object.entries({xjFs:value('fs'),xjLh:value('lh'),xjSans:+$('sans').checked}))localStorage.setItem(key,entry)
  confirmed=true;rememberTheme(local);readStyle();closePane();msg(text)
 }
 $('themeHere').onclick=()=>done(v,'已保存这台设备的主题')
 $('followTheme').onclick=()=>done(null,'已跟随部署默认主题')
 if($('themeAll'))$('themeAll').onclick=async()=>{
  const bt=$('themeAll');bt.disabled=true
  try{
   const reply=await api('themeDefault',{theme:v})
   H.theme=reply.theme;cache()
   if(dlg.open&&$('themeAll')===bt)done(null,'已设为部署默认，其他设备刷新后生效')
  }catch(e){msg(e.message)}finally{bt.disabled=false}
 }
 dlg.addEventListener('close',()=>{if(!confirmed)applyRoomTheme()},{once:true})
 show()
}
