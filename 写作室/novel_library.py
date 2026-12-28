"""Local-only discovery of explicit novel exports. No chat, network or model API.

The scanner records paths + fingerprints, never manuscript bodies, in its catalog.
Import, book ownership and rollback are transactionally recorded in the library.
The output mirror is append-only, one file per changed chapter.
"""
import hashlib
import json
import os
import re
import stat
import threading
import time
import zipfile
from collections import deque
from pathlib import Path
from xml.etree import ElementTree

import store as db
from model import DATA, ROOT

OPS = frozenset(('novelLibrary', 'novelScan', 'novelImport', 'novelExclude',
                 'novelRestore', 'novelUndo', 'novelSync', 'novelAuto'))
OUT = DATA / '作品目录'
MAX_FILE, MAX_BYTES = 8 << 20, 48 << 20
MAX_ENTRIES, MAX_RESULTS = 75000, 180
_AI = re.compile(r'codex|claude|antigravity|反重力|gemini|chatgpt', re.I)
_FICTION = re.compile(r'《[^》]{1,80}》|小说|短篇|长篇|正文|书稿|连载|novel|fiction|manuscript', re.I)
_SKIP = re.compile(
    r'^(?:appdata|program files.*|programdata|windows|system32|dist|data|work|lib|bin|src|venv|'
    r'node_modules|__pycache__|logs?|build|target|packages?|artifacts?|resources?|assets?|'
    r'docs?|downloads?|temp|tmp|vendor|backups?|profiles?|releases?|links?|\.?.*cache.*)$|'
    r'test|example|sample|demo|fixture|mock|session|transcript|history|config|credential|secret|'
    r'password|token|api[_-]?key|private|cookie|chatlog|prompt|plugin|skills?|readme|agent(s)?\.md|'
    r'translat|subtitle|bilingual|\.env|授权|密钥|秘钥|密码|隐私|私密|私有|对话|聊天|会话|配置|'
    r'测试|示例|样例|样章|素材|说明|提示词|备份|翻译|译本|译文|译稿|中英|双语|字幕|对照|'
    r'提纲|大纲|章纲|评审|评语|批注|批改|校对报告|设定集|世界观|人物卡|梗概|写作室|星笺', re.I)
_HEADER = re.compile(r'^(?:#{1,6}[ \t]*)?(第[ 　]*([0-9〇零一二三四五六七八九十百千万两]+)'
                     r'[ 　]*[章回](?:[ \t　:：、.．_\-—]+.{0,85}|[^\s，。？！；、]{1,26})?)$')
_NUMBER = re.compile(r'第\s*([0-9〇零一二三四五六七八九十百千万两]+)\s*[章回]')
_BAD_TEXT = re.compile(
    r'(?im)^[ \t　]*(?:\x60{3}|~~~|<\?xml|<!doctype|<script|import [a-z_.]+|from \w+ import|'
    r'[\w.-]+\s*=\s*["[{]|(?:system|developer|assistant|user|角色设定|提示词|系统指令|本章目标|'
    r'剧情梗概|本章梗概|用户|助手|任务描述|创作要求)\s*[:：]|[-*] +\S+.{0,12}[:：])|'
    r'-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-[A-Za-z0-9_-]{22,}|(?:api[_-]?key|password)\s*[:=]')
_TITLE = re.compile(r'《([^《》\n]{1,75})》')
_control = threading.Lock()
_output_lock = threading.Lock()
_stop = threading.Event()
_scan_thread = _sync_thread = None


def _sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _number(s):
    if s.isascii() and s.isdigit():
        return int(s[:7])
    digits = dict(zip('零一二三四五六七八九〇两', (*range(10), 0, 2)))
    units = {'十': 10, '百': 100, '千': 1000, '万': 10000}
    total = n = 0
    for ch in s:
        if ch in units:
            total += (n or 1) * units[ch]
            n = 0
        else:
            n = n * 10 + digits.get(ch, 0)
    return total + n


def roots():
    """(absolute local folder, restrict descent to fiction/AI projects)."""
    home = Path.home()
    docs = [home / x for x in ('Documents', 'Desktop', '文档', '桌面')]
    for path in docs:
        yield path, True
    for base in (home, Path('D:/') if os.name == 'nt' else home):
        for name in ('Codex', 'Claude', 'Claude Code', 'Antigravity', '反重力'):
            yield base / name, False


