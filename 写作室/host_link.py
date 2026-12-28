"""Optional PC-only native Skill links. No host changes without a preview and opt-in.

Each host owns one book binding. Only recognized writing manifests visible at consent
and this library's content-addressed plain-text copies are in scope. Pausing an
original renames its entry point in place. Never replace or remove its directory.
"""
from contextlib import contextmanager
from pathlib import Path
import hashlib, json, os, re, threading, tempfile
import skill_catalog as sc
import skill_library as lib
from store import book

LOCK=threading.RLock()
HOSTS={'codex':('Codex','.codex/skills'),'antigravity':('反重力','.gemini/config/skills'),
       'claude':('Claude','.claude/skills')}
OPS=('skillLinks','skillLinkPlan','skillLinkApply','skillLinkRestore')
PAUSED='.writing-room-paused'
TAG='<!-- writing-room managed edition -->'
CONFLICT='客户端 Skill 已被其他程序修改，未覆盖。请检查冲突后重试'
UNSAFE='技能目录有重定向或文件冲突，未进行同步'
BAD='客户端联动记录异常，请检查本地记录'
def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def _root(host):
    return sc.HOME/HOSTS[host][1]

def _state(data):
    return Path(data)/'studio-skill-links.json'

def _safe(p,directory=False):
    if not os.path.lexists(p):return False
    if sc._link(p) or (not p.is_dir() if directory else not p.is_file() or p.stat().st_nlink!=1):
        raise ValueError(UNSAFE)
    return True

def _folder(host,name):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,79}',name):raise ValueError(BAD)
    path=sc.HOME
    for part in (*Path(HOSTS[host][1]).parts,name):
        path=path/part
        _safe(path,True)
    return path

def _load(data):
    f=_state(data)
    if not _safe(f):return {}
    try:
        links=json.loads(f.read_text('utf8'))
        if not isinstance(links,dict):raise ValueError()
        for h,x in links.items():
            if h not in HOSTS or not isinstance(x,dict) or type(x['book'])!=int or x['lang'] not in sc.LANGUAGES:raise ValueError()
            if not isinstance(x.get('resolved',[]),list) or not all(isinstance(k,str) for k in x.get('resolved',[])):raise ValueError()
            if not isinstance(x['originals'],dict) or not isinstance(x['paused'],list) or not isinstance(x['copies'],dict):raise ValueError()
            if not set(x['paused'])<=x['originals'].keys():raise ValueError()
            if not all(sc._known(k) and re.fullmatch(r'[a-z0-9-]{1,70}',k) for k in x['originals']):raise ValueError()
            if not all(re.fullmatch('wr-link-[a-z0-9-]{1,55}',k) for k in x['copies']):raise ValueError()
            if not all(re.fullmatch('[0-9a-f]{64}',v) for v in [*x['originals'].values(),*x['copies'].values()]):raise ValueError()
        return links
    except (KeyError,TypeError,ValueError):raise ValueError(BAD) from None

@contextmanager
def _staged(folder,prefix,content):
    """Close before rename on Windows. Clean up even when write or fsync fails."""
    file=None
    try:
        with tempfile.NamedTemporaryFile(prefix=prefix,dir=folder,delete=False) as tmp:
            file=Path(tmp.name)
            tmp.write(content)
            tmp.flush()
            os.fsync(tmp.fileno())
        yield file
    finally:
        if file is not None:file.unlink(missing_ok=True)

def _persist(data,links):
    dst=_state(data)
    _safe(dst)
    with _staged(data,'.links-',json.dumps(links,ensure_ascii=False).encode()) as file:
        os.replace(file,dst)

def _read(path):
    if not _safe(path):return None
    if path.stat().st_size>sc.MAX_BYTES+2048:raise ValueError(CONFLICT)
    return path.read_bytes()

def _original(host,name):
    folder=_folder(host,name)
    on,off=folder/'SKILL.md',folder/PAUSED
    normal,paused=_read(on),_read(off)
    if (normal is None)==(paused is None):raise ValueError(CONFLICT+' · '+name)
    return on,off,normal is None,sha(paused if normal is None else normal)

