"""Real temporary SQLite + scheduler regression. No pairing or model calls required."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent / 'work'


class RelayTest(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(tempfile.TemporaryDirectory(dir=WORK if WORK.exists() else ROOT))
        home = Path(temp).resolve()
        self.enterContext(patch.dict(os.environ, XINGJIAN_DATA=str(home/'data'),
                                     XINGJIAN_TOOLKIT=str(home/'empty'),
                                     USERPROFILE=temp, HOME=temp))
        self.enterContext(patch.object(sys, 'path', [str(ROOT), *sys.path]))
        self.enterContext(patch.dict(sys.modules))
        for name in ('model','store','engine','service','editor','translator','novel_library',
                     'deployment','agy_events','skill_library','skill_catalog','host_link','relay'):
            sys.modules.pop(name,None)
        import model
        model.agent = lambda: dict(host='codex', actor='GPT', exe='offline', model='', label='Codex')
        self.run_model = self.enterContext(patch.object(model,'run', side_effect=AssertionError('no AI')))
        import service, store, engine, skill_catalog
        skill_catalog.HOME, skill_catalog.ROOT = home, home/'app'
        self.store, self.engine, self.service = store, engine, service
        self.assertEqual(store.DB.parent, home/'data')
        store.init()
        self.b = self.call('new', title='渡口', body='初稿')
        self.assertEqual(self.pending(), [])

    def call(self, op, local=True, **kw):
        return self.service.api(op,kw,local)

    def pending(self):
        result = self.call('relayList')
        self.assertEqual(self.call('relayPulse')['count'],len(result))
        return result

    def bookrev(self, b=None):
        return self.call('pulse', b=b or self.b)[0]

    def ch(self, n=1):
        return self.call('chapter',b=self.b,n=n)

    def save(self, local=False, **updates):
        return self.call('save',local,**dict(self.ch(), **updates))

    def mark(self, local=False):
        return self.call('relayMark',local,b=self.b,n=1,chapterRev=self.ch()['rev'])

    def request(self, item, **extra):
        return {**dict(relayId=item['id'], chapterRev=item['chapterRev'], b=self.b,n=1,
                       rev=self.bookrev(),kind='edit',host=self.engine.binding(),cap=2),**extra}

    def test_pulse_tracks_ticket_state_without_exposing_any_text(self):
        def pulse(count):
            result = self.call('relayPulse')
            self.assertEqual(result,self.call('relayPulse',False))
            self.assertEqual(set(result),{'token','count'})
            self.assertIsInstance(result['token'],str)
            self.assertEqual(result['count'],count)
            return result['token']
        self.assertEqual(pulse(0),'0')
        self.save(body='来自手机')
        tokens = [pulse(1)]
        self.mark()
        tokens.append(pulse(1))
        self.save(notes=[dict(quote='手机',note='请注意')])
        tokens.append(pulse(1))
        with self.store.db(True) as c:
            other = self.store.create(c,'其他作品')
            self.store.add(c,other,'第一章','正文')
            self.store.save(c,other,1,0,'新章名','另稿',[])
        self.assertEqual(pulse(1),tokens[-1])
        self.save(local=True,body='PC 编辑')
        tokens.append(pulse(1))
        with self.store.db(True) as c:
            c.execute('update books set title=? where id=?',('渡口新版',self.b))
        tokens.append(pulse(1))
        item = self.mark()
        tokens.append(pulse(1))
        with self.assertRaises(ValueError):
            self.call('submit',**self.request(item,kind='ask'))
        self.assertEqual(pulse(1),tokens[-1])
        self.call('submit',**self.request(item))
        tokens.append(pulse(0))
        self.assertEqual(len(set(tokens)),len(tokens))

    def test_first_phone_save_and_queue_migration_share_one_transaction(self):
        def abort(c,ch,*args):
            self.service.relay._setup(c)
            raise RuntimeError('interrupted')
        with patch.object(self.service.relay,'_upsert',side_effect=abort):
            with self.assertRaises(RuntimeError):
                self.save(body='未提交')
        self.assertEqual(self.ch()['body'],'初稿')
        self.assertEqual(self.call('relayPulse'),dict(token='0',count=0))
        with self.store.db() as c:
            self.assertFalse(self.service.relay._exists(c))

    def test_phone_autosaves_coalesce_and_keep_first_comparison(self):
        self.save(title='渡口 ①')
        item, = self.pending()
        self.assertTrue(self.mark()['marked'])
        self.save(body='最新\n正文')
        latest, = self.pending()
        self.assertFalse(latest['marked'])
        self.save(notes=[{'quote':'最新','note':'更换表述'}])
        expected = self.pending()
        a, = expected
        self.assertEqual(self.call('relayList',False), expected)
        self.assertEqual((a['id'],a['title'],a['chapter'],a['n'],a['b']),
                         (item['id'],'渡口','渡口 ①',1,self.b))
        self.assertEqual((a['chars'],a['notes'],a['stale'],a['marked']),(4,1,False,False))
        self.assertEqual((a['chapterRev'],a['currentRev']), (3,3))
        self.assertNotIn('最新',json.dumps(a,ensure_ascii=False))
        self.assertNotIn('更换表述',json.dumps(a,ensure_ascii=False))
        self.assertEqual(a['baseline'],item['baseline'])
        self.assertEqual(self.call('past',b=self.b,n=1,id=a['baseline'])['body'],'初稿')
        self.store.init()
        self.assertEqual(self.pending(),expected)
        self.run_model.assert_not_called()

    def test_phone_new_add_and_restore(self):
        second = self.call('new',False,title='双章',body='第一章 沉船\n船舷\n第二章 上岸\n码头')
        self.assertEqual({(x['b'],x['n']) for x in self.pending()}, {(second,1),(second,2)})
        n = self.call('add',False,b=self.b,rev=self.bookrev(),title='夜航',body='晚风')
        self.assertEqual(n,2)
        ch = self.save(local=True,body='改后')
        before = self.call('history',b=self.b,n=1)[0]
        self.call('restore',False,b=self.b,n=1,rev=ch['rev'],id=before['id'])
        self.assertEqual(self.ch()['body'],'初稿')
        self.assertEqual({(x['b'],x['n']) for x in self.pending()}, {(second,1),(second,2),(self.b,2),(self.b,1)})
        self.assertEqual(self.mark()['id'],self.pending()[0]['id'])

    def test_noop_retry_does_not_reopen_or_falsely_mark_stale(self):
        self.save()
        self.assertEqual(self.pending(),[])
        ch = self.ch()
        payload = dict(ch,body='手机正文')
        self.call('save',False,**payload)
        self.mark()
        self.save(local=True)
        item, = self.pending()
        self.assertFalse(item['stale'])
        self.assertTrue(item['marked'])
        self.call('relayDismiss',relayId=item['id'],chapterRev=item['chapterRev'])
        self.call('save',False,**payload)
        self.assertEqual(self.pending(),[])
        self.assertGreater(self.mark()['id'],item['id'])

    def test_stale_on_pc_edit_and_comparison_restarts_after_pc_revision(self):
        self.save(body='来自手机')
        earlier = self.mark()
        pc = self.save(local=True,body='电脑插入')
        item, = self.pending()
        self.assertTrue(item['stale'])
        self.assertEqual(item['chapterRev'],earlier['chapterRev'])
        self.assertEqual(item['currentRev'],pc['rev'])
        with self.assertRaises(self.store.Conflict):
            self.call('submit',**self.request(item))
        with self.assertRaises(self.store.Conflict):
            self.call('relayMark',False,b=self.b,n=1,chapterRev=earlier['chapterRev'])
        with self.assertRaises(self.store.Conflict):
            self.save(body='过期的改稿',rev=earlier['chapterRev'])
        self.assertEqual(self.pending(),[item])
        self.save(body='二次改动')
        item, = self.pending()
        self.assertNotEqual(item['baseline'],earlier['baseline'])
        self.assertEqual(self.call('past',b=self.b,n=1,id=item['baseline'])['body'],'电脑插入')
        self.assertFalse(item['stale'])
        self.save(local=True,body='电脑复查')
        refreshed = self.mark(local=True)
        self.assertIsNone(refreshed['baseline'])
        self.assertFalse(refreshed['stale'])

    def test_dismiss_protects_newer_phone_changes_and_does_not_delete_content(self):
        item = self.mark()
        args = dict(relayId=item['id'],chapterRev=item['chapterRev'])
        with self.assertRaises(ValueError):
            self.call('relayDismiss',False,**args)
        self.save(body='继续写')
        with self.assertRaises(self.store.Conflict):
            self.call('relayDismiss',**args)
        current, = self.pending()
        self.save(local=True,body='保留电脑稿')
        self.assertTrue(self.call('relayDismiss',relayId=current['id'],chapterRev=current['chapterRev']))
        self.assertEqual(self.pending(),[])
        self.assertEqual(self.ch()['body'],'保留电脑稿')

    def test_wrong_target_stale_host_busy_or_failed_queue_preserve_pending(self):
        other = self.call('new',title='新书',body='其他作品')
        self.call('add',b=self.b,rev=self.bookrev(),title='第二章',body='岸')
        item = self.mark()
        request = self.request(item)
        for change in (dict(b=other,rev=self.bookrev(other)),dict(n=2),dict(kind='ask'),
                       dict(kind='translate'),dict(host='changed'),dict(cap=0),
                       dict(expectedSkills=['invalid']),dict(relayId=True),dict(chapterRev=False),
                       dict(rev=request['rev']-1),dict(chapterRev=10),dict(relayId=None)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.call('submit',**dict(request,**change))
        with self.assertRaises(ValueError):
            self.call('submit',False,**request)
        with patch.object(self.service.skill_catalog,'freeze',side_effect=RuntimeError('interrupted')):
            with self.assertRaises(RuntimeError):
                self.call('submit',**request)
        with self.store.db() as c:
            self.assertEqual(c.execute('select count(*) from jobs').fetchone()[0],0)
        # Existing standalone submission on paired devices remains supported.
        self.call('submit',False,b=self.b,n=1,kind='review',rev=self.bookrev(),host=self.engine.binding())
        with self.assertRaisesRegex(ValueError,'未结束'):
            self.call('submit',**request)
        self.assertEqual(self.pending(),[item])

    def test_too_large_or_empty_payload_never_consumes_ticket(self):
        for body,notes in (('  ',[]),('整'*30001,[]),('正文',[{'quote':'','note':'评'*70000}])):
            self.save(body=body,notes=notes)
            item, = self.pending()
            with self.assertRaises(ValueError):
                self.call('submit',**self.request(item))
            self.assertEqual(self.pending(),[item])
        with self.store.db() as c:
            self.assertEqual(c.execute('select count(*) from jobs').fetchone()[0],0)

    def test_double_submit_queues_once_and_does_not_claim_another_chapter(self):
        self.call('add',False,b=self.b,rev=self.bookrev(),title='第二章',body='岸')
        item = self.mark()
        request = self.request(item,kind='review')
        def submit():
            try:
                return self.call('submit',**request)
            except self.store.Conflict:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(submit) for _ in range(2)]
            self.assertEqual(sum(x.result() is not None for x in futures),1)
        self.assertEqual([x['n'] for x in self.pending()],[2])
        with self.store.db() as c:
            self.assertEqual(c.execute('select count(*) from jobs').fetchone()[0],1)

    def test_queued_request_uses_phone_text_notes_and_chosen_skills_on_pc(self):
        key = self.call('skillSave',name='coast',language='zh',text='沿用方言。')['key']
        self.b = self.call('new',title='浙江',body='旧正文',cfg=dict(skills=[key]))
        notes = [{'quote':'折返','note':'换一个动词','tags':['动词']}]
        self.save(body='她折返。',notes=notes)
        item = self.mark()
        jid = self.call('submit',**self.request(item,ask='保留视角。',expectedSkills=[key]))
        self.assertEqual(self.pending(),[])
        self.run_model.assert_not_called()
        self.run_model.side_effect = None
        self.run_model.return_value = ('{"voices":{},"issues":[],"score":81}',{})
        self.assertTrue(self.engine.once())
        spec, prompt = self.run_model.call_args.args
        self.assertEqual(spec,self.engine.HOST)
        ctx = json.loads(prompt.split('【本次资料】\n',1)[1])
        self.assertEqual(ctx['目标正文'],'她折返。')
        self.assertEqual(ctx['作者批注'],notes)
        self.assertEqual(ctx['作者要求'],'保留视角。')
        self.assertIn('沿用方言。',ctx['本书选定技能'][key])
        with self.store.db() as c:
            self.assertEqual(self.engine.job(c,jid)['stage'],'polish')
        self.assertEqual(self.ch()['body'],'她折返。')

    def test_edit_after_enqueue_stops_old_dispatch_and_preserves_new_ticket(self):
        old = self.mark()
        jid = self.call('submit',**self.request(old))
        latest = self.save(body='任务排队中再次改稿')
        self.assertTrue(self.engine.once())
        self.run_model.assert_not_called()
        item, = self.pending()
        self.assertGreater(item['id'],old['id'])
        self.assertEqual(item['chapterRev'],latest['rev'])
        with self.store.db() as c:
            self.assertEqual(self.engine.job(c,jid)['state'],'failed')


if __name__ == '__main__':
    unittest.main(verbosity=2)
