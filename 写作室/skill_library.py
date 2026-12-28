"""Local Skill documents and family switches, independent of the book database.

All manifests are text. Only the catalog discovers external files. Neither an
API key nor front matter is ever used to construct a filesystem path.
"""
from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat
import tempfile

import skill_catalog as sc

OPS = frozenset(('skillRead', 'skillSave', 'skillToggle'))
SOURCE = '写作室'
_UNAVAILABLE = '技能库不可用，请检查文件和可用空间'
_MISSING = '找不到该技能，请刷新后重试'
_CHANGED = '技能已更改，请重新打开后再保存'
_INVALID = '技能参数无效'
_PLAIN = '技能文档须为 UTF-8 纯文本'
_LARGE = '技能文档含头部不能超过 500 KB'
_NAME = '技能标识请用小写英文、数字和单个短横线，最多 61 位，不带语言后缀'
_CONFLICT = '该标识已用于其他来源，请换一个标识'


def _exists(path, directory=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    regular = stat.S_ISDIR(info.st_mode) if directory else (
        stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    if not regular or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(_UNAVAILABLE)
    return True


@contextmanager
def _db(data, write=False):
    folder = Path(data).absolute() / 'studio-skills'
    path = folder / 'library.sqlite'
    try:
        if write:
            folder.mkdir(parents=True, exist_ok=True)
        if not _exists(folder, True) or (not _exists(path) and not write):
            yield None
            return
        for suffix in ('-journal', '-wal', '-shm'):
            _exists(path.with_name(path.name + suffix))
        uri = path.as_uri() + ('?mode=rwc' if write else '?mode=ro')
        with closing(sqlite3.connect(uri, uri=True, timeout=10)) as c, c:
            c.execute('pragma trusted_schema=off')
            if write:
                c.execute('begin immediate')
                c.execute('''create table if not exists skills(
                    slug text primary key, text text not null, title text not null,
                    description text not null, version text not null)''')
                c.execute('create table if not exists disabled(family text primary key)')
            elif not c.execute("select 1 from sqlite_master where type='table' and name='skills'").fetchone():
                # A concurrent first save may have created the file but not yet committed.
                yield None
                return
            yield c
    except (OSError, sqlite3.Error):
        raise ValueError(_UNAVAILABLE) from None


def entries(data):
    # Close the connection before yielding to a potentially slow catalog scan.
    with _db(data) as c:
        return [] if c is None else c.execute(
            'select slug,text,title,description from skills order by slug').fetchall()


def disabled(data):
    with _db(data) as c:
        if c is None:return set()
        families={row[0] for row in c.execute('select family from disabled')}
        if 'foreign-to-japanese-webnovel-craft' in families:families.add('japanese-webnovel-craft')
        return families


def backup(data, target):
    """Snapshot documents and switches only. Client link consent stays on this PC."""
    with _db(data) as src:
        if src is None:
            return None
        output = Path(target).with_suffix('.skills.sqlite')
        if not output.is_absolute() or not _exists(output.parent, True) or _exists(output):
            raise ValueError(_UNAVAILABLE)
        with tempfile.TemporaryDirectory(dir=output.parent, prefix='.skills-') as folder:
            snapshot = Path(folder) / 'library.sqlite'
            with closing(sqlite3.connect(snapshot)) as dst:
                src.backup(dst)
                if dst.execute('pragma integrity_check').fetchall() != [('ok',)]:
                    raise ValueError('备份校验失败')
            # Publish only the verified database. Neither operation replaces an
            # existing backup if another process wins the same destination name.
            if os.name == 'nt':
                snapshot.rename(output)
            else:
                os.link(snapshot, output)
        return output


def _without_comment(value):
    if value.startswith('#'):
        return ''
    if value.startswith(('"', "'")):
        end = value.rfind(value[0])
        if end > 0 and value[end+1:].lstrip().startswith('#'):
            return value[:end+1]
        return value
    return re.split(r'[ \t]#', value, maxsplit=1)[0].rstrip()


def _split(text):
    """Read only the scalar fields we support. Never instantiate YAML types."""
    start = re.match(r'---[ \t]*\n', text)
    if not start:
        return {}, text
    end = re.compile(r'^---[ \t]*(?:\n|$)', re.M).search(text, start.end())
    header = text[start.end():end.start() if end else None]
    if not re.search(r'^[\w-]+[ \t]*:', header, re.M):
        # Markdown may also begin with a horizontal rule.
        return {}, text
    if not end:
        raise ValueError('技能文档的头部格式不完整')
    fields = {}
    current = None
    for line in header.split('\n'):
        if line.startswith((' ', '\t')) and current:
            fields[current].append(line.strip())
        elif line.strip():
            key, sep, value = line.partition(':')
            key = key.rstrip()
            current = key if sep and key in ('name', 'description', 'title', 'language') else None
            if current:
                value = _without_comment(value.strip())
                fields[key] = [] if re.fullmatch(r'[|>][+-]?', value) else [value]
    for key, lines in fields.items():
        value = ' '.join(lines).strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            try:
                value = json.loads(value)
            except ValueError:
                value = value[1:-1]
            value.encode('utf-8')  # Reject escaped, unpaired surrogates as well.
        elif len(value) >= 2 and value[0] == value[-1] == "'":
            value = value[1:-1].replace("''", "'")
        fields[key] = value
    return fields, text[end.end():]


def _check(text):
    if len(text) > sc.MAX_BYTES or len(text.encode('utf-8')) > sc.MAX_BYTES:
        raise ValueError(_LARGE)
    if re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', text):
        raise ValueError(_PLAIN)


def _document(a, old):
    raw = a.get('text', '')
    _check(raw)
    head, body = _split(raw.removeprefix('\ufeff').replace('\r\n', '\n').replace('\r', '\n'))
    if not body.strip():
        raise ValueError('请填写技能正文')
    original = head.get('name', '').strip()
    family = a.get('name', '').strip() or sc._family(original) or sc._family(old)
    if not family:
        family = 'skill-' + secrets.token_hex(6)
    if len(family) > 61 or not re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', family) or sc._family(family) != family:
        raise ValueError(_NAME)
    language = a.get('language', '').strip()
    if not language:
        if original != sc._family(original):
            language = original[-2:]
        elif head.get('language'):
            language = head['language'].lower().partition('-')[0]
        else:
            language = old[-2:] if old else sc._edition('', body)
    if language not in sc.LANGUAGES:
        raise ValueError('请选择中文、英文或日文')
    slug = family + '-' + language
    if old and old != slug:
        raise ValueError('编辑时不能更改标识或语言')

    title = a.get('title', '').strip() or head.get('title', '').strip()
    if not title:
        heading = re.search(r'^#[ \t]+(.+)$', body, re.M)
        title = (heading[1].strip()[:80] if heading else '') or family
    description = a.get('description', '').strip() or head.get('description', '').strip() or title
    title, description = (' '.join(value.split()) for value in (title, description))
    if len(title) > 80:
        raise ValueError('技能标题不能超过 80 字')
    if len(description) > 1024:
        raise ValueError('技能简介不能超过 1024 字')
    _check(title)
    _check(description)
    # JSON strings are also YAML scalars. New lines and quotes cannot inject keys.
    text = (f'---\nname: {slug}\ntitle: {json.dumps(title, ensure_ascii=False)}\n'
            f'description: {json.dumps(description, ensure_ascii=False)}\n---\n{body}')
    _check(text)
    return slug, text, title, description


def _save(data, a, key):
    version = a.get('version', '')
    if key and not key.startswith(SOURCE + '/'):
        raise ValueError('只能编辑写作室自建的技能')
    old = key.partition('/')[2]
    if (key and (not old or not re.fullmatch('[0-9a-f]{32}', version))) or (version and not key):
        raise ValueError(_CHANGED)
    slug, text, title, description = _document(a, old)
    family = sc._family(slug)
    if not key and (family in sc.WRITING or any(
            org != SOURCE and sc._family(name.lower()) == family
            for org, name, _, _ in sc._discover(data))):
        raise ValueError(_CONFLICT)
    with _db(data, write=True) as c:
        values = text, title, description, secrets.token_hex(16), slug
        if key:
            result = c.execute('''update skills set text=?,title=?,description=?,version=?
                                  where slug=? and version=?''', (*values, version))
            if not result.rowcount:
                raise ValueError(_CHANGED)
        else:
            try:
                c.execute('insert into skills(text,title,description,version,slug) values(?,?,?,?,?)', values)
            except sqlite3.IntegrityError:
                raise ValueError('该语言版本已存在，请打开原技能编辑') from None
    return {'key': SOURCE + '/' + slug}


def _read(data, key, org, slug, text):
    family = sc._family(slug)
    managed = org == SOURCE
    version = ''
    if managed:
        with _db(data) as c:
            row = c and c.execute('select text,title,description,version from skills where slug=?', (slug,)).fetchone()
        if not row:
            raise ValueError(_MISSING)
        text, title, description, version = row
    else:
        meta = sc._known(slug)
        try:
            head, body = _split(text)
        except ValueError:
            head, body = {}, text
        heading = re.search(r'^#[ \t]+(.+)$', body, re.M)
        title = meta[1] if meta else head.get('title') or (heading[1].strip()[:80] if heading else family)
        description = meta[2] if meta else head.get('description', '')
    return dict(key=key, name=family, title=title, description=description, language=sc._edition(slug, text),
                text=text, version=version, managed=managed)


def handle(data, op, a, local):
    if local is not True:
        raise ValueError('请在部署电脑上操作')
    if op not in OPS or not isinstance(a, dict):
        raise ValueError(_INVALID)
    key = a.get('key', '')
    if not isinstance(key, str) or len(key) > 256:
        raise ValueError(_INVALID)
    if op == 'skillSave':
        if any(not isinstance(a.get(k, ''), str) for k in ('name','language','title','description','text','version')):
            raise ValueError(_INVALID)
        try:
            return _save(data, a, key)
        except UnicodeError:
            raise ValueError(_PLAIN) from None
    for org, slug, _, text in sc._discover(data):
        if key != org + '/' + slug:
            continue
        if op == 'skillRead':
            return _read(data, key, org, slug, text)
        enabled = a.get('enabled')
        if type(enabled) is not bool:
            raise ValueError(_INVALID)
        family = sc._family(slug)
        with _db(data, write=True) as c:
            if enabled:
                c.execute('delete from disabled where family=?', (family,))
                if family=='japanese-webnovel-craft':
                    c.execute("delete from disabled where family='foreign-to-japanese-webnovel-craft'")
            else:
                c.execute('insert or ignore into disabled(family) values(?)', (family,))
        return {'enabled': enabled, 'family': family}
    raise ValueError(_MISSING)
