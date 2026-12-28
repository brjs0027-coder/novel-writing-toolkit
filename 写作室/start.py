"""Run python start.py from any directory. Exposes the workstation on loopback only by default."""
import base64,io,json,os,argparse,secrets,socket,ipaddress,threading,time,webbrowser,sys,urllib.request
import http.client,hashlib
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import store,model,service,engine,voice_stt
from model import ROOT,DATA,enc
sys.path.insert(0,str(ROOT/'vendor'))
WEB=ROOT/'web'
LOCAL=secrets.token_urlsafe(32)
LAN=None
PAIR=''
EXPIRES=0
gate=threading.Lock()
class Workstation(ThreadingHTTPServer):
    # Winsock permits two live listeners on the same port with SO_REUSEADDR.
    # A second launcher must take the existing-instance path instead.
    allow_reuse_address=os.name!='nt'

def scope_id():
    # Accidental second-launch guard: same port and model may serve another library.
    return hashlib.sha256(os.fsencode(os.path.normcase(DATA))).hexdigest()

def set_running_language(port,language):
    """Change the matching instance only; use the same authenticated local API as the UI."""
    client=http.client.HTTPConnection('127.0.0.1',port,timeout=15)
    def post(op,payload,key=''):
        try:
            client.request('POST','/api/'+op,body=enc(payload).encode(),
                headers={'Origin':f'http://127.0.0.1:{port}','Content-Type':'application/json','X-Key':key})
            with client.getresponse() as r:
                if r.status!=200:raise ValueError()
                return json.loads(r.read(8192))
        finally:client.close()
    key=post('connect',{})['key']
    return post('deploymentLanguage',dict(scope=scope_id(),language=language,
                    expected=[engine.HOST['host'],engine.HOST['model']]),key)

def chat_request(port,host,action,ident=None,report=None,writing=False,browsers=None):
    """Agent-side helper. Open only the local running instance for this library."""
    def post(op,payload,key=''):
        client=http.client.HTTPConnection('127.0.0.1',port,timeout=12)
        try:
            client.request('POST','/api/'+op,body=enc(payload).encode(),
                headers={'Origin':f'http://127.0.0.1:{port}','Content-Type':'application/json','X-Key':key})
            with client.getresponse() as r:
                data=json.loads(r.read(6200000))
                if r.status!=200:raise ValueError(data.get('error') or '当前对话无法接手')
                return data
        finally:client.close()
    key=post('connect',{})['key']
    return post('writingBridge' if writing else 'writerBridge',dict(scope=scope_id(),host=host,action=action,id=ident,report=report,browsers=browsers),key)

def initial_page(raw,local):
    # Source tags are whitelisted. Set the locale before first paint, without an
    # extra request or inline scripts. The script applies browser overrides.
    from credit import stamp
    raw=stamp(raw)
    policy=service.language_policy(local)
    code=policy.get('manual',policy['default'])
    lang,title={'zh':('zh-CN','写作室'),'ja':('ja','執筆室'),'en':('en','Writing Room')}[code]
    root=(f'<html lang="{lang}" data-room-default="{policy["default"]}" '
          f'data-room-manual="{policy.get("manual","")}" data-room-source="{policy["source"]}">')
    raw=raw.replace(b'<html lang="zh-CN">',root.encode(),1)
    raw=raw.replace('<title>写作室</title>'.encode(),f'<title>{title}</title>'.encode(),1)
    return raw.replace(b'<body data-tab="paper">',b'<body data-tab="paper" style="visibility:hidden">',1)