def _safe(path, directory):
    # Windows hidden, system, junction/reparse, offline and cloud recall placeholders.
    try:
        s = path.lstat()
        if getattr(s, 'st_file_attributes', 0) & (2 | 4 | 1024 | 4096 | 0x40000 | 0x400000):
            return False
        return stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode) and s.st_nlink == 1
    except OSError:
        return False


def _local_disk(path):
    if not path.is_absolute() or str(path).startswith(('\\\\', '//')):
        return False
    if os.name == 'nt':
        import ctypes
        return ctypes.windll.kernel32.GetDriveTypeW(str(path.anchor)) == 3
    return True


def _allowed_roots():
    blocked = {ROOT, DATA}
    if ROOT.parent.name == 'gpt-claude-ui-ai-claude-gpt':
        blocked.add(ROOT.parent)
    seen = set()
    for root, narrow in roots():
        if root in seen or not _local_disk(root):
            continue
        if root in blocked or blocked.intersection(root.parents):
            continue
        if not all(_safe(x, True) for x in (root, *root.parents[:-1])):
            continue
        seen.add(root)
        yield root, narrow, blocked


def _candidate_name(path):
    return (path.suffix.lower() in ('.txt', '.md', '.docx')
            and not path.name.startswith(('.', '~', '_', '$'))
            and not _SKIP.search(path.name)
            and (_FICTION.search(path.stem) or _NUMBER.search(path.stem)
                 or _FICTION.search(path.parent.name)))


def _allowed_file(path):
    """Revalidate before import. Requests contain only a catalog ID, never paths."""
    if '..' in path.parts or not _candidate_name(path):
        return False
    for root, narrow, blocked in _allowed_roots():
        if root not in path.parents:
            continue
        parts = path.relative_to(root).parts
        if len(parts) > 7 or (narrow and len(parts) > 1 and not (
                _AI.search(parts[0]) or _FICTION.search(parts[0]))):
            continue
        parent = root
        for name in parts[:-1]:
            parent = parent / name
            if (name.startswith(('.', '~', '_', '$')) or _SKIP.search(name)
                    or parent in blocked or not _safe(parent, True)):
                break
        else:
            return _safe(path, False)
    return False


def _files(budget):
    queue = deque((root, 0, narrow, blocked) for root, narrow, blocked in _allowed_roots())
    seen = set()
    while queue and not _stop.is_set():
        folder, depth, narrow, blocked = queue.popleft()
        if folder in seen or not _safe(folder, True):
            continue
        seen.add(folder)
        try:
            with os.scandir(folder) as entries:
                for ent in entries:
                    budget['entries'] += 1
                    if budget['entries'] > MAX_ENTRIES or time.monotonic() > budget['until']:
                        budget['limited'] = True
                        return
                    is_dir = ent.is_dir(follow_symlinks=False)
                    if not is_dir and not ent.name.lower().endswith(('.txt', '.md', '.docx')):
                        continue
                    if ent.name.startswith(('.', '~', '_', '$')) or _SKIP.search(ent.name):
                        continue
                    path = Path(ent.path)
                    if path in blocked:
                        continue
                    if is_dir:
                        if depth < 6 and (not narrow or _AI.search(ent.name) or _FICTION.search(ent.name)):
                            queue.append((path, depth + 1, False, blocked))
                    elif _candidate_name(path) and _safe(path, False):
                        yield path
        except OSError:
            continue


def _text(path, budget):
    size = path.stat().st_size
    if not 260 <= size <= MAX_FILE:
        raise ValueError('文件大小超出自动发现范围')
    if path.suffix.lower() == '.docx':
        with zipfile.ZipFile(path) as doc:
            part = doc.getinfo('word/document.xml')
            if part.file_size > MAX_FILE or part.flag_bits & 1:
                raise ValueError('文档过大或加密')
            budget['bytes'] += size + part.file_size
            if budget['bytes'] > MAX_BYTES:
                raise ValueError('文件总量超限')
            xml = doc.read(part).decode('utf-8-sig')
            if '<!' in xml or '\x00' in xml:
                raise ValueError('略过带声明的文档')
            docxml = ElementTree.fromstring(xml)
            ns = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
            return '\n'.join(''.join(t.text or '' for t in p.iter(ns+'t'))
                             for p in docxml.iter(ns+'p'))
    budget['bytes'] += size
    if budget['bytes'] > MAX_BYTES:
        raise ValueError('文件总量超限')
    with path.open('rb') as stream:
        raw = stream.read(MAX_FILE + 1)
    if len(raw) != size:
        raise ValueError('文件变化中')
    if raw.startswith((b'\xff\xfe', b'\xfe\xff')):
        return raw.decode('utf-16')
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        return raw.decode('gb18030')


