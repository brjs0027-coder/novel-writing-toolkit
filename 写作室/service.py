import sqlite3, re, json, datetime, stat, os, tempfile, threading
from store import *
import habits, outbox
import engine, editor, model, translator, skill_catalog, deployment, novel_library, agy_events, skill_library, host_link, relay
OLD=ROOT.parent/'work'/'studio.sqlite'
def olddb():
    if not OLD.exists():raise ValueError('没有找到旧书库')
    return sqlite3.connect(OLD.as_uri()+'?mode=ro',uri=True)
def legacy(c,title):
    with contextlib.closing(olddb()) as old:
        result=old.execute('select title,data from chapters where book=? order by id',(title,)).fetchall()
        if not result:raise ValueError('没有这部作品')
        lore=old.execute('select body from lore where book=?',(title,)).fetchone()
        b=create(c,title,(lore[0] if lore else '')[:5000])
        for name,raw in result:
            d=json.loads(raw)
            text=d.get('text') or d.get('writer','')
            notes=[{'quote':str(x.get('quote',x.get('text',''))),'note':str(x.get('note',x.get('body',x)))} for x in d.get('notes',[]) if isinstance(x,dict)]
            n=add(c,b,name,text,notes)
            if d.get('writer') and d['writer']!=text:
                version(c,dict(chapter(c,b,n),body=d['writer']),'作家助手原文')
    return b
def splitbook(c,b,text):
    matches=list(re.finditer(r'(?m)^[ \t　]*(?:#{1,3}\s+|第[零〇一二三四五六七八九十百千万两0-9]+[章节回卷]).{0,100}$',text))
    if matches and text[:matches[0].start()].strip():add(c,b,'序',text[:matches[0].start()].strip())
    for i,x in enumerate(matches):
        add(c,b,x.group().strip().lstrip('# ').strip(),text[x.end():matches[i+1].start() if i+1<len(matches) else None].strip())
    if not matches and text.strip():add(c,b,'开篇',text)
def bundle(c,b,include=False):
    o=dict(format='XJ1',book=book(c,b),chapters=rows(c,"select n,title,body,notes,summary from chapters where b=? order by n",b),
           facts=rows(c,'select n,kind,name,value,evidence,due,closed,manual from facts where b=?',b))
    if include:
        o.update(jobs=rows(c,'select * from jobs where b=?',b),steps=rows(c,'select * from steps where j in (select id from jobs where b=?)',b),
                 versions=rows(c,'select n,v.* from versions v join chapters h on v.ch=h.id where h.b=?',b))
    return o
def restore(c,o,example=False):
    if o.get('format')!='XJ1':raise ValueError('请选择从写作室导出的作品包')
    d=o['book'];cfg=d['cfg']
    if not example:cfg.update(prequel=0,skills=[],learn=False,mode=1,lockPlan=True)
    b=create(c,d['title'],d['seed'],cfg)
    if d.get('blue'):setblue(c,b,d['blue'])
    for ch in o['chapters']:
        add(c,b,ch['title'],ch['body'],json.loads(ch['notes']),ch['summary'])
    for f in o['facts']:
        c.execute("insert into facts(b,n,kind,name,value,evidence,due,closed,manual) values(?,?,?,?,?,?,?,?,?)",(b,*[f[k] for k in 'n kind name value evidence due closed manual'.split()]))
    for v in o.get('versions',[]):
        v['id']=chapter(c,b,v['n'])['id'];v['notes']=json.loads(v['notes']);version(c,v,v['source'])
    for j in o.get('jobs',[]):
        i=c.execute("insert into jobs(b,kind,ask,mode,stage,state,n,goal,calls,cap,rev,spec,msg,stamp,result,due) values(?,?,?,?,?,'done',?,?,?,?,?,?,?,?,?,0)",(b,j['kind'],j['ask'],j['mode'],j['stage'],j['n'],j['goal'],j['calls'],j['cap'],0,j['spec'],'归档记录',j['stamp'],j['result'])).lastrowid
        for s in o.get('steps',[]):
            if s['j']==j['id']:engine.record(c,i,s['n'],s['stage'],json.loads(s['data']),json.loads(s['usage']))
    return b
def notes(c,b):
    return [json.loads(r['example']) for r in rows(c,'select example from prefs where b=? order by id desc',b)]
