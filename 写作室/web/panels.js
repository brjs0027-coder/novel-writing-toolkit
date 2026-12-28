'use strict'
const panelUi=(key,...args)=>E(ui(key,...args))
const field=(k,l,v='',type='text',atts='')=>`<label>${panelUi(l)}<input id="${k}" type="${type}" value="${E(v)}" ${atts}></label>`
const area=(k,l,v='',lines=3)=>`<label>${['remoteBody','localBody'].includes(k)?E(l):panelUi(l)}<textarea id="${k}" rows="${lines}">${E(v)}</textarea></label>`
const check=(id,l,v)=>`<label class="check"><input id="${id}" type="checkbox" ${v?'checked':''}>${/^sk\d+$/.test(id)?E(l):panelUi(l)}</label>`
const select=(k,l,vs,current)=>`<label>${panelUi(l)}<select id="${k}">${vs.map(x=>{let [v,t]=Array.isArray(x)?x:[x,x];return `<option value="${E(v)}" ${String(current)==String(v)?'selected':''}>${k==='modelName'||(k==='prequel'&&v!==0)?E(t):panelUi(String(t))}</option>`}).join('')}</select></label>`
const scales=['短篇','中篇','长篇','超长篇','系列']
const settingsModes=modes.map((x,i)=>[i,x])
const modesText=['自己安排步骤。可以单独拟大纲、写一章或改稿。','每次写一章。先看大纲和初稿，再看改好的正文，点了采用才加入目录。','可以连写几章，每章改好后都等你确认，再写下一章。','每逢章号是 5 的倍数就暂停，你看过再继续。','按设定往后写。遇到冲突、质量问题或需要你确认的地方会停下。']
let pendingBook,confDoc,selectResult,currentKind,memory=[],lastTask=0
function download(text,name,type='text/plain'){
 const link=document.createElement('a');link.href=URL.createObjectURL(new Blob([text],{type:type+';charset=utf-8'}));link.download=name.replace(/[\\/:*?"<>|]/g,'_');link.click();setTimeout(()=>URL.revokeObjectURL(link.href),20000)
}
async function refresh(reset=false){await openBook(bookId,C?.n,reset)}
async function goBook(id,n){closePane();mapTab('paper');side='write';await openBook(+id,n)}
async function configure(cfg,extras={}){
 await api('config',{title:B.title,seed:B.seed,cfg:{...B.cfg,...cfg},...extras})
 await refresh()
}
acts.home=async()=>{
 await flush()
 const next=await api('home')
 if(dirty||saving||changing||blocked)return
 H=next;roomDesk.home()
}
acts.book=id=>goBook(id)
acts.new=async()=>{
 await flush()
 modal('写一本新书',`<div class="stack">${field('name','书名','','text','maxlength="90" placeholder="'+panelUi('暂时不取名也可以')+'"')}
 ${area('seed','一句灵感、人物或想写的场面','',4)}
 <div class="twos">${select('scale','篇幅',scales,'长篇')}${field('size','每章目标字数',1800,'number','min="200" max="6000"')}</div>
 ${area('rules','不可改变的设定与方向','',2)}
 ${select('mode','什么时候让我看稿',settingsModes,1)}<p id="explain" class="mut"></p>
 <div class="row end">${btn('create','先建书，自己写','minor','manual')}${btn('create','建书后让 AI 帮我写','primary','run','spark')}</div></div>`)
 describeMode()
}
function describeMode(){$('mode').onchange=()=>$('explain').textContent=ui(modesText[+$('mode').value]);$('mode').onchange()}
acts.create=async type=>{
 const cfg={mode:+value('mode'),scale:value('scale'),size:+value('size'),rules:value('rules'),lockPlan:+value('mode')<3}
 let id=await api('new',{title:value('name'),seed:value('seed'),cfg})
 await goBook(id)
 if(type=='manual')return acts.add()
 return taskForm(cfg.mode===0?'plan':'run')
}
acts.import=async()=>{
 await flush()
 let old=H.local?await api('old'):[]
 modal('上传稿件',`<div class="stack"><p>${panelUi(H.local?'上传 TXT、Markdown 或写作室作品包。':'上传 TXT 或 Markdown。')} ${panelUi('按「第几章」和 Markdown 标题拆章，创建独立作品。')}</p>
 <input type="file" id="file" accept=".txt,.md${H.local?',.json':''}">${field('name','作品名（可选）')}
 ${area('importText','也可以直接粘贴作家助手里的正文','',5)}${btn('parse','导入到新书','primary')}
 ${old.length?'<h3>'+panelUi('从旧书库复制')+'</h3>'+old.map(([t,n])=>btn('legacy',t+' · '+ui('章节数 · {0}',n),'minor',t)).join(''):''}</div>`)
}
acts.parse=async()=>{
 await flush()
 let f=$('file').files[0],s=f?await f.text():value('importText')
 if(!s.trim())return msg('请选择文件或粘贴正文')
 let id=f?.name.toLowerCase().endsWith('.json')?await api('import',{data:JSON.parse(s)}):await api('new',{title:value('name')||f?.name.replace(/\.[^.]+$/,'')||'导入作品',body:s})
 await goBook(id)
}
acts.legacy=async t=>goBook(await api('legacy',{title:t}))
acts.goto=()=>modal('跳转章节',`<div class="stack">${field('dest','章号',C?.n||1,'number')}${btn('go','跳转','primary')}</div>`)
acts.go=()=>acts.jump(+value('dest'))
acts.add=async()=>{
 await flush()
 modal('新增章节',`<div class="stack">${field('newChap','章名','','text','placeholder="'+panelUi('第{0}章',S.chapters.length+1)+'"')}${area('initial','正文（可从作家助手粘贴）','',8)}${btn('append','开始写作','primary')}</div>`)
}
acts.append=async()=>{
 const n=await api('add',{title:value('newChap'),body:$('initial').value})
 await goBook(bookId,n);body.focus()
}
acts.font=()=>acts.themes('type')
acts.more=()=>{
 const group=(title,actions)=>actions?`<div class="toolGroup"><h3>${panelUi(title)}</h3><div>${actions}</div></div>`:''
 const tool=(act,label,i)=>btn(act,label,'minor','',i)
 const narrow=mobile()||document.body.classList.contains('fold')
 const menu=group('本章',tool('clip','复制本章','copy')+tool('fork','在本章后分支','layers')+tool('import','导入书稿','upload')+tool('goto','跳转章节','book'))+
  group('整本书',tool('translateBook','一键翻译','languages')+tool('publish','一键投稿','send')+tool('export','导出全书 TXT','export')+(H.local?tool('bundle','导出作品包','book'):'')+(narrow?tool('config','创作偏好','settings'):'')+(H.local?tool('bookFolders','本地书库','library'):''))+
  group('写作室',tool('petConfig','桌宠设置','pet')+(H.local&&desktopStatus?.active&&!desktopStatus.disabled?btn('rescuePet','找回桌宠','primary','','pet'):'')+
   tool('deployment','AI 部署','settings')+tool('help','使用教程','book')+(document.body.classList.contains('focus')?tool('relay','手机改稿','phone'):'')+
   tool('feedback','意见反馈','mail')+(H.local?tool('backup','备份整座书库','history'):'')+tool('resync','重新同步','sync')+tool('clearCache','清除阅读缓存',''))
 modal('作品工具','<div class="stack" id="roomTools">'+menu+'<p class="mut">'+panelUi('草稿缓存在当前浏览器。整库备份在电脑本地保存，包含所有历史版本。作品包包含本书版本、批注和任务记录，导入时新建副本并重置技能与学习授权。')+'</p></div>')
}
acts.resync=async()=>{await flush();await refresh(true);closePane();msg('已同步')}
acts.clearCache=()=>{localStorage.removeItem('xjLast');sessionStorage.removeItem('pair');msg('已清除最近阅读快照与配对凭据，未发送的草稿保留。继续使用会重新缓存。')}
acts.export=async()=>{await flush();download(await api('export'),B.title+'.txt')}
acts.clip=()=>copyText(body.value)
acts.bundle=async()=>{await flush();download(JSON.stringify(await api('bundle')),B.title+'.json','application/json')}
acts.backup=async()=>{await flush();msg(ui('已通过完整性校验。备份位置 {0}',await api('backup')))}
acts.fork=async v=>{
 await flush()
 const route=v!==''&&v!=null?B.blue.routes[+v]:null
 modal('创建独立分支',`<div class="stack"><p>${panelUi(route?'从最初灵感重写，沿用所选方向。':'复制截至当前章的正文和记忆。两个分支此后独立保存。')}</p>${field('forkName','新书名',B.title+' · '+(route?.name||'另一条线'))}${btn('doFork','创建并打开','primary',v??'')}</div>`)
}
acts.doFork=async v=>goBook(await api('fork',{title:value('forkName'),route:v===''?null:B.blue.routes[+v],n:v===''?C?.n||0:0}))
function phoneControls(){
 return `<div class="stack" id="phonePane"><p>${panelUi('在同一可信 Wi-Fi 内使用。配对设备能读写书库并发起 AI 任务。连接采用局域网 HTTP，8 小时后失效，电脑需保持运行。')}</p><div id="qr"></div><div class="row">${btn('pair','开启并生成新码','primary')}${btn('unpair','断开所有手机','minor')}</div></div>`
}
acts.phone=async()=>{
 if(!H.local)return msg('已连接电脑端。请在电脑上关闭接续。')
 if(!$('phoneSetup')||!dlg.open)await acts.relay()
 const d=$('phoneSetup')
 if(d&&dlg.open){d.open=true;d.scrollIntoView({block:'nearest'})}
}
acts.pair=async(_,el)=>{
 const qr=$('qr')
 if(!qr||!H.local)return
 if(el)el.disabled=true
 let a
 try{a=await api('pair')}finally{if(el)el.disabled=false}
 if(!qr.isConnected||!dlg.open)return
 qr.innerHTML=`<img alt="${panelUi('扫码接续')}" style="max-width:100%;width:245px;background:white;display:block;margin:auto" src="data:image/svg+xml;base64,${a.code}"><div class="mut">${E(a.url)}</div>`
}
acts.unpair=async()=>{await api('unpair');closePane();msg('已关闭接续')}
acts.config=async(onReturn)=>{
 const id=bookId,prev=$('panel').firstElementChild
 await flush();H=await api('home')
 if(id!==bookId||typeof onReturn==='function'&&(!dlg.open||$('panel').firstElementChild!==prev))return
 const d=B.cfg
 modal('创作偏好',`<div class="stack" id="cfgPane">
 ${field('name','作品名',B.title)}${area('seed','灵感与创作意图',B.seed)}<div class="twos">${select('scale','篇幅',scales,d.scale)}${field('size','每章目标字数',d.size,'number')}</div>
 <div class="twos">${field('series','系列名',d.series)}${select('prequel','接续的前作',[[0,'不引用其他作品'],...H.books.filter(x=>x.id!==bookId).map(x=>[x.id,x.title])],d.prequel)}</div>
 ${select('mode','什么时候让我看稿',settingsModes,d.mode)}<p class="mut" id="explain"></p>
 ${check('lockPlan','改动大纲前先问我',d.lockPlan)}${check('lockChapter','每章加入目录前先问我',d.lockChapter)}
 ${select('loops','低分新章最多审改轮数',[1,2,3],d.loops)}
 ${area('rules','不能改的设定和情节',d.rules)}${area('ban','正文禁用词（每行一个，程序拦截 AI 定稿）',d.ban,2)}
 ${area('style','叙事口吻与偏好',d.style)}${check('learn','额外发送改前、改后原文样例给 AI（本书习惯默认在本机学习）',d.learn)}
 <div class="mut">${panelUi('最多保留最近 12 对片段。关闭并保存后清除样本。已记录 {0} 对。',S.prefs.length)}</div>
 ${S.prefs.length?'<details><summary>'+panelUi('检查样本')+'</summary>'+S.prefs.map(x=>diff(x[0],x[1])).join('')+btn('clearPref','清除所有样本','minor')+'</details>':''}
 <div class="row"><em></em>${btn('saveCfg','保存偏好','primary')}</div>
 ${S.snapshots.length?'<details><summary>'+panelUi('恢复以前的大纲与设置')+'</summary>'+S.snapshots.map(x=>btn('revert',fmt(x.stamp)+' · #'+x.id,'minor',x.id)).join('')+'</details>':''}
 </div>`);describeMode()
 if(typeof onReturn==='function')$('cfgPane').onReturn=onReturn
}
function endPreferences(pane){
 if(!dlg.open||!pane?.isConnected)return
 if(!pane.onReturn)return closePane()
 const resume=pane.onReturn;pane.onReturn=null
 return resume()
}
function backFromPreferences(event){
 const pane=$('cfgPane')
 if(!dlg.open||!pane?.onReturn)return
 event.preventDefault();event.stopPropagation()
 if(!pane.inert)Promise.resolve(endPreferences(pane)).catch(err=>msg(err.message))
}
dlg.addEventListener('cancel',backFromPreferences)
dlg.addEventListener('click',e=>{if(e.target.closest('[data-act=close]'))backFromPreferences(e)})
acts.saveCfg=async()=>{
 const d={}
 for(let k of ['scale','size','mode','loops','series','prequel','rules','ban','style'])d[k]=value(k)
 for(let k of ['learn','lockPlan','lockChapter'])d[k]=$(k).checked
 const pane=$('cfgPane')
 if(!pane||pane.inert)return
 pane.inert=true
 try{
  await configure(d,{title:value('name'),seed:value('seed')})
  await endPreferences(pane);msg('偏好已保存')
 }finally{pane.inert=false}
}
acts.revert=async id=>{
 const pane=$('cfgPane')
 await api('revert',{id:+id});await refresh();await endPreferences(pane);msg('已恢复大纲与偏好')
}
acts.clearPref=async()=>{
 const pane=$('cfgPane')
 await api('pref');await refresh()
 if(dlg.open&&pane?.isConnected)await acts.config(pane.onReturn)
}
acts.plan=async()=>{
 await flush()
 const p=B.blue
 modal('故事大纲',`<div class="stack"><div class="box"><small>${panelUi('灵感')}</small><p>${E(B.seed||ui('还没有写下灵感'))}</p></div>
 <div class="row">${btn('outline',p.arc?'续排章纲':'探索三条路线','primary','','spark')}${btn('editPlan','手动编排','minor','','pen')}${btn('config','偏好与红线','minor')}</div>
 ${p.choice?'<h3>'+E(p.choice)+'</h3><p>'+E(p.reason||p.arc)+'</p>':''}
 ${p.routes?'<details><summary>'+panelUi('比较故事走向')+'</summary>'+p.routes.map((x,i)=>'<div class="card"><b>'+E(x.name)+'</b><p>'+E(x.pitch)+'</p><p class="mut">'+E(x.tradeoff)+'</p>'+btn('fork','沿此方向另开分支','link',i,'layers')+'</div>').join('')+'</details>':''}
 ${[['world','世界规则'],['cast','人物和关系'],['arc','主线与结局'],['上章建议','后续调整建议']].map(([k,l])=>p[k]?'<div><h4>'+panelUi(l)+'</h4><p>'+E(p[k])+'</p></div>':'').join('')}
 ${(p.outline||[]).map(x=>`<div class="card"><div class="row"><b>${panelUi('第{0}章',x.n)}${E(x.title)}</b><em></em>${x.n<=S.chapters.length?btn('jump','读正文','link',x.n):'<small>'+panelUi('计划')+'</small>'}</div><p>${E(x.beat)}</p></div>`).join('')}</div>`)
}
acts.editPlan=()=>{
 const p=B.blue
 modal('编排故事',`<div class="stack">${area('world','世界规则',p.world)}${area('cast','人物与关系',p.cast)}${area('arc','主线与结局',p.arc)}${area('outline',ui('每行一章，格式为 {0}',[ui('章号'),ui('章名'),ui('情节')].join(' | ')),p.outline?.map(x=>[x.n,x.title,x.beat].join(' | ')).join('\n'),9)}${btn('setPlan','保存章纲','primary')}</div>`)
}
acts.setPlan=async()=>{
 let seen=new Set(),outline=value('outline').split('\n').filter(Boolean).map(x=>{let [n,title,...p]=x.split('|').map(t=>t.trim());if(!Number.isInteger(+n)||+n<1||!title||!p.length||seen.has(+n))throw Error(ui('请检查章号和分隔符'));seen.add(+n);return {n:+n,title,beat:p.join('|')}})
 await configure({},{blue:{...B.blue,world:value('world'),cast:value('cast'),arc:value('arc'),outline}})
 return acts.plan()
}
acts.world=()=>acts.memory()
acts.memory=async()=>{
 await flush()
 memory=S.facts
 modal('世界档案',`<div class="stack"><div class="row"><input id="mq" class="col" type="search" placeholder="${panelUi('搜人物、地点、物品或事件')}">${btn('searchFact','查历史','minor')}${btn('addFact','添加设定','primary','','plus')}</div>
 <div class="row">${['全部','人物','知情','关系','事件','规则','物品','伏笔'].map(x=>btn('category',x,'minor',x)).join('')}</div><small id="scope">${panelUi('按名称显示当前状态，手动设定优先。点查历史看历次变化。')}</small><div class="stack" id="facts"></div></div>`)
 acts.category('全部')
 $('mq').onkeydown=e=>{if(e.key=='Enter')acts.searchFact().catch(e=>msg(e.message))}
}
acts.searchFact=async()=>{memory=await api('facts',{q:value('mq')});$('scope').textContent=ui('匹配记录 · 最近 500 条');acts.category('全部')}
acts.category=k=>{
 $('facts').innerHTML=memory.filter(x=>k=='全部'||x.kind==k).map(x=>`<div class="card"><div class="row"><span class="pill">${panelUi(x.kind)}</span><b>${E(x.name)}</b><small>${x.manual?panelUi('作者标记'):panelUi('第{0}章',x.n)}</small></div>
 <p class="spaced">${E(x.value)}</p>${x.due?`<p class="mut">${x.closed?panelUi('已回收'):panelUi('预计第 {0} 章回收',x.due)+(x.due<=S.chapters.length?' · '+panelUi('请核对'):'')}</p>`:''}
 ${x.manual?'':`<div class="quote">${E(x.evidence)}</div>`}<div class="row">${x.n?btn('source','看原文','link',x.id):''}${btn('addFact','更新状态','link',x.id)}${btn('forget','移除','link danger',x.id)}</div></div>`).join('')||'<p class="mut">'+panelUi('还没有这类档案。打开「写作助手」，点「整理人物和剧情」，让 AI 从已有章节里找。')+'</p>'
}
acts.source=async id=>{let f=memory.find(x=>x.id==id);await acts.jump(f.n);if(!f.manual&&!dlg.open&&!blocked&&C?.n===+f.n)findText(f.evidence)}
acts.addFact=id=>{
 let f=memory.find(x=>x.id==id)
 modal('标记作品事实',`<div class="stack">${select('kind','分类',['人物','知情','关系','事件','规则','物品','伏笔'],f?.kind)}${field('key','名称（同名同类更新状态）',f?.name)}${area('val','内容',f?.value)}
 <div class="twos">${field('idx','起始章，0 表示开篇前',f?C?.n||0:0,'number')}${field('due','回收章，0 表示无',f?.due||0,'number')}</div>${check('closed','已回收',f?.closed)}${btn('storeFact','保存标记','primary')}</div>`)
}
acts.storeFact=async()=>{await api('fact',{n:+value('idx'),kind:value('kind'),name:value('key'),value:value('val'),due:+value('due'),closed:$('closed').checked});await refresh();return acts.memory()}
acts.forget=id=>modal('移除这条档案？',`<p>${panelUi('会保留章节正文。同名的旧记录可能重新显示。')}</p><div class="row spaced">${btn('memory','返回','minor')}${btn('removeFact','移除','primary',id)}</div>`)
acts.removeFact=async id=>{await api('forget',{id});await refresh();return acts.memory()}
acts.find=()=>{
 modal('全文检索',`<div class="stack"><div class="row"><input class="col" type="search" id="query" placeholder="${panelUi('输入原文中的词句')}">${btn('search','查找','primary')}</div><div id="matches"></div></div>`)
 $('query').focus();$('query').onkeydown=e=>{if(e.key=='Enter')acts.search().catch(e=>msg(e.message))}
}
acts.search=async()=>{
 let q=value('query');if(!q)return
 let hits=await api('search',{q})
 $('matches').innerHTML=hits.map(x=>`<div class="card click" data-act="hit" data-v="${x.n}"><b>${panelUi('第{0}章',x.n)}${E(x.title)}</b><p>${E(x.hit)}</p></div>`).join('')||panelUi('未找到匹配段落')
 acts.hit=async n=>{await acts.jump(n);if(!dlg.open&&!blocked&&C?.n===+n)findText(q)}
}