def _parse(path, budget):
    raw = _text(path, budget).replace('\r\n', '\n').strip()
    if '\x00' in raw or _BAD_TEXT.search(raw):
        return None
    headings = []
    lines = raw.split('\n')
    for i, line in enumerate(lines):
        if len(line) < 150 and (m := _HEADER.fullmatch(line.strip())):
            headings.append((i, m.group(1), _number(m.group(2))))
            if len(headings) > 1500:
                return None
    name = _TITLE.search(path.stem) or _TITLE.search(path.parent.name)
    preface = '\n'.join(lines[:headings[0][0]]).strip() if headings else ''
    if not name and preface:
        name = _TITLE.fullmatch(preface.split('\n')[0].strip('# '))
    title = name.group(1) if name else path.stem
    if title in ('正文', '小说', '书稿', '全文', 'manuscript'):
        title = path.parent.name
    if headings:
        chunks = [(label, '\n'.join(lines[i+1:end]).strip(), n)
                  for (i, label, n), end in zip(headings, [h[0] for h in headings[1:]]+[len(lines)])]
    else:
        number = _NUMBER.search(path.stem)
        chunks = [(path.stem[:150], raw, _number(number.group(1)) if number else 0)]
    if any(not body or len(body) > 500000 for _, body, _ in chunks):
        return None
    def narrative(body):
        return (db.count(body) >= 300 and len(re.findall('[一-鿿]', body)) >= 180
                and len(re.findall('[。！？]', body)) >= 5)
    if not any(narrative(body) for _, body, _ in chunks):
        return None
    if not headings and not (_NUMBER.search(path.stem) or _FICTION.search(path.stem) or name):
        return None
    # A substantial opening is never dropped or silently counted as chapter one.
    clean = not preface or (len(preface) <= 100 and preface.strip('# 《》\n') == title)
    if preface and not clean:
        if len(preface) > 500000:
            return None
        chunks.insert(0, ('卷首', preface, 0))
    return title[:90], chunks, bool(name or _FICTION.search(path.stem)), clean


def _digest(chapters):
    h = hashlib.sha256()
    for _, body, *_ in chapters:
        h.update(re.sub(r'\s', '', body).encode('utf-8'))
    return h.hexdigest()


def _item(files):
    path, (title, _, explicit, clean) = files[0]
    chapters = [ch for _, (_, parts, _, _) in files for ch in parts]
    if len(files) > 1:
        prefix = _NUMBER.split(path.stem, maxsplit=1)[0].strip(' ._-—')
        title = (m.group(1) if (m := _TITLE.search(path.parent.name)) else prefix or path.parent.name)[:90]
        explicit = bool(_FICTION.search(path.parent.name))
        clean = all(data[3] for _, data in files)
    seq = [n for _, _, n in chapters]
    total = sum(db.count(body) for _, body, _ in chapters)
    automatic = (explicit and clean and len(seq) >= 2 and total >= 1600
                 and seq == list(range(1, len(seq)+1))
                 and all(db.count(t) >= 450 and t.count('。') >= 5 for _, t, _ in chapters)
                 and any(re.search(r'[“「『][^”」』\n]{2,120}[”」』]', t) for _, t, _ in chapters)
                 and len({_sha(t) for _, t, _ in chapters}) == len(chapters))
    source = str(path.parent if len(files) > 1 else path)
    low = source.casefold()
    origin = next((v for k, v in [('antigravity', '反重力'), ('反重力', '反重力'),
                                    ('claude', 'Claude'), ('codex', 'Codex')] if k in low), '本机')
    fingerprint = _sha(json.dumps([(label, _sha(body)) for label, body, _ in chapters]))
    return dict(id=_sha(os.path.normcase(source))[:24], source=source, origin=origin, title=title,
                paths=[str(p) for p, _ in files], chars=total, chapters=len(chapters),
                digest=_digest(chapters), fingerprint=fingerprint, automatic=automatic,
                book=0, folder='', status='ready' if automatic else 'review'), chapters