def tasklist(c,b):
    return rows(c,"select id,b,kind,ask,mode,stage,state,n,goal,calls,cap,msg,stamp,due,rev from jobs where b=? order by id desc limit 50",b)
_theme_lock=threading.Lock()
def checked_theme(value):
    fields={'name','accent','paper','decor','night'}
    if type(value) is not dict or set(value)!=fields:
        raise ValueError('主题字段不完整或包含未知字段')
    if (value['name'] not in ('ayan','calm','cute','classic','violet','custom') or
        value['decor'] not in ('none','soft','full') or type(value['night']) is not bool):
        raise ValueError('主题名称、装饰或夜间模式无效')
    for key in ('accent','paper'):
        if type(value[key]) is not str or not re.fullmatch(r'#[0-9A-Fa-f]{6}',value[key]):
            raise ValueError('主题颜色应使用 # 和六位十六进制数字')
    return value.copy()

def deployment_theme():
    path=DATA/'theme.json'
    with _theme_lock:
        try:
            info=path.lstat()
            if not stat.S_ISREG(info.st_mode) or info.st_size>1024:return None
            return checked_theme(json.loads(path.read_text(encoding='utf-8')))
        except (OSError,ValueError,RecursionError):
            return None

def save_theme(payload):
    # The browser API includes book metadata in every request. Never persist it.
    if type(payload) is not dict or 'theme' not in payload or set(payload)-{'theme','b','n','rev'}:
        raise ValueError('缺少主题设置或包含未知字段')
    value=None if payload['theme'] is None else checked_theme(payload['theme'])
    path=DATA/'theme.json'
    with _theme_lock:
        with contextlib.suppress(FileNotFoundError):
            if not stat.S_ISREG(path.lstat().st_mode):
                raise ValueError('主题配置文件异常，未更改')
        if value is None:
            path.unlink(missing_ok=True)
        else:
            tmp=None
            try:
                with tempfile.NamedTemporaryFile(dir=DATA,prefix='.theme-',suffix='.tmp',delete=False) as f:
                    tmp=f.name
                    f.write(enc(value).encode('utf-8'))
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp,path)
            finally:
                if tmp is not None:
                    with contextlib.suppress(FileNotFoundError):os.unlink(tmp)
    return dict(theme=value)

def language_policy(local):
    """Paired browsers inherit the deployment, never the PC's personal override."""
    saved=deployment.saved_language(DATA)
    policy=dict(default=saved or deployment.SYSTEM_LANGUAGE,source='host' if saved else 'system')
    if local:
        path=DATA/'pet.language'
        try:
            info=path.lstat()
            if stat.S_ISREG(info.st_mode) and info.st_size==2:
                lang=path.read_text('ascii')
                if lang in deployment.LANGUAGES:policy['manual']=lang
        except (OSError,ValueError):pass
    return policy

def desktop_language(lang=None):
    """The local desktop has one explicit override, separate from the host default."""
    path=DATA/'pet.language'
    with _theme_lock:
        if lang is None:
            policy=language_policy(True)
            return policy.get('manual',policy['default'])
        if lang=='auto':
            with contextlib.suppress(FileNotFoundError):
                info=path.lstat()
                if not stat.S_ISREG(info.st_mode) or info.st_size!=2 or path.read_bytes() not in (b'zh',b'en',b'ja'):
                    raise ValueError('不支持该界面语言')
                path.unlink()
            return language_policy(True)['default']
        if lang not in deployment.LANGUAGES:raise ValueError('不支持该界面语言')
        tmp=None
        try:
            with tempfile.NamedTemporaryFile(dir=DATA,prefix='.locale-',suffix='.tmp',delete=False) as f:
                tmp=f.name
                f.write(lang.encode('ascii'))
            os.replace(tmp,path)
        finally:
            if tmp is not None:
                with contextlib.suppress(FileNotFoundError):os.unlink(tmp)
    return lang

def sync_language(c,lang):
    # One approved book per client. Never opt in or rewrite a second client's link.
    host=engine.HOST['host']
    if host not in host_link.HOSTS or not host_link._state(DATA).exists():return []
    with host_link.LOCK:
        return host_link.update(c,DATA,lang=lang,host=host)

