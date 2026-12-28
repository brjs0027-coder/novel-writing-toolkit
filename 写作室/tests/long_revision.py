"""No network. Verify single intake, resume, exact reassembly, final-only writes."""
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))


def run():
    import store,model,service,engine,review_batches,editor,habits
    store.init()
    engine.HOST=dict(host='codex',model='',exe='fake-host',label='Codex',actor='GPT')
    def create(text,notes=None):
        with store.db(True) as c:
            b=store.create(c,'手里的信'+str(len(text)))
            store.add(c,b,'回程',text,notes)
            return dict(b=b,n=1,rev=store.book(c,b)['rev'],host=engine.binding(),language='zh')
    def get(i):
        with store.db() as c:return engine.job(c,i)
    def send(a,kind='edit',cap=12,**args):
        return service.api('submit',dict(**a,ask='结合我的叙事习惯',kind=kind,cap=cap,**args))
    def output(d):return json.dumps(d,ensure_ascii=False),{}
    long='  '+'\n\n'.join('雪落在他肩上😀。%d。他没有出声，只是重新戴上帽子。'%k for k in range(1333))+'\n\n  '
    offset=long.index('。1193。')
    quote='。1193。'
    source=create(long,[dict(quote=quote,note='这里别动。',start=len(long[:offset].encode('utf16-le'.replace('utf16','utf-16')))//2)])
    cuts=review_batches.spans(long)
    assert len(cuts)>2
    assert ''.join(long[a:b] for a,b in cuts)==long
    seen=[]
    expected=long.replace('没有出声','沉默了片刻')
    task=send(source,materials=['引文 A','引文 B'],cap=2,improveSkill=True)
    def revise(spec,prompt):
        rec=json.loads(prompt.splitlines()[-1])
        seen.append(rec)
        if 'material' in rec:
            if rec['part']==2:assert rec['previous']=='提要 1'
            return output(dict(answer='提要 '+str(rec['part'])))
        assert rec['作者改稿与批注要点']=='提要 2'
        a,b=cuts[rec['本段进度'][0]-1]
        assert rec['目标正文']==long[a:b]
        if a<=offset<b:
            assert rec['作者批注'][0]['quote']==quote and '段号' in rec['批注定位'][0]
        else:assert not rec['作者批注']
        if '审稿' not in rec:return output(dict(issues=[],score=96,voices={}))
        return output(dict(title='不可覆盖标题',body=rec['目标正文'].replace('没有出声','沉默了片刻').strip(),
                           summary='寄信',facts=[],score=86))
    with patch.object(model,'run',side_effect=revise):
        assert engine.once() and engine.once()
        assert get(task)['stage']=='review'
        assert engine.once() and get(task)['state']=='paused'
        with store.db(True) as c:engine.control(c,task,'resume',10)
        while get(task)['state']=='queued':
            assert engine.once()
            with store.db() as c:
                assert store.chapter(c,source['b'],1)['body']==long
        assert len(seen)==len(cuts)*2+2
        assert get(task)['state']=='waiting'
        draft=service.api('mixGet',dict(source,id=task,chapterRev=0))
        assert draft['proposal']==expected and draft['title']=='回程'
        with store.db(True) as c:engine.control(c,task,'approve')
        with store.db() as c:assert store.chapter(c,source['b'],1)['body']==expected
    print('PASS segmented review and polish, multi-batch evidence, UTF-16 comments, exact spaces, resume and no partial write')
    lesson=create('此章内容不该外传。')
    entries=['第二章的对照','第三章的对照','第五章的对照']
    i=send(lesson,'ask',materials=entries,improveSkill=True)
    def guide(spec,prompt):
        obj=json.loads(prompt.splitlines()[-1])
        k=obj['part']
        assert '此章内容不该外传' not in prompt
        assert obj['material']==entries[k-1] and obj['previous']==''.join(entries[:k-1])
        answer=dict(answer=obj['previous']+obj['material'])
        if k==len(entries):answer.update(styleHint=dict(rule='争吵时让人物少说客套话。',why='第二章相同场面改了两次。'))
        return output(answer)
    with patch.object(model,'run',side_effect=guide):
        for _ in entries:assert engine.once()
        assert get(i)['state']=='done'
        assert json.loads(get(i)['result'])['ask']['answer']==''.join(entries)
        with store.db() as c:assert '争吵时' in str(habits.prompt(c,lesson['b']))
    print('PASS automatic whole-book study and reuse without sending unrelated chapters')
    micro=create('他低头喝了口茶。')
    i=send(micro)
    with patch.object(model,'run',side_effect=[output(dict(score=85,issues=[],voices={})),
              output(dict(title='回程',body='他端起杯子。茶早冷了。',summary='茶凉了。',facts=[],score=89))]):
        assert engine.once() and engine.once()
        assert get(i)['state']=='waiting'
    print('PASS a short revision is no longer rejected for containing fewer than 70 characters')
    fresh=create(long)
    task=send(fresh,kind='review')
    with patch.object(model,'run',return_value=output(dict(score=94,issues=['一条'],voices={}))):
        for _ in cuts:assert engine.once()
        assert get(task)['state']=='done'
        assert len(json.loads(get(task)['result'])['review']['issues'])==len(cuts)
    print('PASS read-only review joins all sections')
    with store.db() as c:
        assert not any(row['state']=='failed' for row in c.execute('select state from jobs'))
    second=create(long)
    task=send(second)
    with patch.object(model,'run',return_value=output(dict(score=92,issues=[],voices={}))):
        assert engine.once()
        with store.db(True) as c:
            store.save(c,second['b'],1,0,'回程','手机上又改了。',[])
        assert engine.once() and get(task)['state']=='failed'
        with store.db() as c:assert store.chapter(c,second['b'],1)['body']=='手机上又改了。'
    print('PASS changed text stops pending slices')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        os.environ['XINGJIAN_DATA']=folder
        os.environ['XINGJIAN_TOOLKIT']=str(Path(folder)/'toolkit')
        run()
