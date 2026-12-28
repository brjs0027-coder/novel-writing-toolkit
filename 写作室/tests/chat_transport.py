"""Exercise the same-conversation text relay and Skill boundaries without a real account."""
import json,os,sys,tempfile,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))


def run():
    import store,engine,model,service,skill_catalog,writing_bridge as bridge,outbox,skill_assist,deployment
    store.init()
    assert store.DB.parent.resolve()==Path(os.environ['XINGJIAN_DATA']).resolve()
    def bad(fn):
        try:fn()
        except (ValueError,store.Conflict,PermissionError):return
        raise AssertionError('Operation must be rejected')
    with store.db(True) as c:
        b=store.create(c,'江上')
        store.add(c,b,'客船','门外站着旧日的朋友。')
        rev=store.book(c,b)['rev']
    def handle(action,host='codex',**opts):
        return bridge.handle(dict(host=host,action=action,**opts))
    with patch.object(model,'locate',return_value=None):
        engine.HOST=model.agent('codex',model.CHAT)
        assert model.available(engine.HOST) and not engine.HOST['exe']
        assert deployment.choices(True)['check']['ready']
    def take():
        for _ in range(180):
            pending=handle('list')
            if pending:break
            time.sleep(.025)
        assert len(pending)==1
        view=pending[0]
        assert 'prompt' not in view and 'ticket' not in view and not view['claimed']
        bad(lambda:handle('list','claude'))
        turn=handle('take',id=view['id'])
        assert handle('list')[0]['claimed']
        bad(lambda:handle('take',id=view['id']))
        return turn
    def report(item,obj):
        return handle('report',id=item['id'],report=dict(ticket=item['ticket'],reply=obj))
    with patch.object(model,'_invoke',side_effect=AssertionError('Unexpected remote CLI')),ThreadPoolExecutor(1) as pool:
        with patch.object(bridge,'LIMIT',2):
            turn=pool.submit(model.run,engine.HOST,'only this')
            packet=take()
            assert packet['prompt']=='only this'
            bad(lambda:report(dict(packet,ticket='wrong'),{'text':'x'}))
            assert report(packet,{'answer':'答复'})['received']
            assert json.loads(turn.result(3)[0])['answer']=='答复'
            bad(lambda:report(packet,{'answer':'重复'}))
            assert not handle('list')
            job=service.api('submit',dict(b=b,n=1,rev=rev,host=engine.binding(),kind='edit',ask='本章只改对白'))
            turn=pool.submit(engine.once)
            item=take()
            assert '本章只改对白' in item['prompt']
            with store.db(True) as c:engine.control(c,job,'cancel')
            assert turn.result(4)
            bad(lambda:report(item,{'answer':'late'}))
            with store.db() as c:
                assert engine.job(c,job)['state']=='canceled'
                assert store.chapter(c,b,1)['body']=='门外站着旧日的朋友。'
        with patch.object(bridge,'LIMIT',.03):
            bad(lambda:model.run(engine.HOST,'timeout'))
            assert not handle('list')
        bad(lambda:model.submit_to_author_host(engine.HOST,'Never route publishing to text turns'))
    print('PASS same conversation, no separate CLI, wrong host, ticket, duplicate, cancellation, timeout, no publication')
    request=dict(b=b,n=1,rev=rev,chapterRev=0,host=engine.binding(),language='zh',mode='match',selected=['first'])
    options=[]
    for k,v in enumerate(['first','first','other','disabled','english','nonwriting']):
        options.append(dict(key=v if k!=1 else 'twin',title=v,description='about-'+v,source='内置',group='其他工具' if k==5 else '写作精修',
                          enabled=k!=3,language='en' if k==4 else 'zh',family=v))
    def call(**kw):return service.api('skillAssist',{**request,**kw},local=False)
    with patch.object(skill_catalog,'catalog',return_value=options),patch.object(model,'run') as generate:
        def pick(data,reason='情节'):
            generate.return_value=(json.dumps(dict(ids=data,reason=reason)),{})
        pick([1])
        assert call()['keys']==['other']
        prompt=generate.call_args.args[1]
        assert '门外站着旧日的朋友' in prompt and 'about-other' in prompt
        assert not any('about-'+k in prompt for k in ('english','nonwriting','disabled'))
        for keys in ([0],[1,1],[2],[True],['1'],[-1]):
            pick(keys)
            bad(call)
        bad(lambda:call(mode='draft',idea='只写几句'))
        bad(lambda:call(rev=rev+1))
        bad(lambda:call(host='changed'))
        def disable(*_):
            options[2]['enabled']=False
            return '{"ids":[1]}',{}
        generate.side_effect=disable
        bad(call)
        generate.side_effect=None
        generate.return_value=('{"title":"scene","description":"when to use","text":"example"}',{})
        result=service.api('skillAssist',{**request,'language':'ja','mode':'draft','idea':'短い台詞'},True)
        assert result['title']=='scene'
        assert '短い台詞' in generate.call_args.args[1] and '门外站着旧日的朋友' not in generate.call_args.args[1]
    print('PASS Skill source filtering, aliases, language, paired device, invalid replies and stale snapshots')


if __name__=='__main__':
    with tempfile.TemporaryDirectory()as tmp,patch.dict(os.environ,dict(XINGJIAN_DATA=tmp,XINGJIAN_TOOLKIT=tmp,USERPROFILE=tmp,HOME=tmp)):
        run()