def pairing(opened):
    global LAN,PAIR,EXPIRES
    with gate:
        if not opened:
            PAIR='';EXPIRES=0
            if LAN:
                LAN.shutdown();LAN.server_close();LAN=None
            return True
        import qrcode,qrcode.image.svg
        ips=socket.gethostbyname_ex(socket.gethostname())[2]
        for cidr in ('192.168.0.0/16','10.0.0.0/8','172.16.0.0/12'):
            found=[ip for ip in ips if ipaddress.ip_address(ip) in ipaddress.ip_network(cidr)]
            if found:break
        if not found:raise ValueError('请先连接家庭局域网')
        # Keep a working listener while rotating the code. Bind only the chosen private address.
        server=LAN if LAN and LAN.server_address[0]==found[0] else None
        if server is None:
            preferred=PORT+1 if PORT<65535 else 0
            try:
                server=Workstation((found[0],preferred),Handler)
            except OSError as error:
                # Windows may reserve or occupy the adjacent port. Ask the OS for a free port.
                import errno
                if not preferred or error.errno not in (errno.EADDRINUSE,errno.EACCES,10013,10048):raise
                server=Workstation((found[0],0),Handler)
        key=secrets.token_urlsafe(32)
        link='http://%s:%d/#'%server.server_address+key
        try:
            buf=io.BytesIO()
            qrcode.make(link,image_factory=qrcode.image.svg.SvgPathImage).save(buf)
            if server is not LAN:
                threading.Thread(target=server.serve_forever,daemon=True).start()
        except Exception:
            if server is not LAN:server.server_close()
            raise
        old=LAN
        LAN,PAIR,EXPIRES=server,key,time.time()+8*3600
        if old and old is not LAN:
            old.shutdown();old.server_close()
        return dict(url=link,code=base64.b64encode(buf.getvalue()).decode())
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def reply(self,obj,code=200,mime='application/json'):
        data=obj if isinstance(obj,bytes) else enc(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type',mime+(';charset=UTF-8' if mime!='image/png' else ''))
        self.send_header('Cache-Control','private,max-age=86400' if mime=='image/png' else 'no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        try:self.wfile.write(data)
        except (ConnectionError,BrokenPipeError):pass
    def valid(self):
        return self.headers.get('Host')=='%s:%d'%self.server.server_address
    def do_GET(self):
        if not self.valid():return self.reply({},403)
        name=self.path.split('?')[0].removeprefix('/') or 'index.html'
        if name=='ping' and self.server is main:return self.reply({'service':'xingjian-2','host':engine.binding()})
        allowed={'.js':'application/javascript','.html':'text/html','.css':'text/css','.png':'image/png','.svg':'image/svg+xml','.webmanifest':'application/manifest+json'}
        f=WEB/name
        if f.parent!=WEB or f.suffix not in allowed or not f.is_file() or f.resolve().parent!=WEB:return self.reply({},404)
        raw=f.read_bytes()
        if name=='index.html':raw=initial_page(raw,self.server is main)
        self.reply(raw,mime=allowed[f.suffix])
    def do_POST(self):
        if not self.valid() or self.headers.get('Origin')!='http://'+self.headers['Host']:return self.reply({},403)
        op=self.path.removeprefix('/api/')
        local=self.server is main
        key=self.headers.get('X-Key','')
        if op=='connect' and local:return self.reply({'key':LOCAL})
        if not key or not secrets.compare_digest(key,LOCAL if local else PAIR) or (not local and (self.server is not LAN or time.time()>EXPIRES)):return self.reply({'error':'连接已过期，请重新打开或扫码'},403)
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=64_000_000:raise ValueError('单次请求不得超过 64 MB')
            if op in ('voice-zh','voice-en','voice-ja'):
                if n>8388608:raise ValueError('录音不能超过 8 MB')
                clip=self.rfile.read(n)
                if len(clip)!=n:raise ValueError('录音不完整')
                return self.reply({'text':voice_stt.transcribe(clip,op[6:])})
            if op in ('voiceChat','studioChat','voiceOptions','intentPlan','intentRun') and n>262144:raise ValueError('对话请求过长')
            a=json.loads(self.rfile.read(n))
            if op in ('writerBridge','writingBridge'):
                if not local or a.get('scope')!=scope_id():return self.reply({},403)
                if op=='writingBridge':
                    import writing_bridge
                    return self.reply(writing_bridge.handle(a))
                import outbox
                return self.reply(outbox.writer_bridge(a))
            if op=='voiceOptions':return self.reply(voice_stt.availability())
            if op=='deploymentLanguage' and 'scope' in a and a['scope']!=scope_id():
                raise ValueError('当前端口属于其他书库')
            if local and op in ('pair','unpair'):return self.reply(pairing(op=='pair'))
            self.reply(service.api(op,a,local))
        except store.Conflict as e:self.reply({'error':str(e)},409)
        except (ValueError,KeyError,TypeError,IndexError,AttributeError) as e:self.reply({'error':str(e)[:250] or '参数错误'},400)
        except Exception as e:
            print('请求失败',type(e).__name__,flush=True)
            self.reply({'error':'无法完成操作，请检查文件和可用空间'},500)
def idle_check():
    while True:
        time.sleep(30)
        if EXPIRES and EXPIRES<time.time():pairing(False)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--silent',action='store_true')
    p.add_argument('--deploy',choices=['codex','antigravity','claude','ollama'])
    p.add_argument('--language',metavar='zh|en|ja',help='Preferred interface and Skill language from the deploying assistant')
    p.add_argument('--model')
    p.add_argument('--port',type=int,default=18746)
    p.add_argument('--writer-host',choices=['codex','antigravity','claude'],help='Local interactive host, without changing the deployment')
    p.add_argument('--current-chat',action='store_true',help='Use the deploying conversation for text tasks. Never start a separate model.')
    commands=p.add_mutually_exclusive_group()
    commands.add_argument('--writing-inbox',action='store_true',help='List text turns for the current conversation')
    commands.add_argument('--writing-take',type=int,metavar='ID',help='Claim a pending text turn')
    commands.add_argument('--writing-report',type=int,metavar='ID',help='Return one writing result via standard input')
    commands.add_argument('--writer-inbox',action='store_true',help="List submissions already assigned to this host's chat")
    p.add_argument('--writer-browser',action='append',choices=['internal','external'],
                   help='For --writer-take only. Repeat for each authorized browser available to this AI. The built-in browser is preferred.')
    commands.add_argument('--writer-take',type=int,metavar='ID',help='Claim one assigned batch')
    commands.add_argument('--writer-report',type=int,metavar='ID',help='Report progress with UTF-8 JSON on standard input')
    args=p.parse_args()
    if args.current_chat:
        if args.deploy not in ('codex','claude','antigravity') or args.model:p.error('--current-chat requires --deploy codex, claude or antigravity without --model')
        args.model=model.CHAT
    writing=args.writing_inbox or args.writing_take is not None or args.writing_report is not None
    if args.writer_browser and not args.writer_take:p.error('Use --writer-browser only with --writer-take')
    if writing or args.writer_host or args.writer_inbox or args.writer_take is not None or args.writer_report is not None:
        if not args.writer_host or args.deploy or args.model or args.language:p.error('Use --writer-host without --deploy, --model, or --language')
        try:
            if args.writing_inbox:res=chat_request(args.port,args.writer_host,'list',writing=True)
            elif args.writing_take:res=chat_request(args.port,args.writer_host,'take',args.writing_take,writing=True)
            elif args.writing_report:
                raw=sys.stdin.buffer.read(4200000)
                if len(raw)>=4200000:raise ValueError('对话请求过长')
                res=chat_request(args.port,args.writer_host,'report',args.writing_report,json.loads(raw.decode('utf-8-sig')),writing=True)
            elif args.writer_inbox:res=chat_request(args.port,args.writer_host,'list')
            elif args.writer_take:res=chat_request(args.port,args.writer_host,'take',args.writer_take,browsers=args.writer_browser)
            elif args.writer_report:
                raw=sys.stdin.buffer.read(265000)
                if len(raw)>=265000:raise ValueError('回执过长')
                res=chat_request(args.port,args.writer_host,'report',args.writer_report,json.loads(raw.decode('utf-8-sig')))
            else:p.error('Choose one writer command')
            sys.stdout.buffer.write(enc(res).encode('utf8')+b'\n')
        except (ValueError,KeyError,TypeError,AttributeError,OSError,http.client.HTTPException) as exc:
            sys.exit(str(exc))
        sys.exit(0)
    if args.model and not args.deploy:p.error('请指定 --deploy')
    service.deployment.SYSTEM_LANGUAGE=service.deployment.system_language()
    language=service.deployment.language_code(args.language if args.language is not None else os.getenv('XINGJIAN_LANGUAGE'))
    if args.language is not None and not language:p.error('--language zh | en | ja')
    engine.HOST=model.agent(args.deploy,args.model)
    PORT=args.port
    service.deployment.STANDARD=PORT==18746
    url=f'http://127.0.0.1:{PORT}/'
    try:main=Workstation(('127.0.0.1',PORT),Handler)
    except OSError:
        try:
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(url+'ping',timeout=2) as r:val=json.load(r)
        except Exception:val={}
        if val!={'service':'xingjian-2','host':engine.binding()}:sys.exit('端口已使用或旧部署仍在运行，请先关闭旧服务。')
        if language:
            try:
                applied=set_running_language(PORT,language)
                if applied.get('linkIssues'):print('请检查已联动的 Skill',flush=True)
            except (OSError,ValueError,KeyError,TypeError,http.client.HTTPException):
                sys.exit('无法更新运行中的部署语言，请检查当前书库与写作室版本。')
        if not args.silent:webbrowser.open(url)
        sys.exit()
    # An exclusive process lease is released by the OS even on power loss.
    lease=(DATA/'running.lock').open('a+b')
    try:
        if os.name=='nt':
            import msvcrt
            lease.seek(0);msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl
            fcntl.flock(lease,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except OSError:sys.exit('当前书库已由另一进程打开')
    if args.deploy or language or not (DATA/'host.json').exists():
        service.deployment.save_binding(engine.HOST,language)
    store.init()
    if (ROOT/'example.json').exists():
        with store.db(True) as c:
            if not c.execute('select 1 from books').fetchone():
                service.restore(c,json.loads((ROOT/'example.json').read_text('utf8')),True)
    if language or args.deploy:
        with store.db(True) as c:
            if service.sync_language(c,service.desktop_language()):print('请检查已联动的 Skill',flush=True)
    if PORT==18746 or os.getenv('XINGJIAN_DATA'):
        service.novel_library.start()
    for fn in [idle_check,engine.worker]:threading.Thread(target=fn,daemon=True).start()
    print('写作室',url,engine.HOST['label'],flush=True)
    if not args.silent:webbrowser.open(url)
    try:main.serve_forever()
    except KeyboardInterrupt:pass

