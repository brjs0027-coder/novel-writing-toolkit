"""Run python -B tests/skill_library_test.py. All roots and documents are fixtures."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import closing
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent / 'work'
sys.path.insert(0, str(ROOT))
import skill_catalog as sc
import skill_library as library


def save_in_process(data, payload):
    # Windows starts a fresh Python process, so also isolate its catalog.
    sc.ROOT, sc.HOME = data.parent / 'app', data.parent / 'home'
    os.environ['XINGJIAN_TOOLKIT'] = str(data.parent / 'toolkit')
    try:
        return library.handle(data, 'skillSave', payload, True)['key']
    except ValueError as exc:
        return str(exc)


class SkillLibraryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=WORK if WORK.exists() else ROOT)
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.data = root / '书库 #1'
        self.enterContext(patch.multiple(sc, ROOT=root / 'app', HOME=root / 'home'))
        self.enterContext(patch.dict(os.environ, XINGJIAN_TOOLKIT=str(root / 'toolkit')))

    def call(self, op, **a):
        return library.handle(self.data, op, a, True)

    def fixture(self, org, slug):
        f = sc.HOME / org / 'skills' / slug / 'SKILL.md'
        f.parent.mkdir(parents=True)
        f.write_text('---\nname: other\ndescription: 外部\n---\n只读正文', 'utf8')
        return f

    def test_no_side_effects_and_local_only(self):
        for op in library.OPS:
            with self.assertRaisesRegex(ValueError, '部署电脑'):
                library.handle(self.data, op, dict(name='new', text='test', enabled=False), False)
        self.assertEqual(list(library.entries(self.data)), [])
        self.assertEqual(library.disabled(self.data), set())
        for op in ('skillRead', 'skillToggle'):
            with self.assertRaisesRegex(ValueError, '找不到'):
                self.call(op, key='写作室/../../private', enabled=False)
        self.assertFalse(self.data.exists())

    def test_import_and_edit(self):
        src = ('\ufeff---\r\nname: scene-en\r\ndescription: >-\r\n  line one\r\n'
               '  line two\r\nhooks: !!python/name:os.system\r\n---\r\n'
               '# Scene\r\n\r\n<script>fake()</script>\r\n---\r\nend\r\n')
        key = self.call('skillSave', text=src)['key']
        self.assertEqual(key, '写作室/scene-en')
        item = self.call('skillRead', key=key)
        self.assertTrue(item['managed'])
        self.assertEqual((item['name'], item['title'], item['description'], item['language']),
                         ('scene', 'Scene', 'line one line two', 'en'))
        self.assertNotIn('hooks', item['text'])
        self.assertTrue(item['text'].endswith('# Scene\n\n<script>fake()</script>\n---\nend\n'))
        self.assertEqual(list(library.entries(self.data)), [('scene-en', item['text'], 'Scene', 'line one line two')])
        for update in ({'name':'renamed'}, {'language':'ja'}, {'version':''}):
            with self.assertRaises(ValueError):
                self.call('skillSave', **{**item, **update})
        desc = 'A: "quoted" # ?\nname: bad'
        self.call('skillSave', **{**item, 'description':desc, 'title':'新标题'})
        changed = self.call('skillRead', key=key)
        self.assertNotEqual(item['version'], changed['version'])
        self.assertEqual(changed['title'], '新标题')
        self.assertEqual(changed['text'].count('\nname: '), 1)
        self.assertEqual(changed['description'], desc.replace('\n',' '))
        with self.assertRaisesRegex(ValueError, '已更改'):
            self.call('skillSave', **item)
        self.assertEqual(self.call('skillRead', key=key), changed)
        self.assertEqual(self.call('skillSave', name='scene', language='ja', text=src,
                                   title='場面', description='描写')['key'], '写作室/scene-ja')
        self.assertEqual(self.call('skillSave', name='scene', language='zh', text='场景')['key'], '写作室/scene-zh')
        for lang, profile in sc.profiles(self.data, [key]).items():
            self.assertEqual(profile['keys'], ['写作室/scene-' + lang])
        with self.assertRaisesRegex(ValueError, '已存在'):
            self.call('skillSave', text=src)
        auto = self.call('skillSave', text="---\ntitle: '作者''s'\nlanguage: ja-JP\n---\n本文")
        self.assertRegex(auto['key'], r'^写作室/[a-z0-9-]+-ja$')
        self.assertEqual(self.call('skillRead', **auto)['title'], "作者's")

    def test_markdown_and_yaml_comments(self):
        plain = '---\n首段正文\n---\n下一段'
        plain_key = self.call('skillSave', text=plain)
        self.assertTrue(self.call('skillRead', **plain_key)['text'].endswith(plain))
        src = ('---\nname: commented # group\nlanguage: "ja" # edition\n'
               'title: "本 #1" # keep hash\ndescription: |- # block\n  #1\n  test\n---\n原文')
        key = self.call('skillSave', text=src)
        self.assertEqual(key, {'key':'写作室/commented-ja'})
        edited = self.call('skillRead', **key)
        self.assertEqual((edited['title'], edited['description']), ('本 #1', '#1 test'))
        self.call('skillSave', **edited)
        self.assertEqual(self.call('skillRead', **key)['text'], edited['text'])

    def test_external_is_read_only_and_family_toggle_persists(self):
        source = self.fixture('.codex', 'local-zh')
        self.fixture('.claude', 'local-en')
        before = source.read_bytes()
        item = self.call('skillRead', key='Codex/local-zh')
        self.assertFalse(item['managed'])
        self.assertNotIn(str(sc.HOME), str(item))
        self.assertEqual(item['text'], source.read_text('utf8'))
        with self.assertRaisesRegex(ValueError, '只能编辑'):
            self.call('skillSave', **{**item, 'text':'overwrite'})
        with self.assertRaisesRegex(ValueError, '其他来源'):
            self.call('skillSave', name='local', language='ja', text='duplicate')
        for enabled in ('false', 0, 1, None, []):
            with self.assertRaises(ValueError):
                self.call('skillToggle', key=item['key'], enabled=enabled)
        for _ in range(2):
            self.assertEqual(self.call('skillToggle', key=item['key'], enabled=False),
                             dict(enabled=False, family='local'))
        self.assertEqual(library.disabled(self.data), {'local'})
        self.assertFalse(any(row['enabled'] for row in sc.catalog(self.data)))
        self.assertFalse(sc.allowed(self.data, [item['key']]))
        for profile in sc.profiles(self.data, [item['key']]).values():
            self.assertEqual(profile['keys'], [])
        with self.assertRaises(ValueError):
            sc.material(self.data, ['Claude/local-en'])
        self.call('skillToggle', key='Claude/local-en', enabled=True)
        self.assertEqual(library.disabled(self.data), set())
        self.assertIn('只读正文', sc.material(self.data, [item['key']])[item['key']])
        self.assertEqual(before, source.read_bytes())
        created = self.call('skillSave', name='studio', language='ja', text='本文')
        self.call('skillToggle', **created, enabled=False)
        self.assertEqual(library.disabled(self.data), {'studio'})
        self.assertTrue(self.call('skillRead', **created)['managed'])

    def test_validation(self):
        for name in ('../escape', 'Bad', '-name', 'bad-', 'x--y', 'x-ja', 'x'*62):
            with self.assertRaisesRegex(ValueError, '技能标识'):
                self.call('skillSave', name=name, text='body')
        for payload in ({'text':''}, {'text':'---\nname: only\n---\n  '}, {'text':'---\nname: broken'},
                        {'text':'x\0x'}, {'text':'\ud800'}, {'text':{}}, {'text':'界'*166667},
                        {'text':'a'*499999}, {'language':'fr'}, {'version':'stale'},
                        {'title':'标'*81}, {'description':'a'*1025}):
            with self.subTest(fields=list(payload)), self.assertRaises(ValueError):
                self.call('skillSave', **{'text':'body', **payload})
        self.assertFalse(self.data.exists())

    def test_concurrent_writers(self):
        payload = dict(name='race', language='zh', text='初稿')
        with ProcessPoolExecutor(max_workers=3) as workers:
            def run(a):
                tasks = [workers.submit(save_in_process, self.data, dict(a, text=str(i))) for i in range(6)]
                return [task.result(timeout=30) for task in tasks]
            key = '写作室/race-zh'
            created = run(payload)
            self.assertEqual(created.count(key), 1, created)
            self.assertEqual(sum('已存在' in result for result in created), 5, created)
            original = self.call('skillRead', key=key)
            edited = run(original)
            self.assertEqual(edited.count(key), 1, edited)
            self.assertEqual(sum('已更改' in result for result in edited), 5, edited)
            self.assertNotEqual(self.call('skillRead', key=key)['version'], original['version'])

    def test_backup_and_restore(self):
        target = self.data / 'backups' / '书库.v1.sqlite'
        expected = target.with_name('书库.v1.skills.sqlite')
        self.assertIsNone(library.backup(self.data, target))
        self.assertFalse(self.data.exists())
        target.parent.mkdir(parents=True)
        target.write_bytes(b'main backup')
        (self.data / 'studio-skill-links.json').write_text('{"grant":"LOCAL_ONLY"}', 'utf-8')
        key = self.call('skillSave', name='voice', language='zh', text='存档正文')
        saved = self.call('skillRead', **key)
        with closing(sqlite3.connect(self.data / 'studio-skills' / 'library.sqlite')) as live:
            # Keep committed changes in a live WAL while the snapshot is taken.
            live.execute('pragma journal_mode=wal')
            self.call('skillToggle', **key, enabled=False)
            self.assertEqual(library.backup(self.data, target), expected)
        self.call('skillToggle', **key, enabled=True)
        self.call('skillSave', **{**saved, 'text':'此后修改'})
        with self.assertRaises(ValueError):
            library.backup(self.data, target)
        self.assertEqual(set(target.parent.iterdir()), {target, expected})
        self.assertEqual(target.read_bytes(), b'main backup')
        self.assertNotIn(b'LOCAL_ONLY', expected.read_bytes())
        restored = self.data.parent / 'restored'
        (restored / 'studio-skills').mkdir(parents=True)
        shutil.copyfile(expected, restored / 'studio-skills' / 'library.sqlite')
        self.assertEqual(library.handle(restored, 'skillRead', key, True), saved)
        self.assertEqual(library.disabled(restored), {'voice'})
        self.assertFalse((restored / 'studio-skill-links.json').exists())

    def test_backup_integrity_failure_leaves_no_partial_file(self):
        self.call('skillSave', text='fixture')
        target = self.data / 'backups' / 'copy.sqlite'
        target.parent.mkdir()
        connect = sqlite3.connect

        class BadCheck(sqlite3.Connection):
            def execute(self, sql, *args):
                if sql.lower() == 'pragma integrity_check':
                    return super().execute("select 'failed'")
                return super().execute(sql, *args)

        with patch.object(sqlite3, 'connect', side_effect=lambda *a, **kw: connect(*a, **kw, factory=BadCheck)):
            with self.assertRaisesRegex(ValueError, '备份校验失败'):
                library.backup(self.data, target)
        self.assertEqual(list(target.parent.iterdir()), [])

    def test_reject_linked_database(self):
        folder = self.data / 'studio-skills'
        folder.mkdir(parents=True)
        other = self.data / 'private'
        other.write_bytes(b'')
        try:
            (folder / 'library.sqlite').hardlink_to(other)
        except OSError:
            self.skipTest('hard links unavailable')
        with self.assertRaisesRegex(ValueError, '技能库不可用'):
            self.call('skillSave', text='do not write')
        self.assertEqual(other.read_bytes(), b'')


if __name__ == '__main__':
    unittest.main(verbosity=2)