def set_language(op,a):
    lang=a.get('language') if isinstance(a,dict) else None
    if lang not in deployment.LANGUAGES and not (op=='petLanguage' and lang=='auto'):
        raise ValueError('不支持该界面语言')
    with db(True) as c:
        if op=='deploymentLanguage':
            if a.get('expected')!=[engine.HOST['host'],engine.HOST['model']]:
                raise Conflict('其他窗口已切换部署，请重新检测')
            deployment.save_binding(engine.HOST,lang)
            lang=desktop_language()
        else:lang=desktop_language(lang)
        result=dict(language=lang,locale=language_policy(True))
        issues=sync_language(c,lang)
        if issues:result['linkIssues']=issues
        return result

def toggle_pet(disabled):
    if type(disabled) is not bool:raise ValueError('disabled 必须是 true 或 false')
    # The empty marker is scoped to this data directory. Creating or removing it
    # is atomic and never needs a book, a system setting or a background process.
    marker=DATA/'pet.disabled'
    with contextlib.suppress(FileNotFoundError):
        info=marker.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size:raise ValueError('桌宠设置文件异常，未更改')
    if disabled:
        with contextlib.suppress(FileExistsError):
            with marker.open('xb'):pass
    else:
        marker.unlink(missing_ok=True)
    return dict(disabled=disabled)
def pet_status(c):
    # The desktop companion follows this deployment, not the last book opened.
    # Keep the response independent of titles, prompts, manuscript text and paths.
    job=c.execute("""select id,state,stage from jobs
        where spec=? and state in ('queued','running','paused','pausing','waiting','failed','stopping','done','canceled')
        order by (state in ('running','pausing')) desc,stamp desc,id desc limit 1""",
        (engine.binding(),)).fetchone()
    status=dict(actor=engine.HOST['actor'],state='idle',stage='',id=0)
    if job:
        status.update(id=job['id'],state=job['state'],
                      stage=job['stage'] if job['stage'] in editor.LABEL else '')
    if status['state'] not in ('running','pausing'):
        signal=agy_events.activity(DATA,engine.HOST['host'])
        if signal:
            action=signal['action']
            status.update(id=1900000000,state='done' if action=='done' else 'running',
                          stage='review' if action=='read' else 'draft')
    if (DATA/'pet.disabled').is_file():status['disabled']=True
    lang=desktop_language()
    if lang!='zh':status['language']=lang
    return status
def api(op,a,local=True):
    import voice_chat
    with voice_chat.gate(op,a):
        if op in ('intentPlan','intentRun'):
            import writing_intent
            return writing_intent.plan(a,local) if op=='intentPlan' else writing_intent.run(a,local)
        if op=='voiceChat':return voice_chat.answer(a,local)
        if op=='studioChat':return voice_chat.studio(a,local)
        return _api(op,a,local)

