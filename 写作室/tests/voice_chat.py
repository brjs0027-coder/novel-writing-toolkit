"""Offline checks for paragraph conversations. Run python -B tests/voice_chat.py."""
from contextlib import ExitStack
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import urllib.request
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent / 'work'
sys.path.insert(0, str(ROOT))


class VoiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        global store, engine, model, service, voice_chat
        stack = ExitStack()
        cls.addClassCleanup(stack.close)
        folder = stack.enter_context(tempfile.TemporaryDirectory(dir=WORK if WORK.exists() else ROOT))
        temp = Path(folder).resolve()
        stack.enter_context(patch.object(tempfile, 'tempdir', folder))
        stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(temp / 'books'),
                                       XINGJIAN_TOOLKIT=str(temp / 'toolkit')))
        stack.enter_context(patch.object(Path, 'home', return_value=temp))
        stack.enter_context(patch.object(subprocess, 'Popen', side_effect=AssertionError('no processes')))
        stack.enter_context(patch('socket.socket.connect', side_effect=AssertionError('no network')))
        import model, skill_catalog
        stack.enter_context(patch.multiple(skill_catalog, HOME=temp, ROOT=temp / 'app'))
        host = dict(host='codex', model='bound', actor='GPT', label='Codex', exe='test-cli')
        stack.enter_context(patch.object(model, 'agent', return_value=host))
        import store, engine, service, voice_chat
        if store.DB.parent != temp / 'books':
            raise AssertionError('Tests require a fresh process and an isolated database.')
        store.init()
        cls.skills = {}
        for language, text in [('zh', '保留对白节奏。'), ('en', 'Preserve the rhythm.'), ('ja', '会話のリズムを守る。')]:
            cls.skills[language] = service.api('skillSave', dict(name='rhythm', language=language, text=text))['key']
        service.api('skillSave', dict(name='other', language='zh', text='不应选中'))

    def setUp(self):
        q = '别回头。'
        self.body = ('远端开头' + '云' * 340 + '🦊\r\n' + q + '\r\n \ufeff \r\n'
                     + '她说：“' + q + '”\r\n' + '雨' * 340 + '远端结尾')
        body = self.body.replace('\r\n', '\n')
        start = len(body[:body.rfind(q)].encode('utf-16-le')) // 2
        with store.db(True) as c:
            c.execute('delete from jobs')
            cfg = dict(skills=[self.skills['zh']], rules='没有月亮', ban='夜色如墨', style='自然口语')
            self.b = store.create(c, '狐', '不发送此长篇梗概', cfg)
            store.add(c, self.b, '初见', self.body, [dict(quote=q, note='旧批注')])
            store.add(c, self.b, '重逢', '其他章节不发送')
            rev = store.book(c, self.b)['rev']
        self.a = dict(b=self.b, n=1, rev=rev, chapterRev=0, host=engine.binding(), language='zh',
                      expectedSkills=[self.skills['zh']], start=start, quote=q, question='这句像命令吗？',
                      history=[dict(question='是谁？', answer='她。')])
        self.transport = model.run
        self.run_ai = self.enterContext(patch.object(model, 'run', return_value=(
            chr(96)*3 + 'json\n{"answer":"像。","note":"改为请求。"}\n' + chr(96)*3, {})))

    def ask(self, local=True, **changes):
        return service.api('voiceChat', {**self.a, **changes}, local)

    def test_text_turn_exact_selection_and_no_writes(self):
        with store.db() as c:
            before = list(c.iterdump())
        self.assertEqual(self.ask(), dict(answer='像。', note='改为请求。', paragraph=3))
        self.run_ai.assert_called_once()
        host, prompt = self.run_ai.call_args.args
        self.assertEqual(host, engine.HOST)
        data = json.loads(prompt.split('【本次资料】\n', 1)[1])
        self.assertEqual(data['书名'], '狐')
        self.assertEqual(data['章名'], '初见')
        self.assertEqual(data['段号'], 3)
        self.assertEqual(data['选段'], self.a['quote'])
        self.assertTrue(data['前文'].endswith('她说：“'))
        self.assertTrue(data['后文'].startswith('”\n'))
        self.assertEqual(len(data['前文']), 320)
        self.assertEqual(len(data['后文']), 320)
        self.assertEqual(data['硬约束'], '没有月亮')
        self.assertEqual(data['禁用词'], '夜色如墨')
        self.assertEqual(data['语言风格'], '自然口语')
        self.assertEqual(data['最近对话'], self.a['history'])
        self.assertEqual(data['作者问题'], self.a['question'])
        for absent in ('旧批注','远端开头','远端结尾','其他章节不发送','不发送此长篇梗概','不应选中'):
            self.assertNotIn(absent, prompt)
        with store.db() as c:
            self.assertEqual(before, list(c.iterdump()))

    def test_local_and_paired_client_language(self):
        self.run_ai.return_value = ('{"answer":"OK"}', {})
        for language, text in [('zh','保留对白节奏'), ('en','Preserve the rhythm'), ('ja','会話のリズム')]:
            for local in (True, False):
                with self.subTest(local=local, language=language):
                    key = self.skills[language]
                    self.assertEqual(self.ask(local, language=language, expectedSkills=[key])['note'], '')
                    data = json.loads(self.run_ai.call_args.args[1].split('【本次资料】\n', 1)[1])
                    self.assertEqual(list(data['本书选定技能']), [key])
                    self.assertIn(text, data['本书选定技能'][key])

    def test_audio_preparation_only(self):
        a = {k:v for k,v in self.a.items() if k not in ('question', 'history')}
        self.assertEqual(voice_chat.prepare(a, True)['作者问题'], '')
        with self.assertRaises(ValueError):
            service.api('voiceChat', a)
        self.run_ai.assert_not_called()

    def test_offline_transport_envelopes(self):
        """Exercise the actual adapter code, intercepting only the process and HTTP boundaries."""
        self.run_ai.side_effect = self.transport
        text = '{"answer":"OK","note":"Try again."}'
        def process(cmd, **args):
            self.assertEqual(cmd[0], 'test-cli')
            self.assertEqual(cmd[cmd.index('--model')+1], 'bound')
            body = args['input'].decode('utf8')
            if host == 'codex':
                self.assertIn('read-only', cmd)
                Path(cmd[cmd.index('-o')+1]).write_text(text, encoding='utf8')
                event = {'type':'turn.completed'}
            elif host == 'claude':
                self.assertEqual(cmd[cmd.index('--tools')+1], '')
                event = {'result':text}
            else:
                self.assertIn('--sandbox', cmd)
                body = json.loads(body)['message']['content']
                event = {'event':'result', 'result':{'response':text}}
            self.assertIn(self.a['question'], body)
            return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(event).encode(), stderr=b'')

        with patch.object(subprocess, 'run', side_effect=process) as cli, patch.object(urllib.request, 'build_opener') as http:
            for host in ('codex','claude','antigravity','ollama'):
                with self.subTest(host=host), patch.dict(engine.HOST, host=host):
                    http.return_value.open.return_value = BytesIO(json.dumps({'message':{'content':text}}).encode())
                    answer = self.ask(host=engine.binding())
                    self.assertEqual(answer['note'], 'Try again.')
                    self.assertEqual(answer['paragraph'], 3)
            self.assertEqual(cli.call_count, 3)
            http.return_value.open.assert_called_once()
            req = http.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url, 'http://127.0.0.1:11434/api/chat')
            payload = json.loads(req.data)
            self.assertEqual(payload['model'], 'bound')
            self.assertIn(self.a['question'], payload['messages'][0]['content'])

    def test_rejects_untrusted_or_stale_payload_before_call(self):
        for changes in [
            dict(quote='别回头！'), dict(start=self.a['start'] - 1), dict(start=-1),
            dict(start=345, quote='🦊'), dict(start=10**20), dict(quote='云' * 4201),
            dict(quote='别回头。”\n雨'), dict(rev=1), dict(chapterRev=1), dict(n=2), dict(n=True),
            dict(host='["claude",""]'), dict(language='fr'), dict(language='en'), dict(expectedSkills=[]),
            dict(history=[{}]), dict(history=self.a['history'] * 4), dict(question=' '),
            dict(question='\ud800'), dict(question='x'*1001), dict(audio='base64'), dict(relayId=1),
            dict(model='other'), dict(skills=['other']), dict(exe='other'), dict(b=9999),
            dict(expectedSkills=''), dict(expectedSkills=['other'] * 7), dict(expectedSkills=[{}]),
        ]:
            with self.subTest(fields=list(changes)):
                with self.assertRaises(ValueError):
                    self.ask(False, **changes)
        with patch.dict(engine.HOST, exe=''):
            with self.assertRaises(ValueError):
                self.ask()
        self.run_ai.assert_not_called()

    def test_model_errors_are_short_private_and_recoverable(self):
        for bad in [None, '[]', 'unstructured', '{}','{"answer":null}', '{"answer":" "}',
                    json.dumps(dict(answer='a'*481)), json.dumps(dict(answer='a',note='b'*301)),
                    json.dumps(dict(answer='a',note=[])), ' ' * 9000]:
            self.run_ai.return_value = (bad, {})
            with self.assertRaisesRegex(ValueError,'没有收到有效回复'):
                self.ask()
        for error in [OSError('private path'), ValueError('private prompt'), subprocess.TimeoutExpired('cli', 1)]:
            self.run_ai.side_effect = error
            with self.assertRaisesRegex(ValueError,'^语音对话调用失败，请检查当前客户端和模型$'):
                self.ask()
        self.run_ai.side_effect = None
        self.run_ai.return_value = ('{"answer":"OK"}', {})
        self.assertEqual(self.ask()['answer'], 'OK')

    def test_running_job_or_switch_blocks_turn(self):
        for op in ('setDeployment', 'submit'):
            with voice_chat.gate(op, {}), self.assertRaises(store.Conflict):
                self.ask()
        with store.db(True) as c:
            engine.submit(c, self.b, 'ask', ask='谁说的？')
        with self.assertRaisesRegex(store.Conflict, '当前 AI 任务'):
            self.ask()
        self.run_ai.assert_not_called()

    def test_turn_blocks_switch_and_submission_but_never_locks_edits(self):
        def during_turn(*_):
            for op, payload in [('setDeployment', {}), ('voiceChat', self.a), ('submit', {}),
                                ('control', dict(action='resume')), ('control', dict(action='approve'))]:
                with self.assertRaisesRegex(store.Conflict, '正在聊本段'):
                    service.api(op, payload)
            service.api('save', dict(b=self.b, n=1, rev=0, title='初见', body='修改正文', notes=[]))
            return '{"answer":"旧结果"}', {}
        self.run_ai.side_effect = during_turn
        with self.assertRaisesRegex(store.Conflict, '书稿已发生变化'):
            self.ask()
        self.run_ai.assert_called_once()

    def test_disabled_skills_and_deployment_switch_drop_reply(self):
        key = self.skills['zh']
        toggle = lambda enabled: service.api('skillToggle', dict(key=key, enabled=enabled))
        self.addCleanup(toggle, True)
        def disable(*_):
            toggle(False)
            return '{"answer":"已过时"}', {}
        self.run_ai.side_effect = disable
        with self.assertRaisesRegex(store.Conflict, '技能列表'):
            self.ask()
        self.run_ai.side_effect = None
        self.ask(expectedSkills=[])
        self.assertNotIn('保留对白节奏', self.run_ai.call_args.args[1])
        def switch(*_):
            engine.HOST['model'] = 'changed'
            return '{"answer":"已过时"}', {}
        self.run_ai.side_effect = switch
        with patch.dict(engine.HOST), self.assertRaises(store.Conflict):
            self.ask(expectedSkills=[])


if __name__ == '__main__':
    unittest.main()
