"""Offline transport regression. Run python -B tests/host_prompt_test.py.

Use the real submit, worker, prompt and model.run paths. Intercept only the
process boundary, including Codex's output file and agy's stream-JSON envelope.
"""
from contextlib import redirect_stdout
from io import StringIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent / 'work'
sys.path.insert(0, str(ROOT))


class HostPromptTest(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory(dir=WORK if WORK.exists() else ROOT))
        self.root = Path(folder).resolve()
        self.enterContext(patch.object(tempfile, 'tempdir', folder))
        self.enterContext(patch.dict(os.environ, XINGJIAN_DATA=str(self.root / 'data'),
                                    XINGJIAN_TOOLKIT=str(self.root / 'toolkit')))
        self.enterContext(patch.object(subprocess, 'Popen', side_effect=AssertionError('no child processes')))
        self.enterContext(patch('socket.socket.connect', side_effect=AssertionError('no network')))
        self.transport = self.enterContext(patch.object(subprocess, 'run', side_effect=self.reply))
        import model, skill_catalog
        self.enterContext(patch.multiple(skill_catalog, HOME=self.root / 'home', ROOT=self.root / 'app'))
        self.enterContext(patch.object(model, 'agent', return_value={}))  # Skip host discovery.
        import engine, store, service
        self.assertEqual(store.DB.parent, self.root / 'data')
        store.init()
        self.engine, self.store, self.api = engine, store, service.api

    def reply(self, cmd, *, cwd, **kwargs):
        self.assertEqual(Path(cwd).resolve().parent, self.root)
        answer = ({'title':'Chapter', 'paragraphs':[{'id':1, 'text':'Offline sample.'}]}
                  if self.kind == 'translate' else {'answer':'离线测试'})
        text = json.dumps(answer)
        if self.host == 'codex':
            output = Path(cmd[cmd.index('-o') + 1])
            self.assertEqual(output, Path(cwd) / 'reply.txt')
            output.write_text(text, 'utf-8')
            event = {'type':'turn.completed'}
        elif self.host == 'antigravity':
            event = {'event':'result', 'result':{'response':text}}
        else:
            event = {'result':text}
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(event).encode(), stderr=b'')

    def sent_prompt(self, exe):
        self.transport.assert_called_once()
        args, kwargs = self.transport.call_args
        cmd = args[0]
        self.assertEqual(cmd[0], exe)
        self.assertFalse(kwargs.get('shell'))
        stdin = kwargs['input'].decode('utf-8')
        if self.host == 'codex':
            self.assertEqual((cmd[1], cmd[-1]), ('exec', '-'))
            for flag in ('--no-read-memories', '--no-subagents', '--ignore-user-config', '--ephemeral'):
                self.assertIn(flag, cmd)
            self.assertEqual(cmd[cmd.index('-s') + 1], 'read-only')
            self.assertIn(('--disable', 'shell_tool'), list(zip(cmd, cmd[1:])))
            options = {v for k, v in zip(cmd, cmd[1:]) if k == '-c'}
            self.assertTrue({'skills.include_instructions=false', 'skills.bundled.enabled=false'} <= options, options)
        elif self.host == 'claude':
            for flag in ('-p', '--disable-slash-commands', '--no-session-persistence'):
                self.assertIn(flag, cmd)
            self.assertEqual(cmd[cmd.index('--tools') + 1], '')
            self.assertEqual(cmd[cmd.index('--output-format') + 1], 'json')
        else:
            self.assertIn('--sandbox', cmd)
            denied = json.loads(cmd[cmd.index('--settings')+1])['permissions']['deny']
            for capability in ('command','read_file','write_file','read_url','execute_url','mcp'):
                self.assertIn(capability+'(*)',denied)
            self.assertIn('--disable-slash-commands', cmd)
            for flag in ('--input-format', '--output-format'):
                self.assertEqual(cmd[cmd.index(flag) + 1], 'stream-json')
            self.assertEqual(cmd[cmd.index('-p') + 1], '')
            self.assertTrue(stdin.endswith('\n'))
            event = json.loads(stdin)
            self.assertEqual((event['event'], event['message']['role']), ('user', 'user'))
            stdin = event['message']['content']
        return stdin

    def test_only_selected_enabled_skills_reach_each_transport(self):
        def add(name, lang, marker):
            return self.api('skillSave', dict(name=name, language=lang, text=marker))['key']
        selected = {'zh':add('voice', 'zh', 'VOICE-ZH-正文'), 'en':add('voice', 'en', 'VOICE-EN-正文')}
        keep = {lang:add('keep', lang, 'KEEP-正文') for lang in selected}
        for lang in selected:
            add('unused', lang, 'UNSELECTED-正文')
        for self.host, exe in (('codex','mock-codex'), ('antigravity','mock-agy'), ('claude','mock-claude')):
            self.engine.HOST = dict(host=self.host, exe=exe, model='', label=self.host)
            for self.kind, lang in (('ask','zh'), ('translate','en')):
                book = self.api('new', dict(title='临时书稿', body='临时原文。', cfg={'skills':[selected['zh'], keep['zh']]}))
                retained = keep[lang]
                marker = 'VOICE-' + lang.upper() + '-正文'
                for state in ('enabled', 'disabled-in-queue', 'disabled', 'restored'):
                    with self.subTest(host=self.host, kind=self.kind, state=state):
                        if state == 'restored':
                            self.api('skillToggle', dict(key=selected['en'], enabled=True))
                        expected = [retained] if state == 'disabled' else [selected[lang], retained]
                        rev = self.api('open', {'b':book})['book']['rev']
                        jid = self.api('submit', dict(b=book, n=1, rev=rev, kind=self.kind, language=lang,
                            expectedSkills=expected, host=self.engine.binding(), target='en', ask='离线检查'))
                        if state == 'disabled-in-queue':
                            self.api('skillToggle', dict(key=selected['zh'], enabled=False))
                        self.transport.reset_mock()
                        with redirect_stdout(StringIO()):
                            self.assertTrue(self.engine.once())
                        with self.store.db() as c:
                            job = self.engine.job(c, jid)
                            self.assertEqual((job['state'], job['calls']), ('done', 1), job['msg'])
                        prompt = self.sent_prompt(exe)
                        payload = json.loads(prompt.rsplit('\n', 1)[1])
                        skills = payload['skills' if self.kind == 'translate' else '本书选定技能']
                        enabled = state in ('enabled', 'restored')
                        self.assertEqual(set(skills), {selected[lang], retained} if enabled else {retained})
                        self.assertIn('KEEP-正文', skills[retained])
                        self.assertNotIn('UNSELECTED-正文', prompt)
                        self.assertEqual(prompt.count('VOICE-'), int(enabled))
                        self.assertEqual(marker in prompt, enabled)


if __name__ == '__main__':
    unittest.main(verbosity=2)
