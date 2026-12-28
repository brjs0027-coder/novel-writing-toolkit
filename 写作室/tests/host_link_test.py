"""Run with python -B tests/host_link_test.py. No clients, workers or accounts needed."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
HOSTS = {'codex': '.codex/skills', 'claude': '.claude/skills',
         'antigravity': '.gemini/config/skills'}
PROSE = 'web-novel-prose-craft'
STYLE = 'author-style-skill-extractor'
PROSE_KEY = 'Codex/' + PROSE
STYLE_KEY = 'Codex/' + STYLE


def files(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}


class LinkTests(unittest.TestCase):
    def setUp(self):
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.data, self.home = tmp / 'data', tmp / 'home'
        self.enterContext(patch.dict(os.environ, XINGJIAN_DATA=str(self.data),
                                     XINGJIAN_TOOLKIT=str(tmp / 'toolkit'),
                                     USERPROFILE=str(self.home), HOME=str(self.home)))
        # Reimport modules with their data and home paths bound to this fixture.
        self.enterContext(patch.object(sys, 'path', [str(ROOT), *sys.path]))
        self.enterContext(patch.dict(sys.modules))
        for name in ('model', 'store', 'skill_catalog', 'skill_library', 'service',
                     'host_link', 'engine', 'editor', 'translator', 'novel_library',
                     'deployment', 'agy_events'):
            sys.modules.pop(name, None)
        import model
        model.ROOT = tmp / 'app'
        model.agent = lambda: dict(host='codex', actor='GPT', model='', exe=None, label='Codex')
        model.run = lambda *args, **kwargs: self.fail('unexpected model request')
        import skill_catalog as sc
        sc.HOME, sc.ROOT = self.home, model.ROOT
        import store, service, host_link
        self.assertEqual(store.DB.parent, self.data)
        self.assertEqual(service.DATA, self.data)
        self.api, self.link = service.api, host_link
        store.init()
        self.roots = {h: self.home / rel for h, rel in HOSTS.items()}
        for client, root in self.roots.items():
            self.assertEqual(host_link._root(client), root)
            for name in (PROSE, STYLE, 'unrelated-tool'):
                self.seed(client, name)
            (root / STYLE / 'notes.txt').write_bytes(b'keep this attachment')
        self.originals = files(self.home)
        self.custom = self.api('skillSave', dict(name='river', language='zh', title='河流',
                              text='---\nhooks: never-copy\n---\n沿河向下。'))['key']
        self.book = self.api('new', dict(title='河岸'))
        self.other = self.api('new', dict(title='山城'))
        self.save(self.book, [PROSE_KEY, self.custom])
        self.save(self.other, ['Claude/' + STYLE])
        self.assertEqual(self.originals, files(self.home))

    def seed(self, client, name):
        p = self.roots[client] / name / 'SKILL.md'
        p.parent.mkdir(parents=True)
        p.write_bytes(f'---\nname: {name}\ndescription: test\n---\n原稿 {client}'.encode())
        return p

    def save(self, book, skills, local=True):
        obj = self.api('open', {'b': book}, local)['book']
        return self.api('config', dict(b=book, title=obj['title'], seed=obj['seed'],
                        cfg=dict(obj['cfg'], skills=skills), rev=obj['rev'], language='zh'), local)

    def request(self, client='codex', book=None):
        return dict(b=book or self.book, client=client, language='zh')

    def apply(self, client='codex', book=None):
        req = self.request(client, book)
        state = self.api('skillLinkPlan', req)
        return self.api('skillLinkApply', dict(req, token=state['token'], confirm=True))

    def status(self):
        return {item['host']: item for item in self.api('skillLinks', {})}

    def mirrors(self, client='codex'):
        return list(self.roots[client].glob('wr-link-*/SKILL.md'))

    def test_preview_permissions_consent_and_stale_plan(self):
        req = self.request()
        state = self.api('skillLinkPlan', req)
        self.assertEqual(state['keep'], [PROSE])
        self.assertEqual(state['pause'], [STYLE])
        self.assertEqual(state['mirrors'], [self.custom])
        self.assertEqual(state['changes'], 2)
        self.assertEqual(self.status(), {})
        self.assertFalse(self.link._state(self.data).exists())
        self.assertEqual(self.originals, files(self.home))
        approval = dict(req, token=state['token'], confirm=True)
        for op, payload in [('skillLinks', {}), ('skillLinkPlan', req),
                            ('skillLinkApply', approval), ('skillLinkRestore', dict(client='codex', book=self.book)),
                            ('skillToggle', dict(key=PROSE_KEY, enabled=False)),
                            ('skillSave', dict(name='fake', text='无权保存'))]:
            with self.subTest(op=op), self.assertRaisesRegex(ValueError, '电脑'):
                self.api(op, payload, False)
        for bad in (dict(req, token=state['token']), dict(approval, confirm=1),
                    dict(approval, confirm=False), dict(approval, token='stale'),
                    dict(approval, client='claude'), dict(approval, b=self.other)):
            with self.assertRaises(ValueError):
                self.api('skillLinkApply', bad)
        self.assertEqual(self.originals, files(self.home))
        p = self.roots['codex'] / PROSE / 'SKILL.md'
        p.write_bytes(p.read_bytes() + b' external edit')
        before = files(self.home)
        with self.assertRaises(ValueError):
            self.api('skillLinkApply', approval)
        self.assertEqual(before, files(self.home))
        self.assertEqual(self.status(), {})

    def test_switch_profiles_across_three_hosts_and_restore(self):
        self.apply()
        codex = self.roots['codex']
        self.assertTrue((codex / STYLE / self.link.PAUSED).exists())
        self.assertFalse((codex / STYLE / 'SKILL.md').exists())
        self.assertTrue((codex / PROSE / 'SKILL.md').exists())
        self.assertIn(STYLE_KEY, {row['key'] for row in self.api('skillCatalog', {})})
        self.assertFalse(any('wr-link-' in row['key'] for row in self.api('skillCatalog', {})))
        mirror, = self.mirrors()
        self.assertIn('沿河向下。', mirror.read_text('utf8'))
        self.assertNotIn('never-copy', mirror.read_text('utf8'))
        self.apply('claude', self.other)
        self.apply('antigravity')
        self.assertEqual(len(self.mirrors('antigravity')), 2)
        self.assertEqual(set(self.status()), set(HOSTS))
        claude_before = files(self.roots['claude'])
        self.save(self.book, [STYLE_KEY])
        self.assertFalse(self.mirrors())
        self.assertTrue((codex / STYLE / 'SKILL.md').exists())
        self.assertFalse((codex / PROSE / 'SKILL.md').exists())
        self.assertEqual(len(self.mirrors('antigravity')), 1)
        self.assertEqual(claude_before, files(self.roots['claude']))
        self.assertFalse(any(row['problem'] for row in self.status().values()))
        with self.assertRaises(ValueError):
            self.api('skillLinkRestore', dict(client='codex', book=self.other))
        for client, book in [('codex', self.book), ('antigravity', self.book), ('claude', self.other)]:
            self.assertTrue(self.api('skillLinkRestore', dict(client=client, book=book))['restored'])
            self.assertNotIn(client, self.status())
        self.save(self.book, [])
        self.assertEqual(self.originals, files(self.home))

    def test_deployment_language_only_updates_requested_host(self):
        import store
        self.api('skillSave',dict(name='river',language='en',title='River',text='Cross the river.'))
        self.apply()
        self.apply('claude')
        prev=files(self.roots['claude'])
        with store.db(True) as c:
            self.assertFalse(self.link.update(c,self.data,lang='en',host='codex'))
        self.assertEqual(self.status()['codex']['lang'],'en')
        self.assertEqual(self.status()['claude']['lang'],'zh')
        self.assertEqual(files(self.roots['claude']),prev)
        self.assertTrue(any('Cross the river.' in p.read_text('utf8') for p in self.mirrors()))
        self.assertEqual(self.status()['codex']['synced'],1)
        with store.db(True) as c:self.link.update(c,self.data,lang='ja',host='ollama')
        self.assertEqual(self.status()['codex']['lang'],'en')

    def test_global_switch_and_edit_refresh_linked_content(self):
        self.apply()
        self.apply('antigravity')
        self.api('skillToggle', dict(key=self.custom, enabled=False))
        self.assertFalse(self.mirrors())
        self.assertEqual(len(self.mirrors('antigravity')), 1)
        self.assertIn(self.custom, self.api('skillProfiles', dict(b=self.book))['zh']['blocked'])
        self.api('skillToggle', dict(key=self.custom, enabled=True))
        self.assertEqual(len(self.mirrors('antigravity')), 2)
        entry = self.api('skillRead', dict(key=self.custom))
        self.api('skillSave', dict(key=self.custom, version=entry['version'], text='改为逆流而上。'))
        for client in ('codex', 'antigravity'):
            contents = ''.join(p.read_text('utf8') for p in self.mirrors(client))
            self.assertIn('改为逆流而上。', contents)
            self.assertNotIn('沿河向下。', contents)
        active = self.roots['codex'] / PROSE / 'SKILL.md'
        self.api('skillToggle', dict(key='Claude/' + PROSE, enabled=False))
        self.assertFalse(active.exists())
        self.assertTrue((self.roots['claude'] / PROSE / 'SKILL.md').exists())
        self.api('skillToggle', dict(key=PROSE_KEY, enabled=True))
        self.assertTrue(active.exists())

    def test_paired_saves_follow_only_the_book_approved_on_the_pc(self):
        self.save(self.book, [STYLE_KEY], local=False)
        self.assertEqual(files(self.home), self.originals)
        self.apply()
        before = files(self.home)
        self.save(self.other, [PROSE_KEY], local=False)
        self.assertEqual(before, files(self.home))
        with self.assertRaisesRegex(ValueError, '电脑'):
            self.api('skillLinkRestore', dict(client='codex', book=self.book), False)
        self.save(self.book, [PROSE_KEY, self.custom], local=False)
        self.assertTrue((self.roots['codex'] / PROSE / 'SKILL.md').exists())
        self.assertTrue((self.roots['codex'] / STYLE / self.link.PAUSED).exists())
        self.assertEqual(len(self.mirrors()), 1)
        self.assertEqual(self.status()['codex']['book'], self.book)
        self.api('skillLinkRestore', dict(client='codex', book=self.book))
        self.save(self.book, [], local=False)
        self.assertEqual(self.originals, files(self.home))

    def test_only_matching_language_editions_are_mirrored(self):
        english = self.api('skillSave', dict(name='river', language='en', text='Downstream.'))['key']
        req = dict(self.request(), language='en')
        state = self.api('skillLinkPlan', req)
        self.assertEqual(state['disabled'], [PROSE_KEY])
        self.assertEqual(state['mirrors'], [english])
        self.api('skillLinkApply', dict(req, token=state['token'], confirm=True))
        mirror, = self.mirrors()
        self.assertIn('Downstream.', mirror.read_text('utf8'))
        self.assertNotIn('沿河向下。', mirror.read_text('utf8'))
        self.assertEqual(self.status()['codex']['lang'], 'en')
        self.assertEqual(self.status()['codex']['paused'], 2)

    def test_non_writing_manifests_and_foreign_paused_files_are_out_of_scope(self):
        key = 'Codex/unrelated-tool'
        self.save(self.book, [key])
        req = self.request()
        state = self.api('skillLinkPlan', req)
        self.assertEqual(state['skip'], [key])
        self.assertNotIn('unrelated-tool', state['pause'])
        original = self.roots['codex'] / STYLE / 'SKILL.md'
        original.rename(original.with_name(self.link.PAUSED))
        before = files(self.home)
        with self.assertRaises(ValueError):
            self.api('skillLinkPlan', req)
        self.assertEqual(before, files(self.home))

    def test_new_files_and_changed_originals_are_not_overwritten(self):
        self.apply()
        new = self.seed('codex', 'novel-market-topic-scout')
        self.save(self.book, [STYLE_KEY])
        self.assertTrue(new.exists())
        active = self.roots['codex'] / STYLE / 'SKILL.md'
        active.write_bytes(b'edited outside')
        before = files(self.home)
        self.save(self.book, [PROSE_KEY])
        self.assertEqual(files(self.home), before)
        self.assertTrue(self.status()['codex']['problem'])
        self.assertEqual(self.api('open', dict(b=self.book))['book']['cfg']['skills'], [PROSE_KEY])
        self.api('skillLinkRestore', dict(client='codex', book=self.book))
        self.assertEqual(active.read_bytes(), b'edited outside')
        self.assertTrue(new.exists())

    def test_changed_managed_copy_cannot_be_deleted(self):
        self.apply()
        mirror, = self.mirrors()
        mirror.write_bytes(mirror.read_bytes() + b'edited outside')
        before = files(self.home)
        self.save(self.book, [])
        self.assertTrue(self.status()['codex']['problem'])
        with self.assertRaises(ValueError):
            self.api('skillLinkRestore', dict(client='codex', book=self.book))
        self.assertEqual(before, files(self.home))

    def test_missing_source_keeps_existing_mirrors(self):
        self.apply('antigravity')
        before = files(self.roots['antigravity'])
        (self.roots['codex'] / PROSE / 'SKILL.md').unlink()
        result = self.api('skillSave', dict(name='other', language='zh', text='不相干的修改'))
        self.assertIn('反重力', result['linkIssues'])
        self.assertEqual(files(self.roots['antigravity']), before)
        self.assertTrue(self.status()['antigravity']['problem'])

    def test_deleted_copy_does_not_block_restoring_originals(self):
        self.apply()
        self.mirrors()[0].unlink()
        self.api('skillLinkRestore', dict(client='codex', book=self.book))
        self.assertEqual(files(self.home), self.originals)

    def test_no_dynamic_context_copied_to_claude(self):
        key = self.api('skillSave', dict(name='placeholder', language='zh', text='!\x60placeholder\x60'))['key']
        self.save(self.book, [key])
        self.assertEqual(self.apply('claude')['skip'], [key])
        self.assertFalse(self.mirrors('claude'))

    def test_failure_to_record_link_rolls_back_all_file_changes(self):
        with patch.object(self.link, '_persist', side_effect=OSError('disk full')):
            with self.assertRaises(ValueError):
                self.apply()
        self.assertEqual(self.originals, files(self.home))
        self.assertEqual(self.status(), {})
        self.assertFalse(list(self.home.rglob('wr-link-*')))
        self.apply()
        before = files(self.home)
        with patch.object(self.link, '_persist', side_effect=OSError('disk full')):
            with self.assertRaises(ValueError):
                self.api('skillLinkRestore', dict(client='codex', book=self.book))
        self.assertEqual(before, files(self.home))
        self.assertFalse(self.status()['codex']['problem'])

    def test_failed_fsync_leaves_no_staging_files_or_new_folders_and_can_retry(self):
        # Simulate a new install whose native directories have not yet been created.
        host = self.home / '.claude'
        host.rename(self.home / 'previous-install')
        before = files(self.home)
        self.save(self.book, [self.custom])
        for stage in ('manifest', 'record'):
            failures = [OSError('disk full')]
            if stage == 'record':
                failures.insert(0, None)
            with self.subTest(stage=stage):
                with patch.object(self.link.os, 'fsync', side_effect=failures) as fsync:
                    with self.assertRaisesRegex(ValueError, '同步失败'):
                        self.apply('claude')
                    self.assertEqual(fsync.call_count, len(failures))
                self.assertEqual(files(self.home), before)
                self.assertFalse(host.exists())
                self.assertFalse(list(self.data.glob('.links-*')))
                self.assertEqual(self.status(), {})
        self.apply('claude')
        self.assertEqual(len(self.mirrors('claude')), 1)
        self.assertFalse(self.status()['claude']['problem'])

    def test_failed_link_preserves_an_existing_empty_destination_folder(self):
        self.apply()
        mirror, = self.mirrors()
        self.api('skillLinkRestore', dict(client='codex', book=self.book))
        mirror.parent.mkdir(exist_ok=True)
        with patch.object(self.link, '_persist', side_effect=OSError('disk full')):
            with self.assertRaisesRegex(ValueError, '同步失败'):
                self.apply()
        self.assertTrue(mirror.parent.is_dir())
        self.assertFalse(list(mirror.parent.iterdir()))
        self.assertEqual(self.originals, files(self.home))


if __name__ == '__main__':
    unittest.main(verbosity=2)
