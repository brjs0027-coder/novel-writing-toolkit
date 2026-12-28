"""Single local worker. Transactions never span network calls. All accepted state transitions are durable."""
import json,time,threading
import editor,model,translator
from store import db,now,rows,one,touch,book,chapter,total,add,save,enc,setblue,lint,version,Conflict

HOST=model.agent()
LIVE="('queued','running','paused','pausing','waiting','failed','stopping')"
K={'run':'自主创作','plan':'规划','review':'审稿','edit':'按批注修订','index':'整理记忆','ask':'对话','write':'续写新章'}
K.update(translate='翻译全文',world='幕后推演',line='选段精修')
def binding():return enc([HOST['host'],HOST['model']])
def job(c,i):return one(c,"select * from jobs where id=?",i)
def submit(c,b,kind='run',n=1,ask='',num=1,cap=9,delay=0):
    d=book(c,b);cfg=d['cfg'];mode=cfg['mode']
    if kind not in K:raise ValueError('未知任务')
    if c.execute(f"select 1 from jobs where b=? and state in {LIVE}",(b,)).fetchone():raise ValueError('本书已有未结束的任务，请先处理')
    if not model.available(HOST):raise ValueError('未安装部署宿主')
    num=min(50,max(1,int(num)));cnt=total(c,b)
    if not 1<=int(cap)<=200:raise ValueError('调用上限应为 1 至 200 次')
    if len(ask)>8000:raise ValueError('要求及选段合计请控制在 8000 字内')
    if kind in ('run','write','plan'):
        n=cnt+1
        if mode==0 and kind=='run':raise ValueError('辅助模式下请单步操作，或将权限调整为协作及以上')
        if kind!='run' or mode<2 or cfg['scale']=='短篇':num=1
        stage='plan' if kind=='plan' or (kind=='run' and not any(x['n']==n for x in d['blue'].get('outline',[]))) else 'draft'
    else:
        if kind=='ask':
            if not ask.strip():raise ValueError('请写下问题')
            n=max(1,min(int(n),cnt))
        else:
            ch=chapter(c,b,n)
            if kind=='line':
                sel=json.loads(ask)
                pos=sel['start'];quote=sel['quote']
                if not quote.strip() or pos<0 or ch['body'][pos:pos+len(quote)]!=quote:raise ValueError('原句已变化，请重新选段')
        if kind=='index':num=min(num,cnt-n+1)
        else:num=1
        stage={'index':'index','edit':'review','review':'review','ask':'ask','world':'world','line':'line'}[kind]
    return c.execute("insert into jobs(b,kind,ask,mode,stage,state,n,goal,cap,rev,spec,stamp,due) values(?,?,?,?,?,'queued',?,?,?,?,?,?,?)",(b,kind,ask,mode,stage,n,n+num-1,int(cap),d['rev'],binding(),now(),now()+min(604800,max(0,int(delay))))).lastrowid
def state(c,i,s,msg=''):
    c.execute('update jobs set state=?,msg=?,stamp=? where id=?',(s,msg,now(),i))
def record(c,i,n,stage,data,usage):
    c.execute('insert into steps(j,n,stage,data,usage,stamp) values(?,?,?,?,?,?)',(i,n,stage,enc(data),enc(usage),now()))
def archive(c,b,n,r):
    body=chapter(c,b,n)['body']
    c.execute("delete from facts where b=? and n=? and manual=0",(b,n))
    c.execute("update chapters set summary=? where b=? and n=?",(r['summary'],b,n))
    for f in r['facts'][:30]:
        if len(f['evidence'].strip())<2 or f['evidence'] not in body:continue
        c.execute("insert into facts(b,n,kind,name,value,evidence,due,closed) values(?,?,?,?,?,?,?,?)",(b,n,f['kind'][:20],f['name'][:80],f['value'][:1200],f['evidence'],f['due'],int(f['closed'])))
    touch(c,b)
def checkrev(c,j):
    if book(c,j['b'])['rev']!=j['rev']:raise Conflict('书稿或设定已变更。已保留返回结果，请从最新版本重新执行。')
    if j['spec']!=binding():raise Conflict('部署已变化，请返回原宿主或结束任务')
