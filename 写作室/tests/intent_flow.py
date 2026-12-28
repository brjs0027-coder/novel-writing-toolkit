"""Isolated host, permissions, stale data, edition and handoff tests. No network."""
import json
import os
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))


class Intent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global engine, store, model, service, skills, intent
        stack = ExitStack()
        cls.addClassCleanup(stack.close)
        temp = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(temp/'data'),
                                       HOME=str(temp), USERPROFILE=str(temp),
                                       XINGJIAN_TOOLKIT=str(root/'author_toolkit')))
        stack.enter_context(patch.object(Path, 'home', return_value=temp))
        stack.enter_context(patch('subprocess.Popen', side_effect=AssertionError('no CLI')))
        stack.enter_context(patch('socket.socket.connect', side_effect=AssertionError('no network')))
        import engine, store, model, service, skill_catalog as skills, writing_intent as intent
        assert store.DB == temp/'data/books.db'
        engine.HOST = dict(host='codex', model='bound', exe='test', actor='GPT', label='Codex')
        store.init()

    def setUp(self):
        with store.db(True) as c:
            c.execute('delete from jobs')
            self.b = store.create(c, '不出现在分类请求的书名', cfg=dict(mode=4))
            store.add(c,self.b,'甲','私密首句'+'风'*350+'🌊停船。'+'雨'*350+'私密尾句')
            store.add(c,self.b,'乙','第二章特殊标记')
            store.add(c,self.b,'丙','第三章特殊标记')
            store.add(c,self.b,'丁','第四章特殊标记')
            self.req = dict(b=self.b, n=1, rev=store.book(c,self.b)['rev'], chapterRev=0,
                            start=0, quote='', scope='chapter', host=engine.binding(),
                            language='zh', expectedSkills=[], history=[], question='按批注改这一章')

    def plan(self, data, req=None, local=True):
        with patch.object(model,'run',return_value=(json.dumps(data),{})) as transport:
            response = service.api('intentPlan',req or self.req,local)
        host, text = transport.call_args.args
        self.assertEqual(host,engine.HOST)
        for secret in ('私密首句','私密尾句','特殊标记','不出现在分类请求','不要发给分类器'):
            self.assertNotIn(secret,text)
        self.assertNotIn(str(store.DATA),text)
        return response

    def run_task(self, data, req=None, local=True):
        ticket = self.plan(data,req,local)
        self.assertEqual(set(ticket),{'ticket'},ticket)
        return service.api('intentRun',ticket,local)

    def test_bound_host_and_editions(self):
        for host,lang in [('codex','zh'),('claude','en'),('antigravity','ja'),('ollama','zh')]:
            with self.subTest(host=host), patch.dict(engine.HOST,host=host):
                req = dict(self.req,language=lang,host=engine.binding())
                r = self.run_task(dict(action='edit',skills=[12,3]),req,local=False)
                with store.db(True) as c:
                    j=engine.job(c,r['job'])
                    self.assertEqual((j['spec'],j['kind'],j['n'],j['goal'],j['mode']),
                                     (engine.binding(),'edit',1,1,2))
                    edition,keys=skills.task_profile(c,j,store.DATA,[])
                    self.assertEqual(edition,lang)
                    self.assertEqual(len(keys),2)
                    self.assertEqual(store.book(c,self.b)['cfg']['skills'],[])
                    self.assertEqual(len(intent.receipt(c,j['id'])),2)
                    c.execute('delete from jobs')

    def test_selection_never_expands(self):
        req=dict(self.req,scope='passage',quote='停船。',start=356,
                 history=[dict(question='不要发给分类器',answer='知道了')])
        token=self.plan(dict(action='edit',skills=[3],chapters='all'),req)
        with patch.object(model,'run',return_value=(json.dumps(dict(answer='好',replacement='停！')),{})) as call:
            reply=service.api('intentRun',token)
        self.assertEqual(reply['change']['original'],'停船。')
        self.assertEqual(reply['action'],'talk')
        text=call.call_args.args[1]
        self.assertIn('停船。',text)
        for outside in ('私密首句','私密尾句','特殊标记'):
            self.assertNotIn(outside,text)
        with store.db() as c:
            self.assertIn('停船。',store.chapter(c,self.b,1)['body'])
            self.assertFalse(c.execute('select 1 from jobs').fetchone())

    def test_private_skill_and_disabled(self):
        k=service.api('skillSave',dict(name='opinion',title='对白节奏',language='zh',text='不要发给分类器'))['key']
        menu=intent._menu('zh',[],True)
        i=next(i for i,v in menu.items() if v['key']==k)
        token=self.plan(dict(action='edit',skills=[i]))
        service.api('skillToggle',dict(key=k,enabled=False))
        with self.assertRaises(store.Conflict):
            service.api('intentRun',token)
        self.assertFalse(any(x['key']==k for x in intent._menu('zh',[],True).values()))

    def test_one_shot_and_device(self):
        token=self.plan(dict(action='review',skills=[]))
        with self.assertRaises(store.Conflict):
            service.api('intentRun',token,False)
        with self.assertRaises(ValueError):
            service.api('intentRun',dict(token,action='publish'))
        with store.db() as c:
            self.assertFalse(c.execute('select 1 from jobs').fetchone())
        r=service.api('intentRun',token)
        self.assertEqual(r['action'],'review')
        with self.assertRaises(store.Conflict):
            service.api('intentRun',token)

    def test_stale_and_expired(self):
        t=self.plan(dict(action='edit'))
        with patch.dict(engine.HOST,host='antigravity'),self.assertRaises(store.Conflict):
            service.api('intentRun',t)
        t=self.plan(dict(action='edit'))
        with patch.object(intent.time,'monotonic',return_value=10**14),self.assertRaises(store.Conflict):
            service.api('intentRun',t)
        t=self.plan(dict(action='write'))
        with store.db(True) as c:store.touch(c,self.b)
        with self.assertRaises(store.Conflict):service.api('intentRun',t)

    def test_reject_unknown_tools_and_bad_plans(self):
        for data in [dict(action='exec'),dict(action='edit',host='claude'),dict(action='write',path='a'),
                     dict(action='publish',site='qidian',url='https://example.org'),
                     dict(action='talk',skills=[True]),dict(action='edit',skills=[3,3]),
                     dict(action='review',skills=[999999]),dict(action='review',skills='12')]:
            with self.subTest(data=data),self.assertRaises(ValueError):
                self.plan(data)
        with store.db() as c:
            self.assertEqual(c.execute('select count(*) from jobs').fetchone()[0],0)

    def test_widening(self):
        for p in [dict(action='translate',chapters='all',target='en'),
                  dict(action='write',count=4),dict(action='review',chapters='2'),
                  dict(action='translate',chapters='1-7',target='ja'),
                  dict(action='publish',site='not-a-site'),dict(action='translate')]:
            self.assertEqual(self.plan(p)['action'],'clarify')
        for q,nums in [('请翻译前三章',[1,2,3]),('the first three chapters',[1,2,3]),
                       ('第2話から第4話まで',[2,3,4]),('整本译成英文',[1,2,3,4])]:
            self.assertTrue(intent._requested(dict(n=1,question=q),nums,4))

    def test_translation_and_opt_out(self):
        for q,number in [('把前三章翻成日文',1),('不用 Skill，把前三章翻成日文',0)]:
            r=self.run_task(dict(action='translate',chapters='1-3',skills=[9],target='ja'),dict(self.req,question=q))
            self.assertEqual(len(r['autoSkills']),number)
            with store.db(True) as c:
                j=engine.job(c,r['job'])
                self.assertEqual(j['goal'],3)
                self.assertNotEqual(json.loads(j['result'])['book'],self.b)
                self.assertEqual(store.total(c,self.b),4)
                c.execute('delete from jobs')

    def test_preparation_only(self):
        with patch.object(model,'submit_to_author_host',side_effect=AssertionError('must never post')):
            for action in ['publish','extract']:
                r=self.run_task(dict(action=action,site='qidian',chapters='2-3'),
                                dict(self.req,question='准备第2到3章'))
                self.assertEqual(r['range'],'2-3')
                self.assertNotIn('job',r)
                self.assertNotIn('url',r)

    def test_previous_turn_is_only_editing_material(self):
        req = dict(self.req, question='按刚才说的改这章',history=[
            dict(question='停船那句呢？',answer='保留动作。不要发给分类器')])
        reply=self.run_task(dict(action='edit',skills=[]),req)
        with store.db() as c:
            self.assertIn('保留动作',engine.job(c,reply['job'])['ask'])

    def test_new_book(self):
        with store.db(True) as c:
            blank=store.create(c,'新书')
        r=self.run_task(dict(action='write',count=2),dict(self.req,b=blank,rev=0,n=0,question='先写两章'))
        with store.db() as c:
            j=engine.job(c,r['job'])
            self.assertEqual((j['n'],j['goal']),(1,2))
            self.assertEqual(store.total(c,blank),0)


if __name__ == '__main__':
    unittest.main()