def _copy(k,text,meta):
    # No original frontmatter, hooks, companion resources or executable files.
    body=lib._split(text)[1]
    name='wr-link-'+meta['family'][:34].rstrip('-')+'-'+meta['language']+'-'+sha(k.encode())[:9]
    desc=json.dumps(' '.join(meta['description'].split())[:800],ensure_ascii=False)
    payload=('---\nname: '+name+'\ndescription: '+desc+'\n---\n\n'+TAG+'\n'+body+'\n').encode()
    if not body.strip() or len(payload)>sc.MAX_BYTES:raise ValueError('正文为空或超出客户端同步上限')
    return name,payload

def _plan(c,data,h,b,lang,prev,approve=False,restore=False):
    if h not in HOSTS or lang not in sc.LANGUAGES:raise ValueError('请选择客户端和技能语言')
    org=HOSTS[h][0]
    original=dict(prev.get('originals',{}))
    existing=prev.get('copies',{})
    allowed=[]
    omitted=[]
    copyNames=[]
    desired={}
    paused=[]
    lost=[]
    resolved=[]
    actions=[]
    if not restore:
        current=book(c,b)
        selected=current['cfg']['skills']
        profile=sc.profiles(data,selected)[lang]
        rows={row['key']:row for row in sc.catalog(data)}
        texts={o+'/'+k:txt for o,k,_,txt in sc._discover(data)}
        if not approve:
            # A missing source may be a transient IO problem, not a deselection.
            if any(k not in rows for k in selected):raise ValueError(CONFLICT)
            if lang==prev['lang'] and any(k not in rows for k in prev.get('resolved',[])
                     if sc._family(k.partition('/')[2]) in {rows[key]['family'] for key in selected}):
                raise ValueError(CONFLICT)
        resolved=profile['keys']
        if approve:
            for item in rows.values():
                if item['source']==org and sc._known(item['name']):
                    name=item['name']
                    if name not in original:
                        _,_,off,checksum=_original(h,name)
                        if off:raise ValueError('发现其他书库保留的停用文件，请先在原书库恢复')
                        original[name]=checksum
        for k in profile['keys']:
            row=rows.get(k)
            if not row or not row['enabled'] or k not in texts:raise ValueError(CONFLICT)
            if not row['managed'] and not sc._known(row['name']):
                omitted.append(k)
            elif row['source']==org and row['name'] in original:
                allowed.append(row['name'])
            elif row['source']==org:
                omitted.append(k)
            else:
                name,body=_copy(k,texts[k],row)
                if h=='claude' and re.search(rb'!\s*\x60|\x60{3}!',body):
                    # Claude Code can expand dynamic shell placeholders in skill text.
                    omitted.append(k)
                    continue
                desired[name]=body
                copyNames.append(k)
        paused=sorted(set(original)-set(allowed))
        lost=profile['disabled']
    else:
        allowed=sorted(original)
    # Only original files in the consent inventory may ever be parked.
    # Recheck even unchanged files so conflicts are visible in the link state.
    for name in sorted(original):
        if restore and name not in prev.get('paused',[]):continue
        on,off,parked,checksum=_original(h,name)
        if restore and not parked:continue
        if parked!=(name in prev.get('paused',[])):raise ValueError(CONFLICT+' · '+name)
        if not restore and checksum!=original[name]:
            if not approve:raise ValueError(CONFLICT+' · '+name)
            original[name]=checksum
        if parked!=(name in paused):
            actions.append(('move',off if parked else on,on if parked else off,checksum))
    for name in sorted(set(existing)|set(desired)):
        folder=_folder(h,name)
        dst=folder/'SKILL.md'
        content=_read(dst)
        updated=desired.get(name)
        if name in existing:
            if restore and content is None:continue
            if content is None or sha(content)!=existing[name] or TAG.encode() not in content:raise ValueError(CONFLICT+' · '+name)
        elif folder.exists() and any(folder.iterdir()):raise ValueError(CONFLICT+' · '+name)
        if content!=updated:actions.append(('copy',dst,content,updated))
    link=dict(book=b,lang=lang,resolved=resolved,originals=original,paused=paused,copies={k:sha(v) for k,v in desired.items()})
    state=dict(host=h,book=b,lang=lang,keep=allowed,pause=paused,mirrors=copyNames,skip=omitted,
               disabled=lost,withdraw=sorted(set(existing)-set(desired)),changes=len(actions))
    state['token']=sha(json.dumps([state,link,prev],sort_keys=True,ensure_ascii=False).encode())
    return state,link,actions

