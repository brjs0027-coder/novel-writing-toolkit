"""Review an AI edition without committing a partially chosen chapter."""
import json
import engine
import relay
from store import Conflict,chapter,book,enc,lint,now

OPS=('mixFile','mixGet','mixSave','mixAccept')
CONFLICT='对比稿有更新，请重新打开'

def rows(spec):
    if not isinstance(spec,list) or len(spec)>100000:raise ValueError(CONFLICT)
    seen=set()
    for r in spec:
        if (not isinstance(r,list) or len(r)!=3 or type(r[0])!=int or r[0]<0 or
            r[0] in seen or r[1] not in ('left','right','edit') or not isinstance(r[2],str)):
            raise ValueError(CONFLICT)
        seen.add(r[0])
    if sum(len(x[2]) for x in spec)>500000:raise ValueError(CONFLICT)
    return spec

def file_source(c,a,strict=False):
    from novel_library import matched_revision
    b,n=a['b'],a['n']
    src=chapter(c,b,n)
    if src['rev']!=a['chapterRev'] or book(c,b)['rev']!=a['rev']:raise Conflict(CONFLICT)
    r=matched_revision(c,src)
    draft={}
    if r:
        rec=c.execute("select draft,closed from chapter_comparison where ch=? and source=?",(src['id'],r['key'])).fetchone()
        if rec:
            if rec[1]:r=None
            else:draft=json.loads(rec[0]);draft.pop('advice',None)
    if not r:
        if strict:raise Conflict(CONFLICT)
        return
    if strict and r['key']!=a.get('id'):raise Conflict(CONFLICT)
    return dict(id=r['key'],file=True,source=r['source'],title=src['title'],proposal=r['body'],draft=draft)


def handle(c,op,a,local):
    if op=='mixFile':return file_source(c,a)
    b,n=a['b'],a['n']
    from_file=isinstance(a.get('id'),str) and a['id'].startswith('file-')
    if from_file:
        current=file_source(c,a,True)
        source=chapter(c,b,n)
        answer=dict(title=source['title'],body=current['proposal'])
        draft=current['draft']
    else:
        j=engine.job(c,a['id'])
        if (b!=j['b'] or n!=j['n'] or j['kind']!='edit' or j['stage']!='polish'
            or j['state']!='waiting'):raise Conflict(CONFLICT)
        engine.checkrev(c,j)
        source=chapter(c,b,n)
        if a['rev']!=j['rev'] or source['rev']!=a['chapterRev']:raise Conflict(CONFLICT)
        work=json.loads(j['result'])
        answer=work['polish']
        draft=work.get('authorMix',{})
        draft.pop('advice',None)
    generation=draft.get('v',0)
    if op=='mixGet':
        return dict(id=a['id'],proposal=answer['body'],title=answer['title'],draft=draft,
                    warning=answer.get('risk') or '')
    if a.get('generation')!=generation:raise Conflict(CONFLICT)
    if op=='mixSave':
        notes=a['notes']
        if (not isinstance(notes,list) or len(notes)>300 or any(not isinstance(r,dict) or
            not all(isinstance(r.get(k),str) for k in ('quote','note')) for r in notes)):
            raise ValueError('批注格式错误')
        if not isinstance(a['body'],str) or len(a['body'])>500000:raise ValueError('单章请控制在 50 万字符内')
        saved=dict(v=generation+1,choices=rows(a['choices']),notes=notes,body=a['body'])
        if from_file:
            c.execute("insert or replace into chapter_comparison(ch,source,draft,closed) values (?,?,?,0)",
                      (source['id'],a['id'],enc(saved)))
            return generation+1
        work['authorMix']=saved
        c.execute('update jobs set result=?,stamp=? where id=?',(enc(work),now(),j['id']))
        return generation+1
    if not draft:raise ValueError('请先挑选需要的段落')
    body=draft['body']
    if not body.strip():raise ValueError('合成稿为空')
    if any(x.startswith('禁用词') for x in lint(body,book(c,b)['cfg'])):raise ValueError('修订稿含禁用词，不能采用')
    title=answer['title'] if a.get('useTitle') is True else source['title']
    if (body,title,draft['notes'])!=(source['body'],source['title'],source['notes']):
        relay.save_change(c,local,b,n,source['rev'],title,body,draft['notes'],'AI 修订前')
    if from_file:
        c.execute("insert or replace into chapter_comparison(ch,source,draft,closed) values (?,?,'{}',1)",(source['id'],a['id']))
        return True
    # An AI synopsis or facts from the rejected lines must never enter memory.
    if body==answer['body']:engine.archive(c,b,n,answer)
    work.pop('authorMix',None)
    c.execute("update jobs set result=?, state='done',stamp=?,msg='',rev=? where id=?",
              (enc(work),now(),book(c,b)['rev'],j['id']))
    return True

def reference(c,b,n):
    """Find an earlier text for this exact chapter. Ignore note-only versions."""
    h=chapter(c,b,n)
    v=c.execute("""select v.* from versions v where v.ch=? and v.body<>? and length(trim(v.body))>0
                   order by (v.source='AI 修订前') desc, v.id desc limit 1""",(h['id'],h['body'])).fetchone()
    return dict(v) if v else None