def discover():
    """Read-only, bounded traversal. Does not access a user's database."""
    budget = dict(entries=0, bytes=0, until=time.monotonic()+9, limited=False)
    singles, grouped = [], {}
    for p in _files(budget):
        if budget['bytes'] > MAX_BYTES or len(singles)+len(grouped) >= MAX_RESULTS:
            budget['limited'] = True
            break
        try:
            parsed = _parse(p, budget)
        except (OSError, ValueError, LookupError, RuntimeError, zipfile.BadZipFile, ElementTree.ParseError):
            continue
        if not parsed:
            continue
        if (_NUMBER.search(p.stem) and len(parsed[1]) == 1 and parsed[1][0][2]
                and (_FICTION.search(p.parent.name) or p.parent.name.lower() not in (
                    'codex', 'claude', 'antigravity', 'desktop', 'documents', 'outputs', '桌面', '文档'))):
            grouped.setdefault(p.parent, []).append((p, parsed))
        else:
            singles.append(_item([(p, parsed)])[0])
    for parent, entries in grouped.items():
        ordered = sorted(entries, key=lambda item: item[1][1][0][2])
        numbers = [v[1][1][0][2] for v in ordered]
        # Never splice different titles or alternate drafts into one book.
        prefixes = {_NUMBER.split(path.stem, maxsplit=1)[0].strip(' ._-—') for path, _ in entries}
        if (len(entries) > 1 and len(set(numbers)) == len(numbers) and len(prefixes) == 1
                and all(_number(_NUMBER.search(path.stem).group(1)) == entry[1][0][2] for path, entry in entries)
                and len(entries) <= 1500 and all(not _TITLE.search(path.stem)
                    or _TITLE.search(path.stem).group(0) in parent.name for path, _ in entries)):
            singles.append(_item(ordered)[0])
        else:
            singles.extend(_item([pair])[0] for pair in ordered)
    return singles[:MAX_RESULTS], budget['limited'] or len(singles) > MAX_RESULTS


def _reload(item):
    files, budget = [], dict(bytes=0)
    for src in item['paths']:
        path = Path(src)
        if not _allowed_file(path):
            raise ValueError('源文件已失效，请重新扫描')
        try:
            value = _parse(path, budget)
        except (OSError, ValueError, LookupError, RuntimeError, zipfile.BadZipFile, ElementTree.ParseError):
            value = None
        if not value:
            raise ValueError('文件变化或不再可读，请重新扫描')
        files.append((path, value))
    meta, chapters = _item(files)
    if meta['fingerprint'] != item['fingerprint'] or meta['id'] != item['id']:
        raise ValueError('源稿已变化，请重新扫描后核对')
    return chapters


def _setup():
    with db.db(True) as c:
        c.execute('create table if not exists novel_index (id integer primary key, catalog text not null)')


def _get(c):
    row = c.execute('select catalog from novel_index where id=1').fetchone()
    if row:
        return json.loads(row[0])
    return dict(auto=not bool(os.getenv('XINGJIAN_DATA')), items={}, stamp=0, error='', limited=False)


def _put(c, data):
    c.execute('insert or replace into novel_index(id,catalog) values(1,?)',
              (json.dumps(data, ensure_ascii=False, separators=(',', ':')),))


def _find(data, key):
    if not isinstance(key, str) or key not in data['items']:
        raise ValueError('找不到这份书稿，请刷新')
    return data['items'][key]


def _duplicate(c, item):
    # Avoid reading unrelated manuscripts: check chapter length totals first.
    for (b,) in c.execute('select b from chapters group by b having sum(chars)=?', (item['chars'],)):
        if item['digest'] == _digest(c.execute('select n,body from chapters where b=? order by n', (b,))):
            return b
    return 0


def _classify(c, data, item):
    other = [v for v in data['items'].values() if v['id'] != item['id']]
    if any(v.get('digest') == item['digest'] and v['status'] in ('excluded', 'imported') for v in other):
        return 'duplicate'
    if _duplicate(c, item):
        return 'duplicate'
    if (not item['automatic'] or c.execute('select 1 from books where title=?', (item['title'],)).fetchone()
            or any(v['title'] == item['title'] and v['status'] in ('ready', 'review', 'imported')
                   and v.get('digest') != item['digest'] for v in other)):
        return 'review'
    return 'ready'


def _signature(c, b):
    h = hashlib.sha256()
    for sql in ('select * from books where id=?', 'select * from chapters where b=? order by n'):
        for row in c.execute(sql, (b,)):
            h.update(json.dumps(list(row), ensure_ascii=False).encode('utf-8'))
    return h.hexdigest()