def _api(op,a,local):
    if op=='feedbackOnce':
        # One reminder per library, including paired devices. No text or identifiers.
        try:
            with DB.with_name('feedback.seen').open('xb'):
                pass
        except FileExistsError:
            return {'show':False}
        return {'show':True}
    if op in outbox.OPS:return outbox.handle(op,a,local)
    import mix
    if op=='skillAssist':
        import skill_assist
        return skill_assist.assist(a,local)
    if op=='compareSource':
        with db() as c:return mix.reference(c,a['b'],a['n'])
    if op in mix.OPS:
        with db(op not in ('mixFile','mixGet')) as c:return mix.handle(c,op,a,local)
    if op=='setDeployment':
        result=deployment.handle(op,a,local)
        with db(True) as c:
            if result['host']!=engine.HOST['host'] or result['model']!=engine.HOST['model']:
                raise Conflict('其他窗口已切换部署，请重新检测')
            issues=sync_language(c,desktop_language())
            if issues:result['linkIssues']=issues
        return result
    if op in deployment.OPS:return deployment.handle(op,a,local)
    if op in novel_library.OPS:return novel_library.handle(op,a,local)
    if op=='companionState':
        return dict(desktop=deployment.desk() if local else None,external=agy_events.activity(DATA,engine.HOST['host']),host=deployment.public(),locale=language_policy(local))
    if not local and op in ('backup','old','legacy','import','bundle','skills','pet','petToggle','themeDefault','petLanguage','deploymentLanguage'):raise ValueError('请在部署电脑上操作')
    if op in ('petLanguage','deploymentLanguage'):return set_language(op,a)
    if op=='themeDefault':return save_theme(a)
    if op=='petToggle':return toggle_pet(a.get('disabled') if isinstance(a,dict) else None)
    b=int(a.get('b') or 0);n=int(a.get('n',1))
    if op=='backup':
        dest=DATA/'backups';dest.mkdir(exist_ok=True)
        target=dest/(datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S_%f')+'.sqlite')
        with host_link.LOCK:
            with contextlib.closing(sqlite3.connect(DB)) as src,contextlib.closing(sqlite3.connect(target)) as dst:
                src.backup(dst)
                if dst.execute('pragma integrity_check').fetchone()[0]!='ok':raise ValueError('备份校验失败')
            skill_library.backup(DATA,target)
        return str(target)
    if op=='old':
        if not OLD.exists():return []
        with contextlib.closing(olddb()) as old:return old.execute('select book,count(*) from chapters group by book').fetchall()
    if op in host_link.OPS:
        if not local:raise ValueError('请在部署电脑上操作')
        with db(op in ('skillLinkApply','skillLinkRestore')) as c:
            return host_link.handle(c,DATA,op,a,local)
    if op in skill_library.OPS:
        if not local:raise ValueError('请在部署电脑上操作')
        if op=='skillRead':return skill_library.handle(DATA,op,a,local)
        with db(True) as c,host_link.LOCK:
            out=skill_library.handle(DATA,op,a,local)
            issues=host_link.update(c,DATA)
            if issues:out['linkIssues']=issues
            return out
    if op=='skills':return list(model.skills())
    if op=='skillCatalog':return skill_catalog.catalog(DATA,local=local)
    if op=='translationSkills':
        with db() as c:
            lang=a.get('language')
            if lang not in skill_catalog.LANGUAGES:raise ValueError('不支持该界面语言')
            chosen=skill_catalog.profiles(DATA,book(c,a['b'])['cfg']['skills'],local)[lang]['keys']
            return translator.translation_skills(c,a['b'],a,lang,chosen,local)
    with db(op in ('new','legacy','import','add','save','restore','config','fact','forget','submit','control','revert','branch','pref','fork','relayMark','relayDismiss','habitChange')) as c:
        if op=='habits':
            book(c,b)
            return habits.profile(c,b)
        if op=='habitChange':return habits.change(c,a,local)
        if op=='relayPulse':return dict(relay.pulse(c),deliveries=outbox.device(c)) if a.get('deliveries') else relay.pulse(c)
        if op=='relayList':return relay.pending(c)
        if op=='relayMark':return relay.mark(c,a)
        if op=='relayDismiss':return relay.dismiss(c,a,local)
        if op=='pet':return pet_status(c)
        if op=='home':
            return dict(books=rows(c,"select b.id,b.title,b.rev,b.stamp,json_extract(b.cfg,'$.series') series,count(h.id) cnt,coalesce(sum(h.chars),0) chars,(select state from jobs j where b.id=j.b order by j.id desc limit 1) job from books b left join chapters h on h.b=b.id group by b.id order by b.stamp desc,b.id desc"),
                smartRequests=True,local=local,locale=language_policy(local),theme=deployment_theme(),host={k:v for k,v in engine.HOST.items() if k!='exe'},ready=model.available(engine.HOST),labels=editor.LABEL,kinds=engine.K)
        if op=='new':
            if not local and a.get('cfg',{}).get('skills'):raise ValueError('请在电脑端设置技能')
            b=create(c,a['title'],a.get('seed',''),a.get('cfg',{}))
            if a.get('body'):
                splitbook(c,b,a['body'])
                if not local:relay.added(c,b)
            return b
        if op=='legacy':return legacy(c,a['title'])
        if op=='import':return restore(c,a['data'])
        if op=='bundle':return bundle(c,b,True)
        if op=='export':return '\n\n'.join([book(c,b)['title']]+[f"第{x['n']}章　{x['title']}\n\n"+x['body'] for x in rows(c,'select n,title,body from chapters where b=? order by n',b)])
        if op=='pulse':
            last=rows(c,"select id,state,stage,n,calls,stamp from jobs where b=? order by id desc limit 1",b)
            return [one(c,'select rev from books where id=?',b)['rev'],last]
        if op=='skillEffects':
            book(c,b)
            with host_link.LOCK:
                return [host_link.HOSTS[h][0] for h,x in host_link._load(DATA).items() if x['book']==b]
        if op=='skillProfiles':return skill_catalog.profiles(DATA,book(c,b)['cfg']['skills'],local)
        if op=='open':
            current=book(c,b)
            return dict(book=current,habits=habits.brief(c,b),skillLocales=skill_catalog.profiles(DATA,current['cfg']['skills'],local),chapters=rows(c,'select n,title,rev,chars,stamp,summary!="" indexed_ok,json_array_length(notes) notes from chapters where b=? order by n',b),
                jobs=tasklist(c,b),facts=facts(c,b),prefs=notes(c,b),snapshots=rows(c,'select id,stamp from snapshots where b=? order by id desc limit 40',b))
        if op=='chapter':
            h=chapter(c,b,n);h['issues']=lint(h['body'],book(c,b)['cfg']);return h
        if op=='add':
            if a.get('rev')!=book(c,b)['rev']:raise Conflict('书目变化，请刷新再添加')
            added=add(c,b,a['title'],a.get('body',''),a.get('notes'))
            if not local:relay.added(c,b,added)
            return added
        if op=='save':
            result=relay.save_change(c,local,b,n,a['rev'],a['title'],a['body'],a['notes'])
            if a.get('withHabits') is True:
                result['habitStatus']=habits.brief(c,b)
                result['bookRev']=book(c,b)['rev']
            return result
        if op=='history':
            return rows(c,"select id,stamp,source,title,length(body) chars from versions where ch=? order by id desc limit 200",chapter(c,b,n)['id'])
        if op in ('past','restore'):
            v=one(c,'select * from versions where id=? and ch=?',a['id'],chapter(c,b,n)['id'])
            if op=='past':return v
            return relay.save_change(c,local,b,n,a['rev'],v['title'],v['body'],json.loads(v['notes']),'回溯前')
        if op=='search':
            q=cut(a['q'],150)
            return lookup(c,b,q,limit=100)
        if op=='facts':
            q=cut(a.get('q',''),150)
            return rows(c,'select * from facts where b=? and (instr(name,?) or instr(value,?)) order by n desc,id desc limit 500',b,q,q)
        if op=='steps':
            j=engine.job(c,a['id'])
            if j['b']!=b:raise ValueError('任务与书稿不匹配')
            import writing_intent
            j['autoSkills']=writing_intent.receipt(c,j['id'])
            if j['kind']=='translate':j['translation']=translator.info(j)
            if j['kind'] in ('ask','review','edit'):
                import review_batches
                j['progress']=review_batches.progress(j)
            if j['kind']=='edit' and j['state']=='waiting':j['mix']=bool(json.loads(j['result']).get('authorMix'))
            ss=rows(c,'select id,n,stage,stamp,usage from steps where j=? order by id',j['id'])
            for s in ss:s['usage']=json.loads(s['usage'])
            return {'job':{k:v for k,v in j.items() if k not in ('result','spec')},'steps':ss}
        if op=='step':return json.loads(one(c,"select s.data from steps s join jobs j on j.id=s.j where s.id=? and j.b=?",a['id'],b)['data'])
        if op=='control':
            if engine.job(c,a['id'])['b']!=b:raise ValueError('任务与书稿不匹配')
            return engine.control(c,a['id'],a['action'],a.get('extra',0))
        d=book(c,b)
        if a.get('rev')!=d['rev']:raise Conflict('书稿已发生变化，请载入最新版本后重试')
        if op=='submit':
            if 'relayId' in a:relay.check_submission(c,a,local)
            if a.get('host')!=engine.binding():raise Conflict('宿主已更新，请重新打开页面')
            lang=a.get('language',desktop_language() if local else language_policy(False)['default'])
            if lang not in skill_catalog.LANGUAGES:raise ValueError('不支持该界面语言')
            chosen=skill_catalog.profiles(DATA,d['cfg']['skills'],local)[lang]['keys']
            if 'expectedSkills' in a and chosen!=a['expectedSkills']:
                raise Conflict('技能列表已更改，请刷新后重试')
            if a['kind']=='translate':
                if a.get('autoTranslate') is True or 'translationKeys' in a:
                    chosen=translator.translation_skills(c,b,a,lang,chosen,local)['keys']
                    if 'translationKeys' in a and chosen!=a['translationKeys']:raise Conflict('技能列表已更改，请刷新后重试')
                jid=translator.submit(c,b,a)
            else:jid=engine.submit(c,b,a['kind'],n,a.get('ask',''),a.get('num',1),a.get('cap',6),a.get('delay',0))
            if a['kind'] in ('ask','review','edit'):
                import review_batches
                review_batches.setup(c,engine.job(c,jid),a)
            skill_catalog.freeze(c,jid,lang,chosen)
            if 'improveSkill' in a and a['kind'] in ('review','edit','ask'):
                habits.request(c,jid,a['improveSkill'])
            if 'relayId' in a:
                # Validate the complete request before consuming the ticket.
                # The worker repeats this check in case the book changes later.
                editor.context(c,engine.job(c,jid))
                relay.dismiss(c,a,local)
            return jid
        if op in ('config','revert'):
            if op=='revert':a=json.loads(one(c,'select payload from snapshots where b=? and id=?',b,a['id'])['payload'])
            cfg=config(a['cfg']);blue=a.get('blue',d['blue'])
            if cfg['skills']!=d['cfg']['skills']:
                if op=='config' and 'language' in a:
                    lang=a['language']
                    if lang not in skill_catalog.LANGUAGES or skill_catalog.profiles(DATA,cfg['skills'],local)[lang]['keys']!=cfg['skills']:
                        raise ValueError('只能选择当前语言的技能')
                if not skill_catalog.allowed(DATA,a['cfg'].get('skills'),local=local,existing=d['cfg']['skills']):
                    raise ValueError('技能不可用或未授权，请重新选择')
                if not local and (op!='config' or blue!=d['blue'] or a['title']!=d['title'] or a['seed']!=d['seed'] or
                                  any(cfg[k]!=d['cfg'][k] for k in cfg if k!='skills')):
                    raise ValueError('更换技能时请单独保存其它设置')
            if cfg['prequel'] and (cfg['prequel']==b or not cfg['series'] or book(c,cfg['prequel'])['cfg']['series']!=cfg['series']):raise ValueError('请先给前作与本书设置相同系列名')
            if 'outline' in blue:
                for x in blue['outline']:
                    if type(x['n'])!=int or not isinstance(x['beat'],str):raise ValueError('章纲格式错误')
            snapshot(c,d)
            c.execute("update books set title=?,seed=?,cfg=?,blue=? where id=?",(cut(a['title'],90) or d['title'],cut(a['seed'],5000),enc(cfg),enc(blue),b))
            if not cfg['learn']:c.execute('delete from prefs where b=?',(b,))
            touch(c,b)
            if cfg['skills']!=d['cfg']['skills']:
                issues=host_link.update(c,DATA,b)
                if issues:return dict(linkIssues=issues)
            return True
        if op=='pref':
            c.execute('delete from prefs where b=?',(b,));touch(c,b);return True
        if op=='fact':
            if not 0<=n<=total(c,b):raise ValueError('来源章号无效')
            name=cut(a['name'],80);val=cut(a['value'],1200)
            if not name or not val:raise ValueError('请填写名称和内容')
            c.execute("insert into facts(b,n,kind,name,value,evidence,due,closed,manual) values(?,?,?,?,?,'作者标记',?,?,1)",(b,n,cut(a['kind'],20),name,val,max(0,int(a['due'])),int(bool(a.get('closed')))))
            touch(c,b);return True
        if op=='forget':
            c.execute("delete from facts where b=? and id=?",(b,a['id']));touch(c,b);return True
        if op=='fork':
            if not 0<=n<=total(c,b):raise ValueError('章号无效')
            new=create(c,a['title'],d['seed'],dict(d['cfg'],mode=1,learn=False))
            blue=dict(d['blue']);blue.pop('上章建议',None)
            if a.get('route'):
                route=a['route']
                blue=dict(choice=route['name'],arc=route['pitch'],outline=[])
                c.execute('update books set seed=seed||? where id=?',('\n作者指定走向 '+route['pitch'],new))
            elif n<total(c,b):blue['outline']=[x for x in blue.get('outline',[]) if x['n']<=n]
            setblue(c,new,blue)
            c.execute("insert into chapters(b,n,title,body,notes,stamp,summary,chars) select ?,n,title,body,notes,stamp,summary,chars from chapters where b=? and n<=?",(new,b,n))
            c.execute("insert into facts(b,n,kind,name,value,evidence,due,closed,manual) select ?,n,kind,name,value,evidence,due,closed,manual from facts where b=? and n<=?",(new,b,n))
            return new
    raise ValueError('无此操作')

