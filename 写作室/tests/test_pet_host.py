"""Offline deployment and companion tests. No service, model or network calls."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


class Companion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        work = ROOT.parent / 'work'
        folder = tempfile.TemporaryDirectory(dir=work if work.exists() else ROOT)
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        # A different suite may already have imported these modules. Patch the
        # paths as well as the environment to keep either test order isolated.
        with patch.dict(os.environ, XINGJIAN_DATA=folder.name):
            import model, store, service, engine
        cls.model, cls.store, cls.service, cls.engine = model, store, service, engine
        cls.enterClassContext(patch.object(model, 'ROOT', cls.folder / 'studio'))
        cls.enterClassContext(patch.object(model, 'DATA', cls.folder))
        cls.enterClassContext(patch.object(store, 'DB', cls.folder / 'books.db'))
        cls.enterClassContext(patch.object(service, 'DATA', cls.folder))
        cls.enterClassContext(patch.object(model, 'locate', return_value='mock-cli'))
        cls.enterClassContext(patch.object(model, 'run', side_effect=AssertionError('unexpected generation')))
        store.init()

    def test_pet_toggle_persists_locally_without_changing_books(self):
        api = self.service.api
        marker = self.folder / 'pet.disabled'
        with patch.object(self.engine, 'HOST', self.model.agent('codex')):
            original = api('pet', {})
            home = api('home', {})
            self.assertEqual(set(original), {'actor', 'id', 'state', 'stage'})
            for disabled in (True, True, False, False):
                with self.subTest(disabled=disabled):
                    with patch.object(self.service, 'db', side_effect=AssertionError('no book access')):
                        self.assertEqual(api('petToggle', {'disabled': disabled}), {'disabled': disabled})
                    self.assertEqual(marker.exists(), disabled)
                    status = dict(original, disabled=True) if disabled else original
                    self.assertEqual(api('pet', {}), status)
                    self.assertEqual(api('home', {}), home)
                    with self.assertRaisesRegex(ValueError, '部署电脑'):
                        api('petToggle', {'disabled': not disabled}, False)
                    self.assertEqual(api('pet', {}), status)
                    with patch.object(self.service, 'DATA', self.folder / 'other'):
                        self.assertEqual(api('pet', {}), original)
                    # Reload from disk with a fresh interpreter and a private data root.
                    code = ("import service,engine,model; engine.HOST=model.agent('codex'); "
                            "print(model.enc(service.api('pet',{})))")
                    result = subprocess.check_output([sys.executable, '-B', '-c', code], cwd=ROOT,
                        env=dict(os.environ, XINGJIAN_DATA=str(self.folder)), timeout=15)
                    self.assertEqual(json.loads(result), status)

    def test_pet_toggle_rejects_implicit_values_and_preserves_unrelated_files(self):
        api = self.service.api
        marker = self.folder / 'pet.disabled'
        for payload in [None, {}, [], *({'disabled': x} for x in (None, 0, 1, 'false', 'true', [], {}))]:
            with self.subTest(payload=payload), self.assertRaisesRegex(ValueError, 'disabled'):
                api('petToggle', payload)
        self.assertFalse(marker.exists())
        marker.write_bytes(b'unrelated content')
        self.addCleanup(marker.unlink, missing_ok=True)
        for value in (True, False):
            with self.assertRaisesRegex(ValueError, '未更改'):
                api('petToggle', {'disabled': value})
            self.assertEqual(marker.read_bytes(), b'unrelated content')

    def test_deployment_actors(self):
        actor = self.model.actor_for
        self.assertEqual(actor('openai'), 'GPT')
        self.assertEqual(actor('gemini'), 'Gemini')
        self.assertEqual(actor('unknown'), 'Local')
        for host, name, expected in [
            ('codex', '', 'GPT'), ('claude', '', 'Claude'),
            ('antigravity', '', 'Gemini'), ('antigravity', 'default', 'Gemini'),
            ('antigravity', 'anthropic/claude-sonnet', 'Claude'),
            ('antigravity', 'gemini-pro', 'Gemini'),
            ('antigravity', 'gpt-oss', 'GPT'),
            ('ollama', 'OpenAI/GPT-OSS:20b', 'GPT'),
            ('ollama', 'registry:5000/owner/anthropic-claude3:q4', 'Claude'),
            ('ollama', 'gemini-2.5:latest', 'Gemini'),
            ('ollama', 'qwen3:8b', 'Local'), ('ollama', 'gemma3', 'Local'),
            ('ollama', 'claude/qwen3:gpt', 'Local'), ('ollama', 'gptish', 'Local'),
        ]:
            with self.subTest(host=host, name=name):
                info = self.model.agent(host, name)
                self.assertEqual(info['actor'], expected)
                with patch.object(self.engine, 'HOST', info):
                    self.assertEqual(self.engine.binding(), self.model.enc([host, name]))
                    for local in (True, False):
                        home = self.service.api('home', {}, local)
                        self.assertEqual(home['host']['actor'], expected)
                        self.assertNotIn('exe', home['host'])
                        self.assertEqual(home['local'], local)
                    self.assertEqual(self.service.api('pet', {})['actor'], expected)

    def test_pet_is_local_and_minimal(self):
        with self.assertRaisesRegex(ValueError, '部署电脑'):
            self.service.api('pet', {}, False)
        with patch.object(self.engine, 'HOST', self.model.agent('ollama', 'qwen3:1b')):
            empty = dict(actor='Local', state='idle', stage='', id=0)
            self.assertEqual(self.service.api('pet', {'actor':'GPT'}), empty)
            spec = self.engine.binding()
            with self.store.db(True) as c:
                b = self.store.create(c, '私有书名', '私有灵感')
                def add(stage, state, stamp, binding=spec):
                    return c.execute("""insert into jobs (b,stage,state,stamp,spec,ask,result,msg)
                        values (?,?,?,?,?,'私有指令','私有文章','私有提示')""",
                        (b, stage, state, stamp, binding)).lastrowid
                active = add('draft', 'running', 1)
                other = add('私有内容', 'done', 2)
                add('draft', 'running', 3, 'previous deployment')
            self.assertEqual(self.service.api('pet', {}),
                             dict(actor='Local', state='running', stage='draft', id=active))
            with self.store.db(True) as c:
                c.execute("update jobs set state='done' where id=?", (active,))
            self.assertEqual(self.service.api('pet', {}),
                             dict(actor='Local', state='done', stage='', id=other))
            with self.store.db(True) as c:
                c.execute("update jobs set state='pausing',stage='review' where id=?", (active,))
            self.assertEqual(self.service.api('pet', {}),
                             dict(actor='Local', state='pausing', stage='review', id=active))


if __name__ == '__main__':
    unittest.main()