def _pristine(c, item, deep=False):
    if (item['status'] != 'imported' or item.get('managed') or not item.get('original')):
        return False
    b = item['book']
    if not c.execute('select 1 from books where id=? and rev=?', (b, item['initialRev'])).fetchone():
        return False
    for table in ('jobs', 'facts', 'prefs', 'snapshots'):
        if c.execute('select 1 from '+table+' where b=? limit 1', (b,)).fetchone():
            return False
    if c.execute('select 1 from versions v join chapters ch on ch.id=v.ch where ch.b=? limit 1', (b,)).fetchone():
        return False
    if any(json.loads(row[0]).get('prequel') == b for row in c.execute('select cfg from books where id!=?', (b,))):
        return False
    return not deep or _signature(c, b) == item['original']


def _folder(item):
    clean = re.sub(r'[\x00-\x1f<>:"/\\|?*]', '_', item['title'][:64]).strip(' .') or '未命名作品'
    return OUT / ('《'+clean+'》-'+item['id'][:10])


def _import(key, automatic=False):
    with db.db() as c:
        data = _get(c)
        item = _find(data, key)
    if item['status'] not in ('review', 'ready') or (automatic and not data['auto']):
        raise ValueError('请先检查书稿状态')
    chapters = _reload(item)
    with db.db(True) as c:
        data = _get(c)
        current = _find(data, key)
        if (current.get('fingerprint') != item['fingerprint']
                or current['status'] not in ('review', 'ready')):
            raise ValueError('书稿状态已变化，请重新检查')
        if automatic and (not data['auto'] or _stop.is_set()):
            return
        current['status'] = _classify(c, data, current)
        if current['status'] == 'duplicate' or (automatic and current['status'] != 'ready'):
            _put(c, data)
            return
        book = db.create(c, current['title'])
        for title, body, _ in chapters:
            db.add(c, book, title, body)
        current.update(book=book, status='imported', original=_signature(c, book),
                       initialRev=db.book(c, book)['rev'], folder=str(_folder(current)),
                       syncedRev=-1, exports={}, sourceChanged=False)
        _put(c, data)
    _sync(book)


def _undo(c, item):
    if not _pristine(c, item, deep=True):
        raise ValueError('此书不是未改动的导入副本，已保留全部内容')
    book = item['book']
    # store.init creates external-content FTS with insert/update triggers only.
    if c.execute("select 1 from sqlite_master where type='trigger' and name='add_search'").fetchone():
        c.execute("insert into search(search,rowid,body) select 'delete',id,body from chapters where b=?", (book,))
    c.execute('delete from chapter_comparison where ch in (select id from chapters where b=?)',(book,))
    c.execute('delete from chapters where b=?', (book,))
    c.execute('delete from books where id=?', (book,))
    item.update(status='excluded', book=0, exports={}, syncedRev=-1, original='')
    item.pop('syncError', None)


def _export(folder, n, title, body, rev, previous):
    # No replace/unlink: even if a user edits one of our copies, it survives.
    safe = re.sub(r'[\x00-\x1f<>:"/\\|?*]', '_', title)[:65].strip(' .')
    content = (title+'\n\n'+body+'\n').encode('utf-8-sig')
    if previous:
        name = previous['name']
        if Path(name).name == name and _safe(folder / name, False):
            with (folder / name).open('rb') as stream:
                if stream.read(len(content)+1) == content:
                    return previous
    for suffix in ['', *('-'+str(i) for i in range(2, 100))]:
        name = f'{n:04d} {safe} v{rev:03d}{suffix}.txt'
        path = folder / name
        try:
            with path.open('xb') as f:
                f.write(content)
            return dict(rev=rev, name=name)
        except FileExistsError:
            if _safe(path, False):
                with path.open('rb') as stream:
                    if stream.read(len(content)+1) == content:
                        return dict(rev=rev, name=name)
    raise OSError('目录重名文件过多')


