"""Offline regression. Exercise real DB and scheduler, replay only recorded model outputs."""
import os,sys,time,json,unittest,tempfile,sqlite3
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
tmp=tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ['XINGJIAN_DATA']=tmp.name
from store import *
import editor,engine,model,service
sample=json.loads((ROOT/'example.json').read_text('utf8'))
engine.HOST=model.agent('ollama','offline-test')
def replay(s,prompt=None):
    with db() as c:
        a=one(c,"select * from jobs where state in ('running','pausing','stopping') order by id desc limit 1")
        stage=a['stage']
    if stage=='ask':return enc(dict(answer='原文见上章')),{}
    if stage=='index':stage='polish'
    return next(r['data'] for r in sample['steps'] if r['stage']==stage and r['n']==(1 if stage=='plan' else min(a['n'],2))),{}
def get(i):
    with db() as c:return engine.job(c,i)
def control(i,action,extra=0):
    with db(True) as c:return engine.control(c,i,action,extra)
def api(op,**kw):return service.api(op,kw)
class Cases(unittest.TestCase):
    def setUp(self):
        if DB.exists():DB.unlink()
        init()
        self.m=patch.object(model,'run',replay);self.m.start()
        self.addCleanup(self.m.stop)
    def seed(self,**cfg):
        with db(True) as c:
            return create(c,'潮声','一句话',dict({'mode':4,'lockPlan':False},**cfg))
    def submit(self,b,**kw):
        with db(True) as c:return engine.submit(c,b,**kw)
    def finish(self):
        for _ in range(30):
            if not engine.once():return
        self.fail('unbounded loop')
    def test_original(self):
        b=self.seed();i=self.submit(b,num=2,cap=7)
        self.finish()
        self.assertEqual(get(i)['state'],'done')
        with db() as c:
            self.assertEqual(total(c,b),2)
            self.assertEqual(c.execute('select count(*) from facts').fetchone()[0],12)
            self.assertTrue(any(f['closed'] for f in facts(c,b)))
            j=engine.job(c,i);j.update(stage='review',n=1,result='{}')
            self.assertNotIn('两岸旧铃的刀痕',editor.context(c,j))
    def test_recover_cap(self):
        b=self.seed();i=self.submit(b,cap=1);self.finish()
        self.assertEqual(get(i)['state'],'paused')
        with self.assertRaises(ValueError):control(i,'resume')
        control(i,'resume',3);self.finish()
        self.assertEqual((get(i)['calls'],get(i)['state']),(4,'done'))
    def test_author(self):
        b=self.seed(mode=1);i=self.submit(b,num=2)
        for stage in ['plan','draft','polish']:
            self.finish();self.assertEqual((get(i)['stage'],get(i)['state']),(stage,'waiting'))
            control(i,'approve')
        self.assertEqual(get(i)['state'],'done')
        b=self.seed(mode=0)
        with self.assertRaises(ValueError):self.submit(b)
    def test_guard(self):
        b=self.seed(ban='母钟');i=self.submit(b)
        self.finish()
        self.assertEqual(get(i)['state'],'failed')
        self.assertFalse(api('open',b=b)['chapters'])
        with self.assertRaises(ValueError):control(i,'approve')
    def test_interruption_and_host(self):
        b=self.seed();i=self.submit(b)
        with db(True) as c:engine.state(c,i,'running')
        init()
        self.assertEqual(get(i)['state'],'paused')
        with patch.object(engine,'HOST',model.agent('ollama','new')):
            with self.assertRaises(Conflict):control(i,'resume')
        control(i,'resume')
        def stop(host,s):
            control(i,'pause');return replay(s)
        with patch.object(model,'run',stop):engine.once()
        self.assertEqual(get(i)['state'],'paused')
        control(i,'resume')
        self.assertEqual(get(i)['stage'],'draft')
        self.finish()
        self.assertEqual(get(i)['calls'],4)
    def test_job_rejects_stale(self):
        b=self.seed();i=self.submit(b)
        def race(host,s):
            with db(True) as c:add(c,b,'手写','保留我')
            return replay(s)
        with patch.object(model,'run',race):engine.once()
        self.assertEqual(get(i)['state'],'canceled')
        self.assertEqual(api('chapter',b=b,n=1)['body'],'保留我')
    def test_cancellation(self):
        b=self.seed();i=self.submit(b)
        def stop(host,s):
            control(i,'cancel');return replay(s)
        with patch.object(model,'run',stop):engine.once()
        self.assertEqual(get(i)['state'],'canceled')
        self.assertFalse(api('open',b=b)['book']['blue'])
    def test_bad_json(self):
        b=self.seed();i=self.submit(b)
        with patch.object(model,'run',return_value=('{"bad":"format"}',{})):engine.once()
        self.assertEqual(get(i)['state'],'failed');self.assertFalse(api('open',b=b)['book']['blue'])
        control(i,'resume');self.finish();self.assertEqual(get(i)['state'],'done')
    def test_edit_learn_and_revert(self):
        b=self.seed(learn=True);self.submit(b);self.finish()
        a=api('chapter',b=b,n=1)
        api('save',b=b,n=1,rev=0,title=a['title'],body=a['body'].replace('第九声','第八声'),notes=[])
        self.assertTrue(api('open',b=b)['prefs'])
        self.assertFalse(api('open',b=b)['facts'])
        with self.assertRaises(Conflict):api('save',b=b,n=1,rev=0,title='race',body='过期',notes=[])
        v=api('history',b=b,n=1)[0]
        api('restore',b=b,n=1,id=v['id'],rev=1)
        self.assertEqual(a['body'],api('chapter',b=b,n=1)['body'])
        j=self.submit(b,kind='index');self.finish()
        self.assertTrue(api('open',b=b)['facts'])
        j=self.submit(b,kind='edit');self.finish()
        self.assertEqual(get(j)['state'],'waiting');control(j,'approve')
        self.assertEqual(api('chapter',b=b,n=1)['rev'],3)
    def test_edition(self):
        b=api('import',data=json.loads(enc(sample)))
        self.assertEqual(len(api('history',b=b,n=1)),1)
        self.assertEqual(len(api('steps',b=b,id=1)['steps']),7)
        h=api('open',b=b)
        new=api('fork',b=b,n=1,rev=h['book']['rev'],title='支线')
        self.assertEqual(len(api('open',b=new)['chapters']),1)
        self.assertTrue(all(f['n']<=1 for f in api('open',b=new)['facts']))
        self.assertIn('绳槽',api('export',b=b))
        with self.assertRaises(ValueError):service.api('backup',{},False)
        self.assertTrue(Path(api('backup')).is_file())
    def test_scale(self):
        t=time.perf_counter();b=self.seed()
        with db(True) as c:
            for i in range(1000):
                add(c,b,'测试章'+str(i),'清晨，雾从港口飘进了街巷。'*178+('南站的铜钥匙' if i==13 else ''))
        with db() as c:
            self.assertEqual(lookup(c,b,'南站的铜钥匙')[0]['n'],14)
            self.assertEqual(lookup(c,b,'铜钥')[0]['n'],14)
            j=engine.submit(c,b,kind='write')
            size=len(editor.context(c,engine.job(c,j)))
            self.assertLess(size,8000)
            print('1000 chapters',c.execute('select sum(chars) from chapters').fetchone()[0],'chars',round(time.perf_counter()-t,3),'s, context',size)
    def test_delayed_and_index(self):
        b=api('import',data=json.loads(enc(sample)))
        i=self.submit(b,kind='index',num=2,delay=600)
        self.assertFalse(engine.once());control(i,'cancel')
        j=self.submit(b,kind='index',num=2);self.finish()
        self.assertEqual(get(j)['calls'],2)

    def test_exact_span(self):
        b=self.seed()
        with db(True) as c:add(c,b,'孤岛','🌙钟声。钟声。')
        i=self.submit(b,kind='line',ask=enc(dict(start=4,quote='钟声',instruction='换词')))
        with patch.object(model,'run',return_value=(enc(dict(replacement='回响')),{})):engine.once()
        self.assertEqual(get(i)['state'],'waiting')
        control(i,'approve')
        self.assertEqual(api('chapter',b=b,n=1)['body'],'🌙钟声。回响。')
    def test_world_and_boundary(self):
        b=api('import',data=json.loads(enc(sample)))
        h=api('open',b=b)['book']
        api('fact',b=b,rev=h['rev'],n=0,kind='规则',name='前史',value='禁止重造',due=0)
        i=self.submit(b,kind='world',n=1)
        with db() as c:
            p=editor.context(c,engine.job(c,i))
            self.assertIn('禁止重造',p)
            self.assertNotIn('优先于旧章纲的修订建议',p)
            self.assertNotIn('两岸旧铃的刀痕',p)
        ev=dict(title='选择',timeline='今夜',signal='信',impact='后果')
        with patch.object(model,'run',return_value=(enc(dict(events=[ev,ev],opportunity='独立事件')),{})):engine.once()
        self.assertEqual(get(i)['state'],'done')
        self.assertEqual(api('open',b=b)['book']['rev'],h['rev']+1)
    def test_recent_dialogue(self):
        b=self.seed()
        with db(True) as c:add(c,b,'始','台阶')
        i=self.submit(b,kind='ask',n=1,ask='鸟藏在哪里')
        self.finish()
        j=self.submit(b,kind='ask',n=1,ask='再讲一个')
        with db() as c:self.assertIn('鸟藏在哪里',editor.context(c,engine.job(c,j)))

if __name__=='__main__':unittest.main()

