import json, sqlite3, re, time, contextlib, collections
from model import DATA, ROOT, enc
DB=DATA/'books.db'
def now():return int(time.time())
@contextlib.contextmanager
def db(write=False):
    c=sqlite3.connect(DB,timeout=12)
    c.row_factory=sqlite3.Row
    c.execute("pragma foreign_keys=on")
    try:
        with c:
            c.execute('begin immediate' if write else 'begin')
            yield c
    finally:c.close()
def rows(c,sql,*args):return [dict(x) for x in c.execute(sql,args)]
def one(c,sql,*args):
    r=c.execute(sql,args).fetchone()
    if not r:raise ValueError('记录已不存在')
    return dict(r)
class Conflict(ValueError):pass
def init():
    import habits, outbox
    with db(True) as c:
        c.executescript(habits.SCHEMA)
        c.executescript("""
        CREATE TABLE IF NOT EXISTS books(id INTEGER PRIMARY KEY,title TEXT,seed TEXT,cfg TEXT,blue TEXT,rev INTEGER DEFAULT 0,stamp INTEGER);
        CREATE TABLE IF NOT EXISTS chapters(id INTEGER PRIMARY KEY,b INTEGER REFERENCES books,n INTEGER,title TEXT,body TEXT,notes TEXT DEFAULT '[]',rev INTEGER DEFAULT 0,stamp INTEGER,summary TEXT DEFAULT '',chars INTEGER, UNIQUE(b,n));
        CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY,ch INTEGER REFERENCES chapters,stamp INTEGER,source TEXT,title TEXT,body TEXT,notes TEXT);
        CREATE INDEX IF NOT EXISTS byversion ON versions(ch,id);
        CREATE TABLE IF NOT EXISTS facts(id INTEGER PRIMARY KEY,b INTEGER REFERENCES books,n INTEGER,kind TEXT,name TEXT,value TEXT,evidence TEXT,due INTEGER DEFAULT 0,closed INTEGER DEFAULT 0,manual INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS byfact ON facts(b,n,name);
        CREATE TABLE IF NOT EXISTS jobs(id INTEGER PRIMARY KEY,b INTEGER REFERENCES books,kind TEXT,ask TEXT,mode INTEGER,stage TEXT,state TEXT,n INTEGER,goal INTEGER,calls INTEGER DEFAULT 0,cap INTEGER,rev INTEGER,spec TEXT,msg TEXT DEFAULT '',stamp INTEGER,result TEXT DEFAULT '{}',due INTEGER DEFAULT 0);
        CREATE INDEX IF NOT EXISTS byjob ON jobs(b,state);
        CREATE TABLE IF NOT EXISTS steps(id INTEGER PRIMARY KEY,j INTEGER REFERENCES jobs,n INTEGER,stage TEXT,data TEXT,usage TEXT,stamp INTEGER);
        CREATE INDEX IF NOT EXISTS bystep ON steps(j,id);
        CREATE TABLE IF NOT EXISTS prefs(id INTEGER PRIMARY KEY,b INTEGER,example TEXT);
        CREATE TABLE IF NOT EXISTS snapshots(id INTEGER PRIMARY KEY,b INTEGER,stamp INTEGER,payload TEXT);
        """)
        try:
            c.executescript("""
            CREATE VIRTUAL TABLE IF NOT EXISTS search USING fts5(body,content='chapters',content_rowid='id',tokenize='trigram');
            CREATE TRIGGER IF NOT EXISTS add_search AFTER INSERT ON chapters BEGIN
              INSERT INTO search(rowid,body) VALUES(new.id,new.body); END;
            CREATE TRIGGER IF NOT EXISTS change_search AFTER UPDATE OF body ON chapters BEGIN
              INSERT INTO search(search,rowid,body) VALUES('delete',old.id,old.body);
              INSERT INTO search(rowid,body) VALUES(new.id,new.body); END;
            """)
        except sqlite3.OperationalError:pass
        outbox.setup(c)
        c.execute("""CREATE TABLE IF NOT EXISTS chapter_comparison(
                     ch INTEGER PRIMARY KEY, source TEXT NOT NULL, draft TEXT NOT NULL, closed INTEGER DEFAULT 0)""")
        c.execute("update jobs set state='paused',msg='上次调用中断，请核对用量后继续' where state in ('running','pausing')")
        c.execute("update jobs set state='canceled' where state='stopping'")
DEFAULT=dict(scale='长篇',series='',prequel=0,rules='',ban='',style='',skills=[],learn=False,size=1800,mode=1,lockPlan=True,lockChapter=False,loops=1)
def cut(x,limit):
    if not isinstance(x,str) or len(x)>limit:raise ValueError('字段格式错误或过长，限制为 '+str(limit)+' 字符')
    return x.strip()
def config(v):
    d={k:v.get(k,x) for k,x in DEFAULT.items()}
    for k in ('scale','series','rules','ban','style'):d[k]=cut(d[k],2500)
    for k in ('learn','lockPlan','lockChapter'):d[k]=d[k] is True
    for k,l,h in [('size',200,6000),('mode',0,4),('loops',1,3),('prequel',0,1000000)]:d[k]=min(h,max(l,int(d[k])))
    d['skills']=[cut(x,250) for x in d['skills'][:6]]
    return d
