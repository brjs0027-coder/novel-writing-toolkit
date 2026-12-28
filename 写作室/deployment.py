"""Local operations for binding the writing room to a host and a Windows pet."""
import json,os,sys,subprocess,time,http.client,re,tempfile,locale,stat
from store import DATA,ROOT,db,Conflict
import model,engine

STANDARD=True
HOSTS=('codex','antigravity','claude','ollama')
LANGUAGES=('zh','en','ja')
# Embedded/test servers keep the historical fallback until the launcher starts.
SYSTEM_LANGUAGE='zh'

def language_code(value):
    """Only return a fixed short tag. Never expose a raw environment/locale value."""
    if not isinstance(value,str):return None
    match=re.fullmatch(r'(zh|en|ja)(?:[-_][a-z0-9]{1,8})*(?:\.[a-z0-9-]+)?',value.strip().lower())
    return match.group(1) if match else None

def system_language():
    if sys.platform=='win32':
        try:
            import ctypes
            tag=locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage())
            if language_code(tag):return language_code(tag)
        except (AttributeError,OSError):pass
    for source in ('LANGUAGE','LC_ALL','LC_MESSAGES','LANG'):
        for tag in os.getenv(source,'').split(':'):
            if language_code(tag):return language_code(tag)
    try:return language_code(locale.getlocale()[0]) or 'en'
    except (ValueError,TypeError):return 'en'

def saved_language(data):
    path=data/'host.json'
    try:
        info=path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_size>4096:return None
        return language_code(json.loads(path.read_text('utf-8-sig')).get('language'))
    except (OSError,ValueError,AttributeError,RecursionError):return None

def save_binding(client,language=None):
    """Keep the deployment preference apart from the model and task identity."""
    spec={k:client[k] for k in ('host','model')}
    if language is None:language=saved_language(DATA)
    if language is not None:
        if language not in LANGUAGES:raise ValueError('不支持该界面语言')
        spec['language']=language
    tmp=None
    try:
        with tempfile.NamedTemporaryFile(dir=DATA,prefix='.host-',delete=False,mode='w',encoding='utf8') as f:
            tmp=f.name
            json.dump(spec,f,ensure_ascii=False)
        os.replace(tmp,DATA/'host.json')
    finally:
        if tmp is not None and os.path.exists(tmp):os.unlink(tmp)
EXE=ROOT/'desktop'/'桌宠.exe'
OPS={'setDeployment','deployment','deskTransfer','deskRecall','deskState','agyHooks','agyToggle'}
class _ProbeError(ValueError):pass

def models():
    """Bound the read to loopback and never follow redirects or request generation."""
    client=http.client.HTTPConnection('127.0.0.1',11434,timeout=.7)
    try:
        client.request('GET','/api/tags',headers={'Connection':'close','Accept':'application/json'})
        with client.getresponse() as response:
            if response.status!=200:raise _ProbeError('invalid')
            raw=response.read(1048577)
            if len(raw)>1048576:raise _ProbeError('invalid')
        items=json.loads(raw)['models']
        if not isinstance(items,list):raise _ProbeError('invalid')
        tags=[]
        for row in items:
            name=row.get('name') if isinstance(row,dict) else None
            if isinstance(name,str) and re.fullmatch(r'[\w./:-]{1,100}',name):
                tags.append(name)
        if items and not tags:raise _ProbeError('invalid')
        return list(dict.fromkeys(tags))
    except _ProbeError:raise
    except TimeoutError:raise _ProbeError('timeout') from None
    except OSError:raise _ProbeError('offline') from None
    except (http.client.HTTPException,ValueError,KeyError,TypeError,RecursionError):
        raise _ProbeError('invalid') from None
    finally:client.close()

def _ollama():
    try:tags=models()
    except _ProbeError as err:return [],str(err)
    return tags,'available' if tags else 'empty'

def public():
    return {k:v for k,v in engine.HOST.items() if k!='exe'}

def _listed(name,tags):
    return name in tags or (':' not in name.rsplit('/',1)[-1] and name+':latest' in tags)