def _sync(book, manual=False):
    with _output_lock:
        with db.db(True if manual else False) as c:
            data = _get(c)
            info = db.book(c, book)
            item = next((v for v in data['items'].values() if v['status'] == 'imported' and v['book'] == book), None)
            if not item:
                if not manual:
                    return
                key = _sha(f'book/{book}')[:24]
                item = dict(id=key, title=info['title'], origin='写作室', source='', book=book,
                            managed=True, status='imported', syncedRev=-1, exports={}, chars=0, chapters=0)
                item['folder'] = str(_folder(item))
                data['items'][key] = item
                _put(c, data)
            if not manual and info['rev'] == item.get('syncedRev'):
                return
        folder = Path(item['folder'])
        failure = ''
        try:
            if not _local_disk(folder) or folder.parent != OUT or '..' in folder.parts:
                raise OSError('工作目录不安全')
            for root in (OUT, folder):
                root.mkdir(exist_ok=True)
                if not _safe(root, True):
                    raise OSError('工作目录不可用')
            exports = item.get('exports', {})
            with db.db() as c:
                active = _find(_get(c), item['id'])
                if active['status'] != 'imported' or active['book'] != book:
                    return
                info = db.book(c, book)
                changed = {}
                total = 0
                for n, rev, title, chars in c.execute('select n,rev,title,chars from chapters where b=? order by n', (book,)):
                    total += chars
                    old = exports.get(str(n))
                    if not manual and old and old['rev'] == rev:
                        changed[str(n)] = old
                    else:
                        body = c.execute('select body from chapters where b=? and n=?', (book, n)).fetchone()[0]
                        changed[str(n)] = _export(folder, n, title, body, rev, old)
            item.update(syncedRev=info['rev'], exports=changed, chars=total,
                        chapters=len(changed), title=info['title'])
        except OSError:
            failure = '导出失败，请检查独立目录和剩余空间'
        with db.db(True) as c:
            data = _get(c)
            current = _find(data, item['id'])
            if current['book'] == book:
                for field in ('title', 'syncedRev', 'exports', 'chapters', 'chars'):
                    current[field] = item[field]
                current['syncError'] = failure
                _put(c, data)


def _scan(manual):
    try:
        found, limited = discover()
        if _stop.is_set():
            return
        with db.db(True) as c:
            data = _get(c)
            if not manual and not data['auto']:
                return
            items = data['items']
            seen = {v['id'] for v in found}
            for key, old in items.items():
                if key not in seen and not limited and not old.get('managed'):
                    if old['status'] == 'imported':
                        old['sourceChanged'] = True
                    elif old['status'] != 'excluded':
                        old['status'] = 'missing'
            for new in found:
                old = items.get(new['id'], {})
                if old.get('status') == 'imported':
                    old['sourceChanged'] = new['fingerprint'] != old['fingerprint']
                elif old.get('status') != 'excluded':
                    items[new['id']] = new
            todo = []
            digests = set()
            for new in sorted(found, key=lambda v: not v['automatic']):
                if items[new['id']] is not new:
                    continue
                new['status'] = 'duplicate' if new['digest'] in digests else _classify(c, data, new)
                digests.add(new['digest'])
                if new['status'] == 'ready' and data['auto']:
                    todo.append(new['id'])
            data.update(stamp=db.now(), limited=limited, error='')
            _put(c, data)
        failures = 0
        for key in todo:
            if _stop.is_set():
                break
            try:
                _import(key, True)
            except (ValueError, OSError):
                failures += 1
        if not failures:
            return
        message = '部分源稿有变化，请重新扫描确认'
    except Exception:
        message = '发现未完成，原文件未改动，请稍后重试'
    with db.db(True) as c:
        data = _get(c)
        data['error'] = message
        _put(c, data)


def _schedule(manual=False):
    global _scan_thread
    with _control:
        if _scan_thread and _scan_thread.is_alive():
            return
        _scan_thread = threading.Thread(target=_scan, args=(manual,), name='novel-discovery', daemon=True)
        _scan_thread.start()


def _mirror():
    while not _stop.wait(25):
        try:
            with db.db() as c:
                data = _get(c)
                rev = dict(c.execute('select id,rev from books'))
            for item in data['items'].values():
                if _stop.is_set():
                    return
                if item['status'] == 'imported' and rev.get(item['book']) != item.get('syncedRev'):
                    _sync(item['book'])
        except (db.sqlite3.Error, OSError, ValueError):
            continue


def start():
    """Called after store.init(). An isolated XINGJIAN_DATA must explicitly opt in."""
    global _sync_thread
    _setup()
    with _control:
        _stop.clear()
        if not _sync_thread or not _sync_thread.is_alive():
            _sync_thread = threading.Thread(target=_mirror, name='novel-mirror', daemon=True)
            _sync_thread.start()
    with db.db() as c:
        if _get(c)['auto']:
            _schedule()


