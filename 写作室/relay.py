"""Chapter references shared between paired editors and the local review queue.

All writes, including removal on successful submission, belong to the caller's
book transaction. Never store a second copy of a chapter or a pairing key here.
"""
from store import Conflict, chapter, now, rows, save

CHANGED = '手机改稿已更新或已处理，请刷新后重试'


def _exists(c):
    return c.execute("select 1 from sqlite_master where type='table' and name='mobile_revisions'").fetchone()


def _setup(c):
    # On-demand migration: opening an existing library never creates tickets.
    # Never recycle an ID, even after the last item has left the queue.
    if _exists(c):
        return
    c.execute("""create table if not exists mobile_revisions(
        id integer primary key autoincrement,
        ch integer not null unique references chapters(id) on delete cascade,
        rev integer not null,
        stamp integer not null,
        marked integer not null,
        baseline integer references versions(id) on delete set null
    )""")


    # A transactional cache tag avoids scanning chapter text on every poll.
    # Triggers also cover accepted AI revisions outside service.api. DDL goes
    # through execute(), because executescript() would commit the current save.
    c.execute('create table mobile_relay_state(token text not null)')
    c.execute("insert into mobile_relay_state values('0')")
    events = {
        'added': 'after insert on mobile_revisions',
        'changed': 'after update on mobile_revisions',
        'removed': 'after delete on mobile_revisions',
        'revision': '''after update of rev on chapters when new.rev<>old.rev
            and exists(select 1 from mobile_revisions where ch=new.id)''',
        'renamed': '''after update of title on books when new.title<>old.title
            and exists(select 1 from mobile_revisions r join chapters h on h.id=r.ch
                       where h.b=new.id)'''
    }
    for name, event in events.items():
        c.execute(f"""create trigger mobile_relay_{name} {event}
                      begin update mobile_relay_state set token=hex(randomblob(12)); end""")


def pulse(c):
    if not _exists(c):
        return dict(token='0',count=0)
    return dict(c.execute("""select token,(select count(*) from mobile_revisions) count
                             from mobile_relay_state""").fetchone())


def pending(c, chapter_id=None):
    if not _exists(c):
        return []
    sql = """select r.id,h.b,h.n,k.title,h.title chapter,r.rev chapterRev,h.rev currentRev,
                    r.stamp,h.chars,json_array_length(h.notes) notes,r.marked,r.baseline
             from mobile_revisions r join chapters h on r.ch=h.id join books k on k.id=h.b"""
    args = ()
    if chapter_id is not None:
        sql += ' where r.ch=?'
        args = (chapter_id,)
    result = rows(c, sql + ' order by r.marked desc, r.stamp desc, r.id desc', *args)
    for item in result:
        item['marked'] = bool(item['marked'])
        item['stale'] = item['chapterRev'] != item['currentRev']
    return result


def added(c, b, n=None):
    """Include one added chapter or all chapters in a new paired manuscript."""
    _setup(c)
    c.execute("""insert into mobile_revisions(ch,rev,stamp,marked)
                 select id,rev,stamp,0 from chapters where b=? and (? is null or n=?)""", (b,n,n))


def _upsert(c, ch, previous, marked, baseline=None):
    # Keep the initial comparison point through multiple autosaves. A PC edit
    # between two phone edits invalidates that baseline, even if the book title
    # and target chapter number are unchanged.
    _setup(c)
    c.execute("""insert into mobile_revisions(ch,rev,stamp,marked,baseline)
                 values(?,?,?,?,?) on conflict(ch) do update set
                   rev=excluded.rev, stamp=excluded.stamp, marked=excluded.marked,
                   baseline=case when mobile_revisions.rev=? then mobile_revisions.baseline
                                 else excluded.baseline end""",
              (ch['id'], ch['rev'], now(), int(marked), baseline, previous))


def save_change(c, local, b, n, rev, title, body, notes, source='手动编辑'):
    if local and (not _exists(c) or not c.execute(
        'select 1 from chapters h join mobile_revisions r on h.id=r.ch '
        'where h.b=? and h.n=? and h.rev=r.rev', (b,n)
    ).fetchone()):
        return save(c,b,n,rev,title,body,notes,source)
    before = chapter(c,b,n)
    after = save(c,b,n,rev,title,body,notes,source)
    if before['rev'] == after['rev']:
        # The client retried an already committed save. It may already have
        # been consumed on the PC. Do not recreate it.
        return after
    if all(before[k] == after[k] for k in ('body','title','notes')):
        # The regular editor increments its revision even on a no-op save.
        if _exists(c):
            c.execute('update mobile_revisions set rev=? where ch=? and rev=?',
                      (after['rev'], after['id'], before['rev']))
    elif not local:
        # save() inserted a history entry before replacing the current text.
        baseline = c.execute('select id from versions where ch=? order by id desc limit 1',
                             (after['id'],)).fetchone()[0]
        _upsert(c, after, before['rev'], False, baseline)
    return after


def _number(value, minimum=0):
    if type(value) is not int or not minimum <= value < (1 << 63):
        raise Conflict(CHANGED)
    return value


def mark(c, a):
    b, n = _number(a.get('b'),1), _number(a.get('n'),1)
    ch = chapter(c,b,n)
    if _number(a.get('chapterRev')) != ch['rev']:
        raise Conflict(CHANGED)
    _upsert(c, ch, ch['rev'], True)
    return pending(c,ch['id'])[0]


def _record(c, a, local):
    if not local:
        raise ValueError('请在电脑上提交手机改稿')
    key, rev = _number(a.get('relayId'),1), _number(a.get('chapterRev'))
    if _exists(c):
        record = c.execute("""select r.id,h.b,h.n,h.rev from mobile_revisions r
                              join chapters h on h.id=r.ch where r.id=? and r.rev=?""",
                           (key,rev)).fetchone()
        if record is not None:
            return record
    raise Conflict(CHANGED)


def check_submission(c, a, local):
    item = _record(c,a,local)
    if a.get('kind') not in ('review','edit'):
        raise ValueError('请选择审稿或按批注修订')
    b, n = _number(a.get('b'),1), _number(a.get('n'),1)
    if (item['b'],item['n'],item['rev']) != (b,n,a['chapterRev']):
        raise Conflict(CHANGED)
    body = chapter(c,b,n)['body']
    if not body.strip():
        raise ValueError('合成稿为空，不能发起整章修订。仍可导出记录。')
    if len(body) > 30000:
        raise ValueError('合成稿超过 30,000 字，请拆章后再修订。完整记录可下载。')


def dismiss(c, a, local):
    # Dismissing a stale reference is allowed, sending one to the model is not.
    item = _record(c,a,local)
    c.execute('delete from mobile_revisions where id=?', (item['id'],))
    return True