def _move(a,b,checksum):
    if _safe(b) or not _safe(a) or sha(a.read_bytes())!=checksum:raise ValueError(CONFLICT)
    if os.name=='nt':os.rename(a,b)
    else:
        os.link(a,b)
        try:a.unlink()
        except Exception:
            b.unlink()
            raise

def _put(dst,before,after):
    if _read(dst)!=before:raise ValueError(CONFLICT)
    if after is None:
        dst.unlink()
        return
    with _staged(dst.parent,'.room-',after) as file:
        if before is None:_move(file,dst,sha(after))
        elif _read(dst)==before:os.replace(file,dst)
        else:raise ValueError(CONFLICT)

def _apply(data,links,actions):
    undo=[]
    created=[]
    try:
        for kind,p,left,right in actions:
            if kind=='move':
                _move(p,left,right)
                undo.append(('move',left,p,right))
            else:
                if left is None:
                    # Record only folders this transaction actually created.
                    folder=sc.HOME
                    for part in p.parent.relative_to(sc.HOME).parts:
                        folder=folder/part
                        if not _safe(folder,True):
                            folder.mkdir()
                            created.append(folder)
                _put(p,left,right)
                undo.append(('copy',p,right,left))
        _persist(data,links)
    except Exception as problem:
        failed=False
        for kind,p,left,right in reversed(undo):
            try:(_move if kind=='move' else _put)(p,left,right)
            except Exception:failed=True
        for folder in reversed(created):
            try:
                if _safe(folder,True):folder.rmdir()
            except (OSError,ValueError):pass
        if failed:raise ValueError('客户端文件冲突，部分改动未能还原。请先核对停用文件') from problem
        raise ValueError('客户端同步失败，未应用本次联动') from problem
    for kind,p,left,right in actions:
        if kind=='copy' and right is None:
            try:p.parent.rmdir()
            except OSError:pass

def update(c,data,b=None,lang=None,host=None):
    """Only active, explicitly authorized bindings, after a saved change.

    If another process changed a file the client action is withheld. Local book
    preferences remain valid. Show the divergence until resolved or restored.
    """
    if not _state(data).exists():return []
    issues=[]
    with LOCK:
        try:links=_load(data)
        except (OSError,ValueError):return [label for label,_ in HOSTS.values()]
        for h,prev in list(links.items()):
            if host is not None and h!=host:continue
            if b is not None and prev['book']!=b:continue
            try:
                state,new,actions=_plan(c,data,h,prev['book'],lang or prev['lang'],prev)
                if new!=prev or actions:
                    updated={**links,h:new}
                    _apply(data,updated,actions)
                    links=updated
                if state['skip']:issues.append(HOSTS[h][0])
            except (OSError,ValueError):
                issues.append(HOSTS[h][0])
    return issues

def handle(c,data,op,a,local):
    if not local:raise ValueError('请在部署电脑上操作')
    with LOCK:
        links=_load(data)
        if op=='skillLinks':
            items=[]
            for h,prev in links.items():
                item=dict(host=h,book=prev['book'],lang=prev['lang'],paused=len(prev['paused']),copies=len(prev['copies']))
                try:
                    item['title']=book(c,prev['book'])['title']
                    p,_,actions=_plan(c,data,h,prev['book'],prev['lang'],prev)
                    item['problem']=bool(actions or p['skip'])
                    item['synced']=len(p['keep'])+len(p['mirrors'])
                    item['unavailable']=len(p['disabled'])+len(p['skip'])
                except (OSError,ValueError):item['problem']=True
                items.append(item)
            return items
        h=a.get('client')
        if not isinstance(h,str) or h not in HOSTS:raise ValueError('请选择客户端和技能语言')
        prev=links.get(h,{})
        if op=='skillLinkRestore':
            if not prev:raise ValueError('客户端尚未联动')
            _,_,actions=_plan(c,data,h,prev['book'],prev['lang'],prev,restore=True)
            if a.get('book')!=prev['book']:raise ValueError('关联书目已变化，请刷新后重试')
            del links[h]
            _apply(data,links,actions)
            return dict(restored=True)
        b=int(a['b'])
        lang=a.get('language')
        state,new,actions=_plan(c,data,h,b,lang,prev,approve=True)
        if op=='skillLinkPlan':return state
        if op!='skillLinkApply' or a.get('token')!=state['token'] or a.get('confirm') is not True:
            raise ValueError('联动预览已变化，请重新核对')
        links[h]=new
        _apply(data,links,actions)
        return state
