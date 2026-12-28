"""Short-lived text-only turns for an explicitly selected interactive host.

A normal deployment still runs the configured client. In current-chat mode
only an agent running on this computer can retrieve a turn and return JSON.
Publishing is a separate protocol with its own permissions and receipts.
"""
import json
import secrets
import threading
import time

from store import Conflict, db, enc

_lock=threading.Condition()
_pending={}
LIMIT=660
LOST='此轮写作请求已结束，请读取当前请求。'
TIMEOUT='当前聊天没有接手。回到部署写作室的 AI 聊天，再继续这一步。'


def check_job(job):
    if job is None:return
    import engine
    with db() as c:
        v=engine.job(c,job)
        if v['state'] not in ('running','pausing'):raise Conflict(LOST)
        engine.checkrev(c,v)


def request(spec,prompt,job=None):
    if not isinstance(prompt,str) or len(prompt)>900000:raise ValueError('对话请求过长')
    deadline=time.monotonic()+LIMIT
    ident=secrets.randbelow(2**48-1)+1
    item=dict(id=ident,host=spec['host'],job=job,chars=len(prompt),prompt=prompt,deadline=deadline)
    with _lock:
        if len(_pending)>=8 or ident in _pending:raise Conflict('请等当前 AI 任务结束后再聊本段')
        _pending[ident]=item
        _lock.notify_all()
    try:
        while True:
            check_job(job)
            with _lock:
                if 'reply' in item:return item['reply'],dict(currentChat=True)
                if 'error' in item:raise ValueError(item['error'])
                remaining=deadline-time.monotonic()
                if remaining<=0:raise ValueError(TIMEOUT)
                _lock.wait(min(remaining,1.0 if job is not None else 5.0))
    finally:
        with _lock:_pending.pop(ident,None)


def handle(a):
    import engine,model
    host=engine.HOST
    if not model.is_chat(host) or a.get('host')!=host['host']:raise Conflict('宿主已更新，请重新打开页面')
    op=a['action']
    with _lock:
        now=time.monotonic()
        ready={i:t for i,t in _pending.items() if t['host']==host['host'] and now<t['deadline']
               and 'reply' not in t and 'error' not in t}
        if op=='list':
            return [dict(id=t['id'],job=t['job'],chars=t['chars'],claimed='ticket' in t,
                         seconds=max(0,int(t['deadline']-now))) for t in ready.values()]
        ident=a['id']
        if type(ident)!=int or ident not in ready:raise Conflict(LOST)
        item=ready[ident]
        if op=='take' and 'ticket' not in item:
            item['ticket']=secrets.token_urlsafe(24)
            return {k:item[k] for k in ('id','job','prompt','ticket')}
        if op!='report' or 'ticket' not in item:raise Conflict(LOST)
        payload=a.get('report')
        if not isinstance(payload,dict) or not isinstance(payload.get('ticket'),str) or not secrets.compare_digest(
                item['ticket'].encode(),payload['ticket'].encode()):raise Conflict(LOST)
        if isinstance(payload.get('error'),str) and payload['error'].strip():
            item['error']=payload['error'].strip()[:180]
        elif isinstance(payload.get('reply'),dict):
            raw=enc(payload['reply'])
            if len(raw)>700000:raise ValueError('对话请求过长')
            raw.encode('utf8')
            item['reply']=raw
        else:raise ValueError('请检查任务内容和长度')
        _lock.notify_all()
        return dict(id=ident,received=True)