def advance(c,j,approved=False):
    i,b,n,stage,kind,mode=(j[k] for k in ['id','b','n','stage','kind','mode'])
    checkrev(c,j)
    d=book(c,b);cfg=d['cfg'];work=json.loads(j['result']);r=work[stage]
    def go(s='',delta=0,reset=False):
        nxt=n+delta
        c.execute("update jobs set stage=?,n=?,result=?,rev=?,due=0 where id=?",(s or stage,nxt,'{}' if reset else enc(work),book(c,b)['rev'],i))
        state(c,i,'queued' if s else 'done')
    def wait(reason):state(c,i,'waiting',reason)
    if 'sequence' in work and not approved:
        import review_batches
        if review_batches.advance(c,j,work):return
    risk=r.get('risk')
    if risk and not approved:return wait('重大取舍 · '+str(risk)[:240])
    if stage=='plan':
        if not approved and (mode<2 or cfg['lockPlan'] or kind=='plan'):return wait('请审阅路线与章纲')
        prev=d['blue'].get('outline',[])
        r={**r,'outline':([x for x in prev if x['n']<n]+r['outline'])[-32:]}
        setblue(c,b,r)
        if kind=='plan':return go()
        return go('draft',reset=True)
    if stage=='draft':
        if not approved and mode==1:return wait('初稿完成，可先阅读再进入审稿')
        return go('review')
    if stage=='review':
        if kind=='review':return go()
        return go('polish')
    if stage in ('ask','world'):return go()
    if stage=='line':
        if not approved:return wait('仅替换选中段落。请核对原句与修订后采用。')
        ch=chapter(c,b,n);req=json.loads(j['ask']);pos=req['start'];q=req['quote']
        if ch['body'][pos:pos+len(q)]!=q:raise Conflict('选段原文发生变化，请停止任务并重新选择')
        result=ch['body'][:pos]+r['replacement']+ch['body'][pos+len(q):]
        if any(x.startswith('禁用词') for x in lint(result,cfg)):raise ValueError('修订稿含禁用词，不能采用')
        save(c,b,n,ch['rev'],ch['title'],result,ch['notes'],'选段精修前')
        return go()
    if stage=='polish':
        issues=lint(r['body'],cfg)
        # Literal bans remain hard stops, even for supervised acceptance.
        if any(x.startswith('禁用词') for x in issues):return state(c,i,'failed','命中禁止词，不能合入。请修正要求后重试。')
        if not approved and (mode<3 or cfg['lockChapter'] or issues or kind=='edit' or int(r.get('score',0))<73):
            return wait(' · '.join(issues)[:250] or '请审阅定稿，再决定是否写入')
        if kind=='edit':
            ch=chapter(c,b,n)
            save(c,b,n,ch['rev'],r['title'],r['body'],ch['notes'],'AI 修订前')
        else:
            if n!=total(c,b)+1:raise Conflict('章节顺序已改变')
            add(c,b,r['title'],r['body'])
            if 'draft' in work:
                version(c,dict(id=chapter(c,b,n)['id'],title=work['draft']['title'],body=work['draft']['body'],notes=[]),'AI 初稿')
        archive(c,b,n,r)
        if r.get('next') and kind!='edit' and mode>=3:
            blue=d['blue']
            blue['上章建议']=str(r['next'])[:650]
            setblue(c,b,blue)
    if stage=='index':archive(c,b,n,r)
    if n>=j['goal']:return go()
    if kind=='index':return go('index',1,True)
    nxt='draft' if any(x['n']==n+1 for x in d['blue'].get('outline',[])) else 'plan'
    go(nxt,1,True)
    if mode==3 and n%5==0:state(c,i,'paused','已完成阶段目标，请检查后继续')
