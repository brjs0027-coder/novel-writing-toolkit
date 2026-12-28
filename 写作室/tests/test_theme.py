"""The deployment's theme is shared, but only the local session may change it."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
PRESET = dict(name='calm', accent='#bb6478', paper='#fffdf9', decor='soft', night=False)


class Theme(unittest.TestCase):
    def setUp(self):
        work = ROOT.parent / 'work'
        folder = tempfile.TemporaryDirectory(dir=work if work.exists() else ROOT)
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.path = self.folder / 'theme.json'
        self.enterContext(patch.dict(os.environ, XINGJIAN_DATA=folder.name))
        import engine, model, service, store
        self.service = service
        self.api = service.api
        self.enterContext(patch.object(service, 'DATA', self.folder))
        self.enterContext(patch.object(store, 'DB', self.folder / 'books.db'))
        self.enterContext(patch.object(model, 'DATA', self.folder))
        self.enterContext(patch.object(model, 'locate', return_value='mock-cli'))
        self.enterContext(patch.object(engine, 'HOST', model.agent('codex')))
        store.init()

    def test_default_roundtrip_and_reset(self):
        home = self.api('home', {})
        self.assertIsNone(home['theme'])
        self.assertIsNone(self.api('home', {}, False)['theme'])
        for n, name in enumerate(('ayan', 'calm', 'cute', 'classic', 'violet', 'custom')):
            theme = dict(PRESET, name=name, decor=('soft', 'full', 'none')[n % 3],
                         night=bool(n % 2), accent='#00Af92')
            with patch.object(self.service, 'db', side_effect=AssertionError('should not open books')):
                result = self.api('themeDefault', dict(b=42, n=2, rev=9, theme=theme))
            self.assertEqual(result, {'theme': theme})
            self.assertEqual(json.loads(self.path.read_text('utf-8')), theme)
            self.assertEqual(self.api('home', {}), dict(home, theme=theme))
            self.assertEqual(self.api('home', {}, False)['theme'], theme)
        # A fresh interpreter should pick up the same deployment default.
        code = ("import model,service,engine;engine.HOST=model.agent('codex');"
                "print(model.enc(service.api('home',{})['theme']))")
        saved = subprocess.check_output([sys.executable, '-B', '-c', code], cwd=ROOT, timeout=15)
        self.assertEqual(json.loads(saved), theme)
        for _ in range(2):
            self.assertEqual(self.api('themeDefault', {'theme': None}), {'theme': None})
            self.assertEqual(self.api('home', {}), home)
            self.assertFalse(self.path.exists())

    def test_paired_client_can_read_only(self):
        self.api('themeDefault', {'theme': PRESET})
        original = self.path.read_bytes()
        for theme in (dict(PRESET, name='violet'), None):
            with self.assertRaisesRegex(ValueError, '部署电脑'):
                self.api('themeDefault', {'theme': theme, 'local': True}, False)
            with self.assertRaisesRegex(ValueError, '部署电脑'):
                self.api('themeDefault', {'theme': theme}, False)
        self.assertEqual(self.api('home', {}, False)['theme'], PRESET)
        self.assertEqual(self.path.read_bytes(), original)

    def test_invalid_payloads_cannot_change_setting(self):
        self.api('themeDefault', {'theme': PRESET})
        original = self.path.read_bytes()
        bad = [None, [], {}, {'theme': None, 'css': 'x'}, {'value': PRESET}]
        invalid = [0, False, {}, [], 'null', dict(PRESET, html='<script>')]
        invalid += [{k: v for k, v in PRESET.items() if k != missing} for missing in PRESET]
        for key, options in {
            'name': ('default', 'Calm', 1, [], {}),
            'accent': ('#fff', '#bb6478;', '#bb6478\n', '#01020304', '#ＦＦ０１２３', 42),
            'paper': ('url(foo)', 'var(--paper)', 'red', '#xx0077', None),
            'night': ('false', 'true', 1, 0, None, {}),
            'decor': ('normal', False, []),
        }.items():
            invalid.extend(dict(PRESET, **{key: value}) for value in options)
        bad.extend({'theme': value} for value in invalid)
        for payload in bad:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                self.api('themeDefault', payload)
            self.assertEqual(self.path.read_bytes(), original)

    def test_corrupt_config_falls_back_without_changing_the_file(self):
        for content in (b'{', b'\xff\xfe', b'42', b'null', b'[]', b' ' * 4096,
                        json.dumps(dict(PRESET, css='unsafe')).encode(),
                        json.dumps(dict(PRESET, accent='red')).encode()):
            self.path.write_bytes(content)
            self.assertIsNone(self.api('home', {})['theme'])
            self.assertIsNone(self.api('home', {}, False)['theme'])
            self.assertEqual(self.path.read_bytes(), content)
        self.api('themeDefault', {'theme': PRESET})
        self.assertEqual(self.api('home', {})['theme'], PRESET)

    def test_nonregular_target_is_rejected(self):
        self.path.mkdir()
        self.assertIsNone(self.api('home', {})['theme'])
        for value in (None, PRESET):
            with self.assertRaises(ValueError):
                self.api('themeDefault', {'theme': value})
            self.assertTrue(self.path.is_dir())

    def test_failed_commit_preserves_previous_value(self):
        self.api('themeDefault', {'theme': PRESET})
        with patch.object(self.service.os, 'replace', side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                self.api('themeDefault', {'theme': dict(PRESET, name='cute')})
        self.assertEqual(self.api('home', {})['theme'], PRESET)
        self.assertFalse(list(self.folder.glob('.theme-*.tmp')))

    def test_concurrent_readers_never_observe_partial_writes(self):
        choices = [PRESET, dict(PRESET, night=True, accent='#AAbbFF')]
        self.api('themeDefault', {'theme': PRESET})

        def operation(i):
            if i % 3 == 1:
                return self.api('themeDefault', {'theme': choices[i % 2]})['theme']
            return self.api('home', {}, False)['theme']

        with ThreadPoolExecutor(max_workers=6) as workers:
            for value in workers.map(operation, range(36)):
                self.assertIn(value, choices)
        self.assertFalse(list(self.folder.glob('.theme-*.tmp')))


if __name__ == '__main__':
    unittest.main()