def stop():
    _stop.set()
    for worker in (_scan_thread, _sync_thread):
        if worker:
            worker.join(timeout=12)


def _public():
    with db.db() as c:
        data = _get(c)
        visible = []
        for item in data['items'].values():
            out = {k: item[k] for k in ('id', 'title', 'source', 'origin', 'chars', 'chapters',
                                         'status', 'book', 'folder', 'syncError') if k in item}
            out.update(managed=bool(item.get('managed')), changed=False,
                       sourceChanged=bool(item.get('sourceChanged')), canUndo=False)
            if item['status'] == 'imported' and not out['managed']:
                out['canUndo'] = _pristine(c, item)
                out['changed'] = not out['canUndo']
            visible.append(out)
        return dict(data, items=visible, root=str(OUT),
                    running=bool(_scan_thread and _scan_thread.is_alive()))


def handle(op, a, local=True):
    if not local:
        raise ValueError('请在部署电脑上操作本机书稿')
    if op not in OPS:
        raise ValueError('未知的书稿管理操作')
    _setup()
    key = a.get('id')
    if op == 'novelScan':
        _schedule(manual=True)
    elif op == 'novelAuto':
        if type(a.get('enabled')) is not bool:
            raise ValueError('请选择是否自动发现')
        with db.db(True) as c:
            data = _get(c)
            data['auto'] = a['enabled']
            _put(c, data)
        if a['enabled']:
            _schedule()
    elif op == 'novelImport':
        _import(key)
    elif op == 'novelSync':
        if type(a.get('b')) is not int:
            raise ValueError('请选择书库中的作品')
        _sync(a['b'], manual=True)
    elif op != 'novelLibrary':
        with db.db(True) as c:
            data = _get(c)
            item = _find(data, key)
            if op == 'novelUndo':
                _undo(c, item)
            elif op == 'novelExclude' and item['status'] not in ('imported', 'excluded'):
                item['status'] = 'excluded'
            elif op == 'novelRestore' and item['status'] == 'excluded':
                item['status'] = _classify(c, data, item)
            else:
                raise ValueError('书稿状态已变化，不能进行此操作')
            _put(c, data)
    return _public()


def matched_revision(c, ch):
    """Read only the current chapter's registered mirror or exact AI sidecar.

    The path is never supplied by an HTTP client. Files in other directories,
    old revisions, ambiguous chapter names and renamed exports are ignored.
    """
    if not c.execute("select 1 from sqlite_master where type='table' and name='novel_index'").fetchone():
        return
    catalog=_get(c)
    items=[v for v in catalog['items'].values() if v.get('status')=='imported' and v.get('book')==ch['b']]
    if len(items)!=1:return
    item=items[0]
    registered=item.get('exports',{}).get(str(ch['n']))
    if not registered or registered['rev']!=ch['rev']:return
    folder=Path(item['folder'])
    base=registered['name']
    if (not base.startswith(f"{ch['n']:04d} ") or Path(base).name!=base or not base.endswith('.txt')
            or folder!=_folder(item) or folder.parent!=OUT or '..' in folder.parts
            or not _local_disk(folder) or not _safe(OUT,True) or not _safe(folder,True)):
        return
    # Sidecars are produced by a deploying host working with the chapter on disk.
    # Never replace the mirrored file or any version belonging to the author.
    path=folder/base
    docs=[path.with_suffix(s) for s in ('.ai.txt','.改稿.txt') if _safe(path.with_suffix(s),False)]
    if len(docs)>1:return
    path=docs[0] if docs else path
    try:
        if not _safe(path,False) or path.stat().st_size>2100000:return
        with path.open('rb') as f:raw=f.read(2100001)
        if len(raw)>2100000:return
        content=raw.decode('utf-8-sig').replace('\r\n','\n').replace('\r','\n')
    except (OSError,UnicodeError):return
    header=ch['title']+'\n\n'
    if content.startswith(header):content=content[len(header):].removesuffix('\n')
    elif not docs:return
    body=content
    if (not body.strip() or '\x00' in body or len(body)>500000 or
            body.rstrip()==ch['body'].replace('\r\n','\n').rstrip()):return
    if c.execute('select 1 from versions where ch=? and body=? limit 1',(ch['id'],body)).fetchone():return
    return dict(body=body,source='sidecar' if docs else 'mirror',
                key='file-'+_sha(db.enc([item['id'],ch['id'],ch['rev'],body])))
