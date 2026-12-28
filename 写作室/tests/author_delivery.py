"""Local only. Exercise the production worker with controlled host responses."""
import json,os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))


def run(root):
    import engine,editor,model,service,store,habits,outbox,author_sites
    assert store.DATA==root
    store.init()
    engine.HOST=dict(host='codex',model='offline-fixture',label='Codex',exe='test-only',actor='GPT')
    with store.db(True) as c:
        b=store.create(c,'同舟','',{})
        b2=store.create(c,'星河','',{})
        for i in range(1,8):
            store.add(c,b,f'第{i}章 离岸'+str(i),f'第{i}章 离岸{i}\n\n正文{i}。',[dict(quote='正文',note='私人标记')])
        store.add(c,b2,'出发','船走了。')
        def config(b):return dict(b=b,rev=store.book(c,b)['rev'])
        m,m2=config(b),config(b2)
    def op(name,local=True,**k):return service.api('outbox'+name,{'host':engine.binding(),'language':'zh',**k},local)
    def ensure_bad(fn):
        try:fn()
        except (ValueError,KeyError,TypeError):return
        raise AssertionError('expected rejection')
    def create(*data,send=True,local=True,kind='publish',**kw):
        return op('Create',local,kind=kind,requests=list(data),send=send,**kw)
    def view(i):return op('View',id=i)
    def control(i,act='send',**k):return op('Control',id=i,action=act,**k)
    def answers(packet,stage):
        return dict(receiptId=packet['receiptId'],batchKey=packet['batchKey'],
             receipts=[dict(n=x['n'],status=stage,evidence='test-confirmation '+str(x['n']),url='https://fanqienovel.com/main/writer/book?session=secret') for x in packet['chapters']])
    def result(r):return json.dumps(r,ensure_ascii=False),{}
    for lang in ('zh','ja','en'):
        sites=op('Sites',language=lang)
        priority={'zh':['qidian','fanqie','qimao','zongheng','ciweimao','xirang','youdu'],'ja':['narou','kakuyomu','alphapolis','estar','novelup'],'en':['royalroad','webnovel','wattpad','scribble','inkitt']}[lang]
        assert [site['id'] for site in sites[:len(priority)]]==priority
        assert sites[0]['lang']==lang and len(sites)>45 and len(sites)==len({s['id'] for s in sites})
        assert [x['lang']==lang for x in sites]==sorted([x['lang']==lang for x in sites],reverse=True)
    assert '章节名字放上面' in op('Rules',skill='fanqie-publish')
    s=author_sites.site('youdu')
    assert s['verifyBrand'] and not s['url']
    assert author_sites.site('xirang')['url'].startswith('https://xr.')
    assert author_sites.site('ciweimao')['url'].startswith('https://author.')
    import hashlib
    saved={**s, 'url':'https://yd.unionread.net/'}
    spec=dict(site=saved,ruleHash=hashlib.sha256(outbox.instructions('author-submission').encode()).hexdigest())
    for audit in [True,False]:
        q=dict(spec=spec,kind='publish',language='zh',title='稿子',audit=audit,id=1,done=0,goal=1)
        with patch.object(outbox,'_batch_key',return_value='local-only'):
            prompt=outbox._request(q, [dict(n=1,part=1)])
        assert 'verifyBrand' in prompt and 'stop=unsupported' in prompt and 'yd.unionread.net' not in prompt
        assert saved['url']=='https://yd.unionread.net/'
    ensure_bad(lambda:op('Rules',skill='../../elsewhere'))
    a=dict(**m,chapters='1,3-4',dest='fanqie',target='同舟',pen='测试用',action='submit')
    other=dict(**m2,chapters='all',dest='kakuyomu',action='draft')
    ensure_bad(lambda:create(a,local=False))
    ensure_bad(lambda:create(a,{**other,'chapters':'3'}))
    ensure_bad(lambda:create(a,a))
    assert not op('List')
    q,q2=create(a,other,send=False,local=False)
    j=q['id'];k=q2['id']
    assert op('Brief')['waiting']==2
    ensure_bad(lambda:op('Control',False,id=j,action='send'))
    ensure_bad(lambda:create(a))
    assert view(j)['state']=='ready'
    control(j)
    calls=[]
    def host(spec,prompt):
        assert spec['host']=='codex'
        assert '私人标记' not in prompt
        data=json.loads(prompt.splitlines()[-1])
        calls.append(data)
        if data['destination']['site']['id']=='fanqie':
            assert '章节名字放上面' in prompt and all('章' not in x['title'] and x['body'].startswith('正文') for x in data['chapters'])
            r=answers(data,'review')
            if len(calls)==1:r.update(receipts=r['receipts'][:1],stop='login',message='请登录')
            return result(r)
        return result(answers(data,'draft'))
    with patch.object(model,'submit_to_author_host',side_effect=host) as transport:
        assert outbox.once() and not outbox.once()
        assert view(j)['state']=='login' and view(j)['done']==1
        assert 'secret' not in str(view(j))
        control(j)
        with ThreadPoolExecutor(3) as pool:assert sum(pool.map(lambda _:outbox.once(),range(3)))==1
        assert transport.call_count==2 and view(j)['state']=='done'
        assert [x['n'] for x in calls[1]['chapters']]==[3,4]
        assert calls[1]['previousVerified'][0]['n']==1
        control(k)
        assert outbox.once() and view(k)['items'][0]['stage']=='draft'
        assert calls[-1]['destination']['site']['id']=='kakuyomu'
    print('PASS 3 locales, many-to-many submission, phone queue, binding, separated chapter titles, host login and exact resume')
    i=create({**a,'dest':'royalroad'},send=False)[0]['id']
    def bridge(action,x=None,host='codex',report=None):
        return outbox.writer_bridge(dict(action=action,id=x,host=host,report=report))
    assert not bridge('list')
    ensure_bad(lambda:bridge('take',i))
    control(i)
    def no_browser(s,p):
        d=json.loads(p.splitlines()[-1])
        return result(dict(receiptId=d['receiptId'],batchKey=d['batchKey'],receipts=[],stop='unsupported',message='测试'))
    with patch.object(model,'submit_to_author_host',side_effect=no_browser):
        assert outbox.once() and view(i)['state']=='inbox'
    assert [x['id'] for x in bridge('list')]==[i]
    ensure_bad(lambda:bridge('take',i,'claude'))
    req=bridge('take',i)
    assert not bridge('list')
    ensure_bad(lambda:bridge('take',i))
    data=json.loads(req['prompt'].splitlines()[-1])
    valid=answers(data,'published')
    for bad in [dict(valid,receiptId=1),dict(valid,batchKey='stale'),dict(valid,receipts=list(reversed(valid['receipts']))),answers(data,'draft'),dict(valid,receipts=[dict(status='published',n=1,evidence='')])]:
        ensure_bad(lambda:bridge('report',i,report=bad))
    assert view(i)['done']==0
    ensure_bad(lambda:control(i))
    bridge('report',i,report=valid)
    assert view(i)['done']==3
    ensure_bad(lambda:bridge('report',i,report=valid))
    i=create({**a,'dest':'qidian','action':'pitch'})[0]['id']
    with patch.object(model,'submit_to_author_host',return_value=result({'ok':True})):
        assert outbox.once() and view(i)['state']=='uncertain' and not outbox.once()
    control(i)
    assert view(i)['state']=='recheck'
    def reconcile(spec,prompt):
        d=json.loads(prompt.splitlines()[-1])
        assert d['checkOnly'] and 'Never create' in prompt
        return result(dict(receiptId=d['receiptId'],batchKey=d['batchKey'],receipts=[],stop='absent',message='查不到该作品和内投记录。'))
    with patch.object(model,'submit_to_author_host',side_effect=reconcile):
        assert outbox.once() and view(i)['state']=='checked' and not outbox.once()
    control(i,'cancel')
    i=create({**a,'dest':'qidian','chapters':'all'},cap=1)[0]['id']
    with patch.object(model,'submit_to_author_host',side_effect=lambda s,p:result(answers(json.loads(p.splitlines()[-1]),'submitted'))):
        assert outbox.once() and view(i)['state']=='limit'
        ensure_bad(lambda:control(i))
        control(i,extra=1)
        assert outbox.once() and view(i)['state']=='done'
    i=create({**a,'dest':'narou'})[0]['id']
    engine.HOST['model']='changed'
    assert outbox.once() and view(i)['state']=='changed'
    engine.HOST['model']='offline-fixture'
    control(i,'cancel')
    print('PASS no replay under unclear receipt, forged/partial records blocked, budget, same-host AI handoff, read-only reconciliation and deployment switch')
    params={**m,'chapters':'1,4,7','focus':'怎样安排争吵对白？'}
    i=create(params,kind='extract')[0]['id']
    def read(host,prompt):
        req=json.loads(prompt.splitlines()[-1])
        assert req['focus']==params['focus'] and [x['n'] for x in req['chapters']]==[1,4,7]
        return result(dict(title='争执时的停顿',description='调整争执',text='让动作截断解释，保留信息差。',observations='依据第 4 章'))
    with patch.object(model,'run',side_effect=read):
        assert outbox.once() and view(i)['state']=='done'
        assert view(i)['result']['title']=='争执时的停顿'
    i=create(a)[0]['id']
    with store.db(True) as c:
        ch=store.chapter(c,b,4)
        store.save(c,b,4,ch['rev'],ch['title'],'更新正文',ch['notes'],'手改')
    with patch.object(model,'submit_to_author_host') as h:
        assert outbox.once() and view(i)['state']=='changed'
        h.assert_not_called()
    print('PASS fiction craft extraction with specific chapters and source changes before submission')
    for j,(flag,word) in enumerate([(True,'争吵时可以省去寒暄。'),(False,'独白时让动作先行。')]):
        task=service.api('submit',dict(**m2,n=1,host=engine.binding(),kind='review',ask='区别语气',cap=1,improveSkill=flag),True)
        def review(host,prompt):
            assert ('本次已勾选' in prompt)==flag
            if not flag:assert '争吵时可以省去寒暄。' in prompt
            return result(dict(issues=[],score=94,voices={},styleHint={'rule':word,'why':'第一段的批注'}))
        with patch.object(model,'run',side_effect=review):assert engine.once()
        with store.db() as c:
            assert (word in habits.prompt(c,b2))==flag and word not in habits.prompt(c,b)
            assert engine.job(c,task)['state']=='done'
    print('PASS auto Skill updates next prompt, unchecked remains suggestion, separate books')
    with store.db(True) as c:
        c.execute("update writer_requests set state='working' where id=?",(i,))
    store.init()
    assert view(i)['state']=='uncertain'
    print('PASS interrupted publication never silently resends')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,XINGJIAN_DATA=folder):
        run(Path(folder))
