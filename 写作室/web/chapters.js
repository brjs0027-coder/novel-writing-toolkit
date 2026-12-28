'use strict'
addWords(`
自动搭配翻译 Skill|Choose translation Skills automatically|翻訳 Skill を自動で選ぶ
正在匹配 Skill…|Choosing Skills…|Skill を選択中…
本次使用 {0}|Using {0}|今回使用する Skill　{0}
使用基础翻译指令|Using the built-in translation instructions|標準の翻訳指示を使用します
一键翻译|Translate|一括翻訳
一键投稿|Submit work|一括投稿
翻译与投稿|Translate & publish|翻訳・投稿
章节范围|Chapter range|対象話
整本|All|全話
本章|This chapter|この話
前几章|First N|先頭から
自选|Custom|範囲指定
例如 1-3, 7, 10|e.g. 1-3, 7, 10|例 1-3, 7, 10
请检查所选章节范围|Check the chapter range.|対象話を確認してください
勾选章节|Choose chapters|話を選ぶ
已选 {0} / {1} 章|{0} of {1} chapters|全 {1} 話のうち {0} 話
翻译这 {0} 章|Translate {0} chapters|{0} 話を翻訳
原书第 {0} 章|Source chapter {0}|原作の第 {0} 話
译文顺序对应原书的 {0} 章|Source chapters in order · {0}|原作の話数順 · {0}
查找章名或序号|Find a chapter by title or number|題名・話数で検索
清空选择|Clear|全解除
加载更多章节|Show more chapters|さらに表示
尚未选择章节|No chapters selected|話が選択されていません
`)
const chapterPicker=(()=>{
 function parse(text,n){
  if(text==='all'&&n>0)return Array.from({length:n},(_,i)=>i+1)
  let result=new Set()
  for(const p of String(text).normalize('NFKC').split(/[,、]/)){
   const m=p.match(/^\s*([0-9]{1,7})(?:\s*[-–—~至]\s*([0-9]{1,7}))?\s*$/)
   if(!m||+m[1]<1||+(m[2]||m[1])<+m[1]||+(m[2]||m[1])>n)return []
   for(let k=+m[1];k<=+(m[2]||m[1]);k++)result.add(k)
  }
  return [...result].sort((a,b)=>a-b)
 }
 function compact(numbers){
  const runs=[]
  for(const n of numbers){
   const last=runs.at(-1)
   if(last&&last[1]+1===n)last[1]=n
   else runs.push([n,n])
  }
  return runs.map(([x,y])=>x===y?x:x+'-'+y).join(', ')
 }
 function mount(el,list,current,initial='all',change=()=>{}){
  const n=list.length
  let numbers=[],limit=80
  el.classList.add('chapter-picker')
  const modes=[['all','整本'],...(current&&current<=n?[['here','本章']]:[]),['first','前几章'],['custom','自选']]
  el.innerHTML=`<div class="cp-header"><b>${E(ui('章节范围'))}</b><small role="status"></small></div>
   <div class="cp-modes">${modes.map(([k,t])=>`<button type="button" data-scope="${k}">${E(ui(t))}</button>`).join('')}</div>
   <input class="cp-spec" aria-label="${E(ui('章节范围'))}" placeholder="${E(ui('例如 1-3, 7, 10'))}" autocomplete="off" maxlength="100000">
   <details><summary>${E(ui('勾选章节'))}</summary><div class="cp-search"><input type="search" placeholder="${E(ui('查找章名或序号'))}"><button type="button" class="link">${E(ui('清空选择'))}</button></div><div class="cp-list"></div></details>`
  const find=q=>el.querySelector(q),spec=find('.cp-spec'),details=find('details'),search=find('[type=search]'),box=find('.cp-list')
  const snapshot=()=>({mode:el.dataset.mode,text:spec.value})
  function items(){
   if(!details.open)return
   const term=search.value.trim().toLowerCase(),set=new Set(numbers)
   const hits=term?list.filter(ch=>(ch.n+' '+ch.title).toLowerCase().includes(term)):list
   box.innerHTML=hits.slice(0,limit).map(ch=>`<label><input type="checkbox" value="${ch.n}" ${set.has(ch.n)?'checked':''}><small>${ch.n}</small><span>${E(ch.title)}</span></label>`).join('')+
    (hits.length>limit?`<button type="button">${E(ui('加载更多章节'))}</button>`:'')
  }
  function refresh(quiet=false){
   const mode=el.dataset.mode
   numbers=parse(mode==='all'?'all':mode==='here'?current:mode==='first'?('1-'+spec.value):spec.value,n)
   find('small').textContent=ui(numbers.length?'已选 {0} / {1} 章':spec.value?'请检查所选章节范围':'尚未选择章节',numbers.length,n)
   el.classList.toggle('is-invalid',!numbers.length)
   spec.setAttribute('aria-invalid',String(!numbers.length))
   if(!quiet)items()
   change(numbers,snapshot())
  }
  function set(mode,text,quiet=false){
   if(!modes.some(([k])=>k===mode))mode='all'
   el.dataset.mode=mode
   el.querySelectorAll('button[data-scope]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.scope===mode)))
   spec.hidden=mode==='all'||mode==='here'
   spec.type=mode==='first'?'number':'text'
   spec.min=1;spec.max=n
   spec.value=text??(mode==='first'?Math.min(3,n):mode==='custom'?compact(numbers):'')
   refresh(quiet)
  }
  for(const b of el.querySelectorAll('[data-scope]'))b.onclick=()=>{
   set(b.dataset.scope)
   if(!spec.hidden){spec.focus();spec.select()}
  }
  spec.oninput=()=>refresh()
  details.ontoggle=items
  search.oninput=()=>{limit=80;items()}
  find('.cp-search button').onclick=()=>set('custom','')
  box.onchange=e=>{
   const chosen=new Set(numbers),k=+e.target.value
   if(e.target.checked)chosen.add(k);else chosen.delete(k)
   set('custom',compact([...chosen].sort((a,b)=>a-b)),true)
  }
  box.onclick=e=>{if(e.target.closest('button')){limit+=80;items()}}
  set(initial?.mode||initial,initial?.text)
  return el.selector={snapshot,get numbers(){if(!numbers.length)throw new Error(ui('请检查所选章节范围'));return [...numbers]},get spec(){return numbers.length===n?'all':compact(numbers)}}
 }
 return {parse,compact,mount}
})()
