"""Durable translation regression, temporary book store and strict in-process model double."""
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch


ROOT=Path(__file__).resolve().parents[1]


def run(folder):
    test_skill=folder/'SKILL.md'
    test_skill.write_text('风格样例'+('示'*15600)+'不可带入','utf-8')
    (folder/'host.json').write_text('{"host":"ollama","model":"translation-test"}','utf8')
    sys.path.insert(0,str(ROOT))
    import engine,model,service,store,translator,skill_catalog
    assert store.DB.parent==folder
    store.init()
    engine.HOST=dict(host='ollama',model='translation-test',label='Test',exe='test-stub',actor='Local')
    calls=[]
    mode='ok'

    def source(*chapters):
        with store.db(True) as c:
            b=store.create(c,'测试本','',dict(skills=['Test/译法']))
            for i,body in enumerate(chapters,1):
                store.add(c,b,'章'+str(i),body,[dict(quote='测试',note='原稿批注')])
            return b

    def submit(b,cap=12,**changes):
        with store.db() as c:
            rev=store.book(c,b)['rev']
        payload=dict(b=b,n=2,rev=rev,host=engine.binding(),kind='translate',target='en',
                     ask='保留引号',cap=cap,delay=0)
        return service.api('submit',{**payload,**changes},True)

    def current():
        with store.db() as c:return engine.job(c,j)

    def control(action,extra=0):
        return service.api('control',dict(b=b,id=j,action=action,extra=extra),True)

    def reject(fn):
        try:fn()
        except ValueError:return
        raise AssertionError('expected request to be rejected')

    def fake(host,prompt):
        assert host==engine.HOST
        data=json.loads(prompt.split('\n',1)[1])
        assert data['target']=='英语' and data['instructions']=='保留引号'
        skill=data['skills']['Test/译法']
        assert skill.startswith('风格样例') and len(skill)==15600 and '不可带入' not in skill
        calls.append(data)
        if mode=='pause':control('pause')
        if mode=='cancel':control('cancel')
        if mode=='remote':
            with store.db(True) as c:store.touch(c,b)
        if mode=='error':raise RuntimeError('temporary failure')
        items=[dict(id=x['id'],text='T'+x['text']) for x in data['paragraphs']]
        if mode=='missing':items=items[1:]
        if mode=='badid':items[0]['id']=True
        if mode=='empty':items[0]['text']=''
        if mode=='extra':items[0]['text']='T\nT'
        return store.enc(dict(title='Part '+str(data['chapter']),paragraphs=items,
                              terms={'海':'T海'})),dict(input_tokens=10,output_tokens=12)

    with patch.object(model,'run',side_effect=fake),patch.object(skill_catalog,'_discover',side_effect=lambda data:[('Test','译法',test_skill,test_skill.read_text('utf8'))]):
        reject(lambda:submit(source()))
        from chapters import select_numbers
        assert select_numbers('１，3 - 4、3',5)==[1,3,4]
        b=source('章一','海二','章三','海四','海五')
        for bad in [[],[0],[True],['2'],None,'2,','1-8','-1','0','4-3']:
            reject(lambda:submit(b,chapters=bad))
        j=submit(b,cap=1,chapters='4，2，5')
        assert engine.once() and current()['state']=='paused'
        state=translator.info(current())
        assert state['completed']==1 and state['sourceChapter']==4 and state['scope']=='2, 4-5'
        control('resume',3)
        assert engine.once() and engine.once() and current()['state']=='done'
        assert [v['chapter'] for v in calls]==[2,4,5] and not calls[1]['previousTranslation'] and calls[2]['previousTranslation']
        with store.db() as c:
            assert [store.chapter(c,state['book'],k)['body'] for k in (1,2,3)]==['T海二','T海四','T海五']
            assert store.total(c,b)==5 and store.chapter(c,b,2)['body']=='海二'
        print('PASS chapter subset · 2, 4-5 · checkpoint and continuation')
        calls.clear()
        text='  海\r\n\r\n　黄昏，'+('潮'*2248)+'。\n\n'
        b=source(text,'\n\n秋风。\n','')
        reject(lambda:submit(b,0))
        reject(lambda:submit(b,201))
        reject(lambda:submit(b,target=''))
        reject(lambda:submit(b,host='wrong'))
        j=submit(b,1)
        reject(lambda:submit(b))
        state=translator.info(current())
        dest=state['book']
        assert state['parts']==3 and dest!=b
        assert engine.once()
        assert current()['state']=='paused' and current()['calls']==1
        assert translator.info(current())['part']==2
        with store.db() as c:assert store.total(c,dest)==0
        reject(lambda:control('resume'))
        control('resume',10)
        mode='pause'
        assert engine.once()
        assert current()['state']=='paused'
        assert translator.info(current())['part']==3
        # Simulate an unexpected shutdown. Already committed pieces are never rerun.
        control('resume')
        with store.db(True) as c:engine.state(c,j,'running')
        store.init()
        assert current()['state']=='paused'
        control('resume')
        mode='ok'
        while engine.once():pass
        assert current()['state']=='done' and current()['calls']==5
        assert [(x['chapter'],x['part']) for x in calls]==[(1,1),(1,2),(1,3),(2,1),(3,1)]
        assert calls[1]['glossary']=={'海':'T海'}
        assert calls[1]['translatedTitle']=='Part 1'
        with store.db() as c:
            assert store.total(c,dest)==3
            assert store.chapter(c,b,1)['body']==text and store.chapter(c,b,1)['notes'][0]['note']=='原稿批注'
            assert store.chapter(c,dest,1)['body'].replace('T','')==text
            assert store.chapter(c,dest,2)['body']=='\n\nT秋风。\n'
            assert store.chapter(c,dest,3)['body']==''
        print('PASS isolated edition, author skills, blank lines, long paragraph, cap and interrupted resume')


        for mode in ['missing','badid','empty','extra','error']:
            b=source('原文。')
            j=submit(b)
            dest=translator.info(current())['book']
            assert engine.once()
            assert current()['state']=='failed' and current()['calls']==1,current()
            assert not engine.once()
            with store.db() as c:assert store.total(c,dest)==0
            control('resume')
            mode='ok'
            assert engine.once()
            assert current()['state']=='done' and current()['calls']==2,current()
        print('PASS malformed responses do not commit, retry is explicit and budgeted')
        for mode in ['cancel','remote']:
            b=source('海。')
            j=submit(b)
            dest=translator.info(current())['book']
            assert engine.once()
            assert current()['state']=='canceled',current()
            with store.db() as c:assert store.total(c,dest)==0
        b=source('海。','第二章。')
        mode='ok'
        j=submit(b)
        dest=translator.info(current())['book']
        assert engine.once()
        with store.db(True) as c:store.add(c,dest,'作者新增','保护这段。')
        assert engine.once()
        assert current()['state']=='failed' and current()['calls']==1,current()
        with store.db() as c:assert store.chapter(c,dest,2)['body']=='保护这段。'
        print('PASS cancellation, in-flight source changes and target protection')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,XINGJIAN_DATA=d):
        run(Path(d))

