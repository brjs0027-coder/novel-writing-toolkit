"""No live sites. Check deterministic browser selection and continuity in the
deployed host transport. The server never drives a browser of its own."""
import os, sys, json, tempfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))

def run(root):
    import store, engine, service, outbox, model
    assert store.DATA==root
    store.init()
    with store.db(True) as c:
        b=store.create(c,'纸桥','',{})
        for n in range(1,8):store.add(c,b,str(n),f'正文{n}。')
        rev=store.book(c,b)['rev']
    def create(n,site='qidian',lang='zh'):
        p=dict(host=engine.binding(),language=lang,kind='publish',send=True,
               requests=[dict(b=b,rev=rev,chapters=str(n),dest=site,action='draft')])
        return service.api('outboxCreate',p,True)[0]['id']
    def resume(i):
        return service.api('outboxControl',dict(id=i,host=engine.binding(),action='send'),True)
    def host(action,i,**args):
        return outbox.writer_bridge(dict(host=engine.HOST['host'],id=i,action=action,**args))
    def expect_fail(f):
        try:f()
        except (KeyError,ValueError,TypeError):return
        raise AssertionError('Invalid route accepted')
    def take(i,browsers,kind,resume=False,audit=False):
        response=host('take',i,browsers=browsers)
        assert 'in-app browser FIRST' in response['prompt']
        packet=json.loads(response['prompt'].splitlines()[-1]);plan=packet['browserPlan']
        assert response['browserPlan']==plan and plan['preferred']=='internal'
        assert plan['order']==['internal','external'] and plan['selected']==kind
        assert plan['resume']==resume and packet['checkOnly']==audit
        assert plan['mode']==('checkOnly' if audit else 'execute')
        return packet
    def reply(i,d,browser,stop=''):
        stats=[] if stop else [dict(n=r['n'],status='draft',evidence='offline test') for r in d['chapters']]
        r=dict(receiptId=d['receiptId'],batchKey=d['batchKey'],browserUsed=browser,receipts=stats,stop=stop,message='test')
        return host('report',i,report=r)
    for n,(provider,site,lang) in enumerate([('codex','fanqie','zh'),('claude','royalroad','en'),('antigravity','narou','ja')],1):
        engine.HOST=dict(host=provider,model='',exe=None,label=provider,actor=provider)
        i=create(n,site,lang)
        for bad in [[],['chrome'],['internal',None],'external',{'internal':True}]:
            expect_fail(lambda:host('take',i,browsers=bad))
        assert host('list',None)[0]['calls']==0
        d=take(i,['external','internal'],'internal')
        assert reply(i,d,'internal','login')['state']=='login'
        resume(i)
        expect_fail(lambda:host('take',i,browsers=['external']))
        d=take(i,['internal','external'],'internal',True)
        assert reply(i,d,'internal')['state']=='done'
        print('PASS',provider,lang,site,'internal wins even if listed last, resume after login')
    i=create(4)
    d=take(i,['external'],'external')
    assert reply(i,d,'external','uncertain')['state']=='uncertain'
    resume(i)
    d=take(i,['external','internal'],'external',True,True)
    assert reply(i,d,'external')['state']=='done'
    print('PASS external-only fallback, then same browser for read-only reconciliation')
    i=create(5)
    d=take(i,['internal'],'internal')
    state=reply(i,d,'external')
    assert state['state']=='uncertain' and state['done']==0
    resume(i)
    d=take(i,['external','internal'],'internal',True,True)
    assert reply(i,d,'internal')['state']=='done'
    print('PASS mismatched route does not confirm upload, read-only audit required')
    i=create(6);d=take(i,None,'auto')
    assert reply(i,d,'internal')['state']=='done'
    print('PASS old interactive client also receives internal-first rules')
    engine.HOST.update(exe='mock-only',model='fixture')
    i=create(7)
    received=[]
    def worker(spec,prompt):
        d=json.loads(prompt.splitlines()[-1])
        assert 'in-app browser FIRST' in prompt and d['browserPlan']['order']==['internal','external']
        received.append(d['browserPlan']['selected'])
        r=dict(receiptId=i,batchKey=d['batchKey'],browserUsed='internal',receipts=[],stop='login',message='Login')
        if len(received)>1:r.update(receipts=[dict(n=7,status='draft',evidence='verified offline')],stop='',message='')
        return json.dumps(r),{}
    with patch.object(model,'submit_to_author_host',side_effect=worker):
        assert outbox.once()
        resume(i)
        assert outbox.once() and not outbox.once()
    assert received==['auto','internal']
    print('PASS unattended host learns and pins its own selected browser')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder,patch.dict(os.environ,XINGJIAN_DATA=folder):
        run(Path(folder))