def choices(current_only=False):
    # A CLI discovered after startup can differ from the exact one bound in memory.
    # Never switch it during a probe. Rebinding is a separate, explicit user action.
    active=dict(engine.HOST)
    h0=active['host']
    result=[]
    for h in ([h0] if current_only else HOSTS):
        local=h=='ollama'
        spec=model.agent(h,'local' if local else '')
        if local:tags,status=_ollama()
        else:tags,status=[],'available' if spec['exe'] else 'missing'
        result.append(dict(host=h,label=spec['label'],ready=status=='available',status=status,models=tags))
        if h==h0:
            if local and status=='available' and not _listed(active['model'],tags):status='model_missing'
            if not local and status=='available' and active['exe']!=spec['exe']:status='changed'
            if model.is_chat(active):status='available'
            check=dict(host=h,model=active['model'],status=status,ready=status=='available')
    state=dict(current={k:v for k,v in active.items() if k!='exe'},check=check)
    if not current_only:state['choices']=result
    return state

def bind(a):
    name=a.get('host')
    if name not in HOSTS:raise ValueError('请选择已支持的客户端')
    if not isinstance(a.get('model',''),str):raise ValueError('无效模型名')
    client=model.agent(name,a.get('model',''))
    if not model.available(client):raise ValueError('电脑上未找到所选客户端')
    if name=='ollama':
        tags,status=_ollama()
        if status!='available':raise ValueError({'timeout':'Ollama 检测超时','offline':'未连接到本机 Ollama',
                                                 'invalid':'无法读取本机模型列表','empty':'本机模型列表为空'}[status])
        if not _listed(client['model'],tags):raise ValueError('所选模型已不在本机列表')
    with db(True) as c:
        if 'expected' in a and a['expected']!=[engine.HOST['host'],engine.HOST['model']]:
            raise Conflict('其他窗口已切换部署，请重新检测')
        import outbox
        if outbox.has_work(c) or c.execute("select 1 from jobs where state in ('queued','running','pausing','stopping') limit 1").fetchone():
            raise Conflict('请先暂停正在执行的任务，再切换部署。未完成的任务仍需原宿主继续。')
        save_binding(client,a.get('language'))
        engine.HOST=client
    return public()

def alive():
    if STANDARD and sys.platform=="darwin":
        from macos import companion
        return companion.alive()
    if not STANDARD or sys.platform!='win32':return False
    import ctypes
    from ctypes import wintypes as wt
    api=ctypes.windll.kernel32
    event=api.OpenEventW
    event.argtypes=[wt.DWORD,wt.BOOL,wt.LPCWSTR];event.restype=wt.HANDLE
    handle=event(0x100000,False,r'Local\WritersRoom.DesktopCompanion.Transfer.v1')
    if not handle:return False
    api.CloseHandle(wt.HANDLE(handle))
    return True

def desk():
    if STANDARD and sys.platform=="darwin":
        from macos import companion
        return companion.desk(DATA)
    return dict(available=STANDARD and sys.platform=='win32' and EXE.is_file(),active=alive(),disabled=(DATA/'pet.disabled').exists())

def handle(op,a,local):
    if not local:raise ValueError('请在部署电脑上操作')
    if op=='deployment':return choices(a.get('currentOnly') is True)
    if op=='setDeployment':return bind(a)
    if op in ('agyHooks','agyToggle'):
        import agy_events
        h=engine.HOST['host']
        if op=='agyHooks':return agy_events.status(ROOT,DATA,h)
        if type(a.get('enabled')) is not bool:raise ValueError('请选择是否联动')
        return agy_events.toggle(ROOT,DATA,h,a['enabled'])
    if op=='deskState':return desk()
    if STANDARD and sys.platform=='darwin':
        from macos import companion
        return companion.handle(op,a,ROOT,DATA)
    if not desk()['available']:raise ValueError('请先打开 Windows 版写作室')
    if (DATA/'pet.disabled').exists() and op=='deskTransfer':raise ValueError('请先在桌宠设置中开启 Windows 悬浮窗')
    if op=='deskRecall' and not alive():return desk()
    args=[str(EXE),'--return' if op=='deskRecall' else '--detach' if a.get('drag') is True else '--show-desktop']
    proc=subprocess.Popen(args,cwd=EXE.parent,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL,creationflags=0x08000000)
    if op=='deskTransfer':
        for _ in range(75):
            if alive():break
            if proc.poll() is not None:break
            time.sleep(.04)
        if not alive():raise ValueError('未检测到桌面悬浮窗，请检查桌宠版本')
    return desk()