def create(c,title,seed='',cfg=None):
    return c.execute("insert into books(title,seed,cfg,blue,stamp) values(?,?,?,?,?)",(cut(title,90) or '未命名作品',cut(seed,5000),enc(config(cfg or {})),'{}',now())).lastrowid
def book(c,b):
    d=one(c,"select * from books where id=?",b)
    d['cfg']=config(json.loads(d['cfg']));d['blue']=json.loads(d['blue'])
    return d
def touch(c,b):
    c.execute("update books set rev=rev+1,stamp=? where id=?",(now(),b))
def chapter(c,b,n):
    ch=one(c,"select * from chapters where b=? and n=?",b,n)
    ch['notes']=json.loads(ch['notes'])
    return ch
def count(body):return len(re.sub(r'\s','',body))
def total(c,b):return c.execute('select coalesce(max(n),0) from chapters where b=?',(b,)).fetchone()[0]
def add(c,b,title,body='',notes=None,summary=''):
    n=total(c,b)+1
    c.execute('insert into chapters(b,n,title,body,stamp,chars,notes,summary) values(?,?,?,?,?,?,?,?)',(b,n,cut(title,180) or f'第{n}章',body,now(),count(body),enc(notes or []),summary))
    touch(c,b)
    return n
def version(c,ch,source):
    c.execute('insert into versions(ch,stamp,source,title,body,notes) values(?,?,?,?,?,?)',(ch['id'],now(),source,ch['title'],ch['body'],enc(ch['notes'])))
def save(c,b,n,rev,title,body,notes,source='手动编辑'):
    ch=chapter(c,b,n)
    if rev!=ch['rev']:
        if (title,body,notes)==(ch['title'],ch['body'],ch['notes']):return ch
        raise Conflict('另一端已更新，当前草稿仍保留。请比较后再保存。')
    if not isinstance(body,str) or len(body)>500000:raise ValueError('单章请控制在 50 万字符内')
    if not isinstance(notes,list) or len(notes)>300 or any(not isinstance(v,dict) or not all(isinstance(v.get(k),str) for k in ('quote','note')) for v in notes):raise ValueError('批注格式错误')
    title=cut(title,180) or ch['title']
    version(c,ch,source)
    c.execute("delete from chapter_comparison where ch=?",(ch["id"],))
    import habits
    habits.observe(c,b,n,ch,body,notes,source)
    change=ch['body']!=body
    if change:
        c.execute('delete from facts where b=? and n=? and manual=0',(b,n))
        if (book(c,b)['cfg']['learn'] and source=='手动编辑' and habits.enabled(c,b)
                and not any(habits.one_off(v['note']) for v in notes)):
            before,after=ch['body'],body
            i=next((k for k,(a,z) in enumerate(zip(before,after)) if a!=z),min(len(before),len(after)))
            if len(before)>50 and min(len(before),len(after))>i+8 and abs(len(before)-len(after))<600:
                c.execute('insert into prefs(b,example) values(?,?)',(b,enc([v[max(0,i-25):i+75] for v in (before,after)])))
                c.execute('delete from prefs where b=? and id not in (select id from prefs where b=? order by id desc limit 12)',(b,b))
    c.execute('update chapters set title=?,body=?,notes=?,rev=rev+1,stamp=?,summary=?,chars=? where id=?',(title,body,enc(notes),now(),'' if change else ch['summary'],count(body),ch['id']))
    touch(c,b)
    return chapter(c,b,n)
def snapshot(c,d):
    c.execute("insert into snapshots(b,stamp,payload) values(?,?,?)",(d['id'],now(),enc({k:d[k] for k in ['title','seed','cfg','blue']})))
def setblue(c,b,obj):
    snapshot(c,book(c,b))
    c.execute('update books set blue=? where id=?',(enc(obj),b));touch(c,b)
def lookup(c,b,q,before=2**30,limit=30):
    if not q:return []
    params=(b,before)
    if len(q)>=3:
        try:return rows(c,"select n,title,snippet(search,0,'「','」','…',38) hit from search join chapters on chapters.id=search.rowid where b=? and n<? and search match ? order by rank limit ?",*params,'"'+q.replace('"','""')+'"',limit)
        except sqlite3.OperationalError:pass
    return rows(c,"select n,title,substr(body,max(1,instr(body,?)-28),84) hit from chapters where b=? and n<? and instr(body,?)>0 order by n desc limit ?",q,*params,q,limit)
def facts(c,b,before=2**30,limit=300):
    return rows(c,"""select * from (select *,row_number() over(partition by kind,name order by manual desc,n desc,id desc) rk from facts
    where b=? and n<?) where rk=1 order by manual desc,(due>0 and closed=0) desc,n desc,id desc limit ?""",b,before,limit)
def lint(body,cfg):
    issues=[]
    for word in cfg['ban'].splitlines():
        if word.strip() and word.strip() in body:issues.append('禁用词 · '+word.strip())
    lines=[x.strip() for x in body.splitlines() if x.strip()]
    for x,k in collections.Counter(lines).items():
        if len(x)>14 and k>1:issues.append('整段重复 · '+x[:18])
    for l,r in [('“','”'),('「','」'),('（','）')]:
        if body.count(l)!=body.count(r):issues.append('请核对成对符号 '+l+r)
    if any(len(x)>520 for x in lines):issues.append('长段超过 520 字，可检查换气位置')
    if re.search('(?:作为AI|作为一个人工智能|以下是修改后的|本章完结。下一章)',body):issues.append('可能残留模型说明')
    return issues

