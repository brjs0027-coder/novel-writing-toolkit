"""One explicit transport per deployment. Manuscripts never choose endpoints."""
import json, os, re, shutil, subprocess, sys, tempfile, urllib.request
from pathlib import Path
ROOT=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
HOME=Path.home()
DATA=Path(os.environ.get("XINGJIAN_DATA",ROOT/"data")).resolve()
DATA.mkdir(exist_ok=True,parents=True)
def enc(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def locate(name,*fallback):
    found=shutil.which(name)
    if found:return found
    if sys.platform!='win32':
        candidates=[HOME/'.local/bin'/name,Path('/usr/local/bin')/name,Path('/opt/homebrew/bin')/name]
        if name=='codex':
            candidates.extend([os.getenv('CODEX_APP_RUNTIME_CLI_PATH'),Path('/Applications/Codex.app/Contents/Resources/codex'),HOME/'Applications/Codex.app/Contents/Resources/codex'])
        return next((str(p) for p in candidates if p and Path(p).is_absolute() and Path(p).is_file() and os.access(p,os.X_OK)),None)
    return next((str(f) for f in fallback if f and Path(f).is_file()),None)
def actor_for(host, model=''):
    """Return only the displayed companion. Never select a transport or a model here."""
    fixed={'codex':'GPT','openai':'GPT','claude':'Claude','gemini':'Gemini'}
    if host in fixed:return fixed[host]
    if host not in ('antigravity','ollama'):return 'Local'
    # Ignore the registry, owner and tag. A username or quantization tag may
    # itself contain a different model name (e.g. claude/qwen3:gpt).
    name=model.casefold().rsplit('/',1)[-1].partition(':')[0]
    for family,actor in (
        (r'(?:openai[-_.])?(?:gpt|chatgpt|codex)','GPT'),
        (r'(?:anthropic[-_.])?claude','Claude'),
        (r'(?:google[-_.])?gemini','Gemini'),
    ):
        if re.match(family+r'(?=$|[-_.0-9])',name):return actor
    return 'Gemini' if host=='antigravity' else 'Local'
CHAT='@chat'
def is_chat(spec):
    return spec.get('host') in ('codex','claude','antigravity') and spec.get('model')==CHAT

def available(spec):
    return is_chat(spec) or bool(spec.get('exe'))

def agent(host=None,model=None):
    cfg=DATA/'host.json'
    old=ROOT.parent/'work'/'deployment.json'
    defaults=json.loads((cfg if cfg.exists() else old).read_text('utf-8-sig')) if cfg.exists() or old.exists() else {}
    default='claude' if os.getenv('CLAUDECODE') else 'antigravity' if os.getenv('AGY_SESSION_ID') else 'codex'
    h=host or defaults.get('host',default)
    m=model if model is not None else '' if host else defaults.get('model','')
    if m and not (h in ('codex','antigravity','claude') and m==CHAT) and not re.fullmatch(r'[\w./:-]{1,100}',m):raise ValueError('无效模型名')
    if h=='ollama' and not m:raise ValueError('请指定已安装的本地模型')
    exe,label={
        'codex':(locate('codex',os.getenv('CODEX_APP_RUNTIME_CLI_PATH'),*sorted(Path('C:/Program Files/WindowsApps').glob('OpenAI.Codex_*_x64*/app/resources/codex.exe'),reverse=True)),'Codex'),
        'claude':(locate('claude',HOME/'.local/bin/claude.exe'),'Claude'),
        'antigravity':(locate('agy',os.getenv('ANTIGRAVITY_CLI_PATH'),HOME/'.local/bin/agy.exe',HOME/'AppData/Local/Programs/Antigravity/bin/agy.exe'),'反重力'),
        'ollama':('loopback','Ollama')
    }[h]
    return dict(host=h,model=m,exe=exe,actor=actor_for(h,m),label=label)
def skills():
    import skill_catalog
    return skill_catalog.paths(DATA)

def submit_to_author_host(spec,prompt):
    """The installed authoring agent owns browser tools and site permissions.
    A plain local text endpoint cannot operate a website.
    """
    if is_chat(spec):raise ValueError('请从部署聊天接手投稿')
    if spec['host'] not in ('codex','claude','antigravity'):
        raise ValueError('当前 AI 只能处理文本，投稿需要能使用浏览器的 AI。')
    return _invoke(spec,prompt,author_task=True)

def run(spec,prompt):
    if is_chat(spec):
        import writing_bridge
        return writing_bridge.request(spec,prompt)
    return _invoke(spec,prompt,author_task=False)

def _invoke(spec,prompt,author_task=False):
    h,m=spec['host'],spec['model']
    if h=='ollama':
        data=enc(dict(model=m,messages=[dict(role="user",content=prompt)],format="json",stream=False,options={"num_predict":8192})).encode()
        req=urllib.request.Request('http://127.0.0.1:11434/api/chat',data,{'Content-Type':'application/json'})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=720) as resp:r=json.load(resp)
        return r['message']['content'],dict(input_tokens=r.get('prompt_eval_count'),output_tokens=r.get('eval_count'))
    if not spec['exe']:raise ValueError('部署宿主未安装。请在电脑端安装或指定正确部署。')
    with tempfile.TemporaryDirectory(prefix='xj-') as tmp:
        dest=Path(tmp)/'reply.txt'
        cmd=[spec['exe']]
        if author_task and h=='codex':
            # Keep the host's own browser connectors and normal permissions.
            cmd+=['exec','--no-subagents','--no-read-memories','--ephemeral',
                  '--skip-git-repo-check','-s','read-only','--disable','shell_tool','--json','-o',str(dest)]
        elif author_task and h=='claude':
            cmd+=['-p','--no-session-persistence','--output-format','json','--disable-slash-commands',
                  '--disallowedTools','Bash,Write,Edit,Read,Glob,Grep,Agent,WebFetch']
        elif h=='codex':
            cmd+=['exec','--no-subagents','--ignore-user-config','--no-read-memories',
                  '-c','skills.include_instructions=false','-c','skills.bundled.enabled=false','--ephemeral','--skip-git-repo-check','-s','read-only','--json','-o',str(dest),'-c','model_reasoning_effort="low"','--disable','shell_tool']
        elif h=='claude':cmd+=['-p','--tools','','--disable-slash-commands','--no-session-persistence','--output-format','json']
        elif h=='antigravity':
            if not author_task:
                # Session only. Text work cannot use the browser, local files or other connectors.
                deny=[name+'(*)' for name in ('command','read_file','write_file','read_url','execute_url','mcp')]
                cmd+=['--settings',enc({'permissions':{'deny':deny}})]
            cmd+=['--sandbox','--disable-slash-commands','--input-format','stream-json','--output-format','stream-json','-p','']
            prompt=enc({'event':'user','message':{'role':'user','content':prompt}})+'\n'
        else:raise ValueError('未知部署')
        if m:cmd+=['--model',m]
        if h=='codex':cmd+=['-']
        p=subprocess.run(cmd,input=prompt.encode(),cwd=tmp,capture_output=True,timeout=720,creationflags=0x08000000 if sys.platform=='win32' else 0)
        stdout=p.stdout.decode('utf-8','replace')
        if p.returncode:
            why=p.stderr.decode('utf-8','replace') or stdout
            if os.getenv('XINGJIAN_DEBUG'):print(why[-500:],flush=True)
            raise ValueError(f"{spec['label']} 调用失败（{p.returncode}）。请检查登录、网络、模型名称和额度。")
        usage={}
        if h=='claude':
            a=json.loads(stdout)
            if a.get('is_error'):raise ValueError('Claude 拒绝请求或额度不可用')
            text,usage=a['result'],a.get('usage') or {}
        else:
            events=[json.loads(s) for s in stdout.splitlines() if s.startswith('{')]
            if h=='codex':
                if not dest.exists():raise ValueError('宿主未返回完整结果')
                text=dest.read_text('utf-8')
                for ev in events:
                    if ev.get('type')=='turn.completed':usage=ev.get('usage') or {}
            else:
                z=next((e['result'] for e in reversed(events) if e.get('event')=='result'),{})
                text=z.get('response','')
        return text,{k:v for k,v in usage.items() if k in ('input_tokens','output_tokens','cached_input_tokens')}

def structured(s):
    s=s.strip().strip('\ufeff')
    fence=chr(96)*3
    if s.startswith(fence):s=s[s.find('\n')+1:].rsplit(fence,1)[0]
    obj=json.loads(s)
    if not isinstance(obj,dict):raise ValueError('输出应为 JSON 对象')
    return obj

