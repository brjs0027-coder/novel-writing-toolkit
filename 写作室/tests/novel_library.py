"""Offline, isolated tests. Never open a live library or traverse a user's folders."""
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
tmp = tempfile.TemporaryDirectory(prefix='author-library-')
base = Path(tmp.name)
os.environ['XINGJIAN_DATA'] = str(base / 'books')
import novel_library as lib
import store


def story(mark):
    return '\n'.join(f'“{mark}，这是第{i+1}封信。”雪停了，树上只见一片没有落下的枫叶。'
                     f'她在廊下站了很久，才小心拆开信封，望着那张空白的纸。' for i in range(20))


def novel(mark):
    return f'第一章 初见\n{story(mark+"上")}\n\n第二章 道别\n{story(mark+"下")}'


def run(op='novelLibrary', **args):
    state = lib.handle(op, args)
    if state['running']:
        lib._scan_thread.join(12)
        assert not lib._scan_thread.is_alive()
        state = lib.handle('novelLibrary', {})
    assert not state['error'], state['error']
    return state


def find(state, title):
    return next(v for v in state['items'] if v['title'] == title)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding='utf-8')
    return path


class TestLocalLibrary(unittest.TestCase):
    def setUp(self):
        self.root = base / self._testMethodName / 'Codex'
        self.root.mkdir(parents=True)
        self.docs = self.root.parent / 'Documents'
        self.mock = patch.object(lib, 'roots', return_value=[(self.root, False), (self.docs, True)])
        self.mock.start()
        # The OS temporary folder is inside hidden AppData on Windows. Trust
        # only the sandbox ancestors, keep all guards for entries inside it.
        safe = lib._safe
        self.ancestors = patch.object(lib, '_safe', new=lambda p, d:
                                     True if d and p in base.parents else safe(p, d))
        self.ancestors.start()
        self.db = patch.object(store, 'DB', self.root.parent / 'sandbox.sqlite')
        self.db.start()
        self.out = patch.object(lib, 'OUT', self.root.parent / 'books' / '作品目录')
        self.out.start()
        lib.OUT.parent.mkdir()
        store.init()
        lib.start()

    def tearDown(self):
        lib.stop()
        self.out.stop()
        self.db.stop()
        self.ancestors.stop()
        self.mock.stop()

    def test_guard_and_parse(self):
        for op in lib.OPS:
            with self.assertRaises(ValueError):
                lib.handle(op, {}, False)
        with self.assertRaises(ValueError):
            run('novelAuto', enabled=1)
        with self.assertRaises(ValueError):
            run('novelImport', id='../nope')
        with self.assertRaises(ValueError):
            run('novelSync', b='1')
        self.assertFalse(run()['auto'])
        for folder in ('.codex', 'Sessions', 'node_modules', '配置', '译稿', 'translations', 'skills',
                       '测试', '样例', 'cache', 'secrets', 'backup', 'AppData', '历史会话'):
            write(self.root / folder / '《应跳过》.txt', novel('请忽略'))
        write(self.docs / '其他个人资料' / '《不查》.txt', novel('不查'))
        write(self.root / '《口令》.txt', 'API_KEY = "nothing"\n'+novel('口令'))
        write(self.root / '《提纲》.md', novel('提纲'))
        write(self.root / '《目录》.txt', '第一章 一\n第二章 二\n第三章 三')
        write(self.root / '《普通说明》.txt', '不要读到'+novel('例'))
        write(self.root / '合同.txt', novel('无关内容'))
        write(self.root / '《小说》.docx', '损坏的压缩包'*60)
        write(self.root / '《前言》.md', '卷首内容\n'+novel('前言'))
        write(self.root / '《缺章》.txt', novel('跳章').replace('第二章', '第四章'))
        write(self.docs / 'Claude' / '《小岛》.md', '# '+novel('小岛').replace('第二章', '# 第二章'))
        write(self.root / '《单章》.txt', story('单章'))
        st = run('novelScan')
        self.assertEqual({v['title']: v['status'] for v in st['items']},
                         {'小岛': 'ready', '单章': 'review', '缺章': 'review', '前言': 'review'})
        self.assertEqual(find(st, '小岛')['origin'], 'Claude')
        self.assertFalse(lib.OUT.exists())
        self.assertNotIn('枫叶', str(st))
        with store.db() as c:
            self.assertEqual(0, c.execute('select count(*) from books').fetchone()[0])
        id_ = find(st, '前言')['id']
        st = run('novelImport', id=id_)
        with store.db() as c:
            self.assertEqual(store.chapter(c, find(st, '前言')['book'], 1)['body'], '卷首内容')

    def test_auto_dedupe_and_undo(self):
        source = write(self.root / '《来信》.txt', novel('去信'))
        write(self.root / '《另一份》.txt', novel('去信'))
        write(self.root / '《旧书》.txt', novel('旧书'))
        with store.db(True) as c:
            old = store.create(c, '已在书架')
            store.add(c, old, '原章', story('旧书上'))
            store.add(c, old, '原二', story('旧书下'))
        st = run('novelAuto', enabled=True)
        self.assertEqual(['duplicate','duplicate','imported'], sorted(v['status'] for v in st['items']))
        item = next(v for v in st['items'] if v['status'] == 'imported')
        self.assertTrue(item['canUndo'])
        exported = list(Path(item['folder']).glob('*.txt'))
        self.assertEqual(2, len(exported))
        self.assertTrue(all('枫叶' in f.read_text('utf-8-sig') for f in exported))
        self.assertTrue(run('novelScan')['auto'])
        with store.db() as c:
            self.assertEqual(2, c.execute('select count(*) from books').fetchone()[0])
            self.assertTrue(store.lookup(c, item['book'], '去信上'))
        st = run('novelUndo', id=item['id'])
        self.assertEqual('excluded', find(st, item['title'])['status'])
        run('novelScan')
        with store.db() as c:
            self.assertEqual([old], [r[0] for r in c.execute('select id from books')])
            self.assertEqual('已在书架', store.book(c, old)['title'])
            self.assertFalse(store.lookup(c, item['book'], '去信上'))
        self.assertEqual(novel('去信'), source.read_text('utf-8'))
        self.assertTrue(all(p.exists() for p in exported))
        st = run('novelRestore', id=item['id'])
        self.assertEqual('ready', find(st, item['title'])['status'])
        run('novelAuto', enabled=False)
        lib.stop()
        lib.start()
        self.assertFalse(run()['auto'])

    def test_source_edit_exclusion_and_safe_mirror(self):
        path = write(self.root / '《独木舟》.md', story('原版'))
        item = run('novelScan')['items'][0]
        key = item['id']
        self.assertEqual(run('novelExclude', id=key)['items'][0]['status'], 'excluded')
        self.assertEqual(run('novelScan')['items'][0]['status'], 'excluded')
        run('novelRestore', id=key)
        write(path, story('改版'))
        with self.assertRaises(ValueError):
            run('novelImport', id=key)
        run('novelScan')
        item = run('novelImport', id=key)['items'][0]
        b, folder = item['book'], Path(item['folder'])
        file = next(folder.glob('*.txt'))
        write(file, '本地手工修改，不可覆盖')
        write(path, story('新版'))
        self.assertTrue(run('novelScan')['items'][0]['sourceChanged'])
        with store.db(True) as c:
            store.save(c, b, 1, 0, '手工改写', story('最新'), [])
            store.add(c, b, '第二章', story('后续'))
        lib._sync(b)
        self.assertEqual('本地手工修改，不可覆盖', file.read_text('utf-8'))
        self.assertEqual(story('新版'), path.read_text('utf-8'))
        self.assertEqual(len(list(folder.glob('*.txt'))), 3)
        updated = run('novelSync', b=b)['items'][0]
        self.assertTrue(updated['changed'])
        self.assertFalse(updated['canUndo'])
        self.assertEqual(len(list(folder.glob('*.txt'))), 3)
        with self.assertRaises(ValueError):
            run('novelUndo', id=key)
        with store.db() as c:
            self.assertEqual(story('最新'), store.chapter(c, b, 1)['body'])


    def test_auto_comparison_with_edits_from_bound_host(self):
        import mix
        with store.db(True) as c:
            b=store.create(c,'折枝记')
            copy=store.create(c,'折枝记')
            for ref in (b,copy):store.add(c,ref,'旧日','他摇头。\n她没有再劝。')
            a=dict(b=b,n=1,rev=store.book(c,b)['rev'],chapterRev=0)
        run('novelSync',b=b)
        run('novelSync',b=copy)
        with store.db() as c:
            item=next(x for x in lib._get(c)['items'].values() if x['book']==b)
            file=Path(item['folder'])/item['exports']['1']['name']
            assert not mix.handle(c,'mixFile',a,True)
        raw=file.read_bytes()
        alt=file.with_suffix('.ai.txt')
        original='他摇头。\n她没有再劝。'
        changed='他放下杯子。\n她没再劝。'
        final='他放下杯子。\n她没有再劝。'
        write(alt,changed)
        with store.db(True) as c:
            assert not mix.handle(c,'mixFile',{**a,'b':copy},True)
            proposal=mix.handle(c,'mixFile',a,True)
            assert proposal['proposal']==changed
            args=dict(**a,id=proposal['id'],generation=0,body=final,notes=[],choices=[[0,'right','']])
            assert mix.handle(c,'mixSave',args,False)==1
            self.assertRaises(ValueError,mix.handle,c,'mixSave',args,True)
            restored=mix.handle(c,'mixFile',a,True)
            assert restored['draft']['body']==final
            assert store.chapter(c,b,1)['body']==original
        write(alt,'又出了一版')
        with store.db(True) as c:
            self.assertRaises(ValueError,mix.handle,c,'mixAccept',dict(args,generation=1),True)
            assert store.chapter(c,b,1)['body']==original
        write(alt,changed)
        with store.db(True) as c:
            assert mix.handle(c,'mixAccept',dict(args,generation=1),True)
            assert store.chapter(c,b,1)['body']==final and store.chapter(c,copy,1)['body']==original
            assert mix.reference(c,b,1)['body']==original
        assert file.read_bytes()==raw and alt.read_text('utf8')==changed
        run('novelSync',b=b)
        with store.db() as c:
            ref=store.chapter(c,b,1)
            info=next(x for x in lib._get(c)['items'].values() if x['book']==b)
            new=Path(info['folder'])/info['exports']['1']['name']
            assert file!=new and not lib.matched_revision(c,ref)
            write(new,'旧日\n\n缺一盏茶。\n')
            assert lib.matched_revision(c,ref)['body']=='缺一盏茶。'
            write(new,'其他标题\n\n不能取错。\n')
            assert not lib.matched_revision(c,ref)

    def test_managed_and_protected(self):
        with store.db(True) as c:
            b = store.create(c, '../|*?CON<>')
            store.add(c, b, '../章', story('故园'))
        item = run('novelSync', b=b)['items'][0]
        self.assertEqual(lib.OUT, Path(item['folder']).parent)
        self.assertTrue(item['managed'])
        with self.assertRaises(ValueError):
            run('novelUndo', id=item['id'])
        write(self.root / '《另一封信》.txt', novel('远行'))
        new = find(run('novelAuto', enabled=True), '另一封信')
        with store.db(True) as c:
            store.create(c, '续集', cfg={'prequel': new['book']})
        with self.assertRaises(ValueError):
            run('novelUndo', id=new['id'])
        self.assertFalse(find(run(), '另一封信')['canUndo'])

    def test_group_docx_and_restart(self):
        for n in (2,1):
            write(self.root / '《清晓》' / f'第{n}章 花信.txt', story(str(n)))
        docx = self.root / '《远山》.docx'
        with zipfile.ZipFile(docx, 'w') as z:
            body = ''.join(f'<w:p><w:r><w:t>{line}</w:t></w:r></w:p>' for line in novel('远山').splitlines())
            z.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'+body+'</w:document>')
        st = run('novelAuto', enabled=True)
        self.assertEqual(['imported']*2, [v['status'] for v in st['items']])
        with store.db() as c:
            self.assertEqual(store.chapter(c, find(st, '清晓')['book'], 1)['body'], story('1'))
        lib.stop()
        write(self.root / '《启程》.txt', novel('启程'))
        lib.start()
        self.assertEqual(find(run(), '启程')['status'], 'imported')

    def test_chapter_groups_and_revalidation(self):
        paths = [write(self.root / '作品甲' / f'第0{n}章 稿件.txt', story(str(n))) for n in (3, 1, 2)]
        hidden = write(self.root / '.codex' / 'private.txt', novel('受保护'))
        key = find(run('novelScan'), '作品甲')['id']
        item = find(run('novelAuto', enabled=True), '作品甲')
        self.assertEqual(('review', 3), (item['status'], item['chapters']))
        self.assertEqual(0, item['book'])
        paths[0].unlink()
        try:
            os.link(hidden, paths[0])
        except OSError:
            pass
        with self.assertRaises(ValueError):
            run('novelImport', id=key)
        remaining = find(run('novelScan'), '作品甲')
        self.assertEqual(('review', 2), (remaining['status'], remaining['chapters']))
        paths[1].unlink()
        self.assertEqual('missing', find(run('novelScan'), '作品甲')['status'])
        self.assertEqual(novel('受保护'), hidden.read_text('utf-8'))
        self.assertFalse(lib.OUT.exists())

    def test_modified_copy_never_removed(self):
        write(self.root / '《保留》.md', novel('守望'))
        item = run('novelAuto', enabled=True)['items'][0]
        with store.db(True) as c:
            # An external editor might forget to increment the book revision.
            c.execute('update chapters set notes=? where b=?', ('[{"quote":"雪","note":"改为雨"}]', item['book']))
        with self.assertRaises(ValueError):
            run('novelUndo', id=item['id'])
        with store.db() as c:
            self.assertEqual('改为雨', store.chapter(c, item['book'], 1)['notes'][0]['note'])

    def test_auto_collision_and_disabled_restart(self):
        write(self.root / '《交集》.md', novel('A稿'))
        write(self.root / '《交集》.txt', novel('B稿'))
        st = run('novelAuto', enabled=True)
        self.assertEqual(['review', 'review'], [v['status'] for v in st['items']])
        run('novelAuto', enabled=False)
        lib.stop()
        with patch.object(lib, 'discover', side_effect=AssertionError('must stay off')) as discover:
            lib.start()
            self.assertFalse(run()['auto'])
            discover.assert_not_called()


if __name__ == '__main__':
    try:
        unittest.main(verbosity=2)
    finally:
        lib.stop()
        tmp.cleanup()