def control(c,i,op,extra=0):
    j=job(c,i);st=j['state']
    if op=='cancel' and st not in ('done','canceled'):
        return state(c,i,'stopping' if st in ('running','pausing','stopping') else 'canceled','停止后不再写入新结果')
    if op=='pause' and st in ('running','queued'):return state(c,i,'pausing' if st=='running' else 'paused','已请求暂停，正在进行的调用可能仍计入用量')
    if op=='approve' and st=='waiting':
        if j['kind']=='edit' and json.loads(j['result']).get('authorMix'):
            raise Conflict('已选用部分段落，请从对比修改保存')
        return advance(c,j,True)
    if op=='resume' and st in ('paused','failed'):
        checkrev(c,j)
        if j['calls']>=j['cap']:
            if int(extra) not in range(1,51):raise ValueError('已到调用上限，请明确增加次数')
            c.execute('update jobs set cap=cap+? where id=?',(int(extra),i))
        if st=='paused' and j['stage'] in json.loads(j['result']):return advance(c,j)
        return state(c,i,'queued')
    raise ValueError('状态已变化，请刷新')
def receive(c,i,r,u):
    j=job(c,i);s=j['stage'];w=json.loads(j['result'])
    if j['kind']=='translate':return translator.receive(c,j,r,u)
    record(c,i,j['n'],s,r,u)
    if j['state'] in ('canceled','stopping'):return state(c,i,'canceled')
    w[s]={k:v for k,v in r.items() if k!='styleHint'} if s in ('ask','review','line') else r
    c.execute('update jobs set result=? where id=?',(enc(w),i))
    try:checkrev(c,j)
    except Conflict as e:return state(c,i,'canceled',str(e))
    if s in ('ask','review','line') and isinstance(r.get('styleHint'),dict):
        import habits
        habits.learn(c,j,r['styleHint'])
    if j['state']=='pausing':return state(c,i,'paused','结果已保存，尚未合入')
    if s=='polish' and j['kind'] in ('run','write') and not r.get('risk'):
        cfg=book(c,j['b'])['cfg'];lap=w.get('lap',1)
        if lap<cfg['loops'] and (lint(r['body'],cfg) or int(r.get('score',0))<85):
            c.execute("update jobs set result=?,stage='review' where id=?",(enc(dict(lap=lap+1,draft=r)),i))
            return state(c,i,'queued')
    advance(c,job(c,i))
def once():
    raw='';u={}
    with db(True) as c:
        a=rows(c,"select * from jobs where state='queued' and due<=? order by stamp,id limit 1",now())
        if not a:return False
        j=a[0];i=j['id']
        if j['calls']>=j['cap']:
            state(c,i,'paused','已到调用上限，未继续消耗');return True
        try:
            checkrev(c,j)
            prompt=translator.context(c,j) if j['kind']=='translate' else editor.context(c,j)
            short_edit=j['kind']=='edit' and j['stage']=='polish' and len(chapter(c,j['b'],j['n'])['body'])<70
        except Exception as e:state(c,i,'failed',str(e)[:200]);return True
        c.execute("update jobs set calls=calls+1 where id=?",(i,));state(c,i,'running')
    try:
        print('任务',i,'第',j['n'],'章',editor.LABEL[j['stage']],flush=True)
        if model.is_chat(HOST):
            import writing_bridge
            raw,u=writing_bridge.request(HOST,prompt,i)
        else:
            raw,u=model.run(HOST,prompt)
        u.update(chars_in=len(prompt),chars_out=len(raw))
        r=model.structured(raw) if j['kind']=='translate' else editor.validate(j['stage'],model.structured(raw),j['n'],short_edit)
        with db(True) as c:receive(c,i,r,u)
    except Exception as e:
        with db(True) as c:
            st=job(c,i)['state']
            if raw:record(c,i,j['n'],'invalid',dict(reply=raw[:40000]),u)
            state(c,i,'canceled' if st in ('stopping','canceled') else 'failed','本步未写入 · '+str(e)[:210])
        print(type(e).__name__,str(e)[:150],flush=True)
    return True
def worker():
    import outbox
    prioritize_queue=False
    while True:
        try:
            first,second=(outbox.once,once) if prioritize_queue else (once,outbox.once)
            if first() or second():prioritize_queue=not prioritize_queue
            else:time.sleep(.9)
        except Exception as e:print(type(e).__name__,flush=True);time.sleep(2)

