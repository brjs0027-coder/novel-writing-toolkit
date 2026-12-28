"""No client, transcript, model or existing hook file is used by this test."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import agy_events as bridge


def compile_callback(root):
    framework = Path(os.environ['WINDIR']) / 'Microsoft.NET'
    csc = next(framework / arch / 'v4.0.30319/csc.exe' for arch in ['Framework64','Framework']
               if (framework / arch / 'v4.0.30319/csc.exe').is_file())
    sources = sorted((ROOT / 'desktop').glob('*.cs'))
    assert 'AgEvent.Run(args)' in (ROOT / 'desktop/Program.cs').read_text('utf-8-sig')
    exe = root / 'desktop/桌宠.exe'
    exe.parent.mkdir()
    subprocess.run([str(csc),'/nologo','/target:winexe','/codepage:65001','/utf8output',
                    '/reference:System.Web.Extensions.dll','/reference:System.Drawing.dll',
                    '/reference:System.Windows.Forms.dll',f'/out:{exe}',*map(str,sources)],
                   cwd=root,check=True,timeout=25)
    return exe


def require_error(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('operation was expected to fail')


def verify(tmp):
    home = tmp / 'isolated-home'
    root = tmp / '写作室 (preview)'
    data = tmp / '临时 data'
    for folder in (home, root, data):
        folder.mkdir()
    assert home.is_relative_to(tmp)
    cfg = home / '.gemini/config/hooks.json'
    state = data / 'agy-event.json'
    host = data / 'host.json'
    host.write_text('{"host":"antigravity","model":"fixture"}','utf8')
    assert bridge._path(home).is_relative_to(tmp)
    status = lambda: bridge.status(root, data, 'antigravity', home=home)
    def set_bridge(value, deployment='antigravity'):
        return bridge.toggle(root, data, deployment, value, home=home)
    def activity():
        return bridge.activity(data,'antigravity')

    assert not status()['supported'] and not cfg.exists()
    if os.name != 'nt':
        print('SKIP native Windows callback')
        return
    exe = compile_callback(root)
    assert status()['supported'] and not status()['enabled']
    require_error(lambda: set_bridge(True,'claude'))
    require_error(lambda: set_bridge(1))
    assert not state.exists() and not cfg.exists()
    cfg.parent.mkdir(parents=True)
    original = b'\xef\xbb\xbf{\r\n  "other": {"Stop": [{"command":"my-callback","timeout":3}]},\r\n  "z":{}}\r\n'
    for malformed in [b'not JSON',b'[]',b'{"old":{},"old":{}}',
                      json.dumps({bridge.NAMESPACE:{'Stop':[]}}).encode()]:
        cfg.write_bytes(malformed)
        assert not status()['supported']
        require_error(lambda: set_bridge(True))
        require_error(lambda: set_bridge(False))
        assert cfg.read_bytes() == malformed and not state.exists()
    cfg.write_bytes(original)
    with patch.object(bridge.os,'replace',side_effect=PermissionError):
        require_error(lambda: set_bridge(True))
        assert cfg.read_bytes() == original and not state.exists()
    assert set_bridge(True)['enabled']
    assert not activity()
    first = cfg.read_bytes()
    assert set_bridge(True)['enabled'] and cfg.read_bytes() == first
    configuration = json.loads(first)
    ours = configuration.pop(bridge.NAMESPACE)
    assert configuration == json.loads(original)
    assert set(ours) == {'PreInvocation','Stop'}
    assert ours['PreInvocation'] == ours['Stop']
    command = ours['PreInvocation'][0]['command']
    assert command == f'@"{exe}" --agy-event "{data}"'
    assert ours['PreInvocation'][0]['timeout'] == 2
    print('PASS opt-in and fail-safe config preservation')


    def emit(event='PreInvocation', prompt='续写小说正文', raw=None, **kwargs):
        payload = dict(hookEventName=event, lastUserInput=prompt, modelName='private-name',
                       conversationId='private-secret',rootConversationId='private-secret',
                       transcriptPath='never-open-this-transcript',fullyIdle=True,
                       terminationReason='NO_TOOL_CALL')
        payload.update(kwargs)
        # Exercise the exact native Windows shell command including spaces,
        # non-ASCII names, a redirected pipe and the winexe subsystem.
        actual = subprocess.run('cmd.exe /d /c ' + command,
                                input=raw if raw is not None else json.dumps(payload,ensure_ascii=False).encode(),
                                cwd=tmp,capture_output=True,check=True,timeout=4,
                                env={**os.environ,'USERPROFILE':str(home),'HOME':str(home)})
        assert actual.stdout.strip() == b'{}' and not actual.stderr, actual
        if state.is_file():
            value = json.loads(state.read_bytes())
            assert set(value) == {'action','until'}
            assert type(value['until']) is int and value['action'] in ('write','read','done')
            assert not list(data.glob('*.tmp'))
        return activity()

    assert emit()['action'] == 'write'
    assert bridge.activity(data, 'claude') is None
    assert emit(prompt='请批改小说正文，找出动机不明的段落')['action'] == 'read'
    assert emit(prompt='Proofread this passage')['action'] == 'read'
    before = state.read_bytes()
    for opts in [dict(raw=b'{'),dict(raw=b'[' + b' ' * (2*1024*1024) + b']'),
                 dict(event='Stop',fullyIdle=False),dict(event='PostInvocation'),
                 dict(rootConversationId='parent')]:
        emit(**opts)
        assert state.read_bytes() == before
    assert emit('Stop')['action'] == 'done'
    assert emit(prompt='请改写这一段，再审阅')['action'] == 'write'
    assert emit('Stop',terminationReason='USER_CANCELED') is None
    assert emit()['action'] == 'write'
    assert emit('Stop',terminationReason='ERROR',error='secret') is None
    assert emit()['action'] == 'write'
    host.write_text('{"host":"claude"}','utf8')
    before = state.read_bytes()
    emit(prompt='请审阅')
    assert state.read_bytes() == before
    state.write_text('{"action":"write","until":1}','utf8')
    assert not activity()
    state.write_text(json.dumps({'action':'read','until':int(time.time())+3600}),'utf8')
    assert not activity()
    print('PASS isolated native callback, UTF-8, host, expiry, subagent and cancellation')
    assert not set_bridge(False,'claude')['enabled']
    assert cfg.read_bytes() == original and not state.exists()
    host.write_text('{"host":"antigravity"}','utf8')
    emit()
    assert not state.exists()
    cfg.unlink()
    assert set_bridge(True)['enabled']
    assert not set_bridge(False)['enabled'] and cfg.read_text('utf8') == '{}'
    assert not set_bridge(False)['enabled']
    print('PASS disconnect, stale callback cannot recreate opt-in, byte-exact restore')

    # Now exercise the local API and both status consumers against this same
    # isolated executable and a disposable, empty database. No model requests.
    with patch.dict(os.environ, XINGJIAN_DATA=str(data), USERPROFILE=str(home)), \
            patch.object(Path, 'home', return_value=home):
        import deployment, engine, service, store
        assert deployment.DATA == data == store.DB.parent
        assert bridge._path(None) == cfg
        store.init()
        with patch.object(deployment,'ROOT',root):
            assert engine.HOST['host']=='antigravity'
            require_error(lambda: service.api('agyToggle',{'enabled':True},False))
            require_error(lambda: service.api('agyHooks',{},False))
            assert service.api('agyToggle',{'enabled':True})['enabled']
            assert service.api('agyHooks',{})['enabled']
            emit(prompt='请校对这个段落')
            pet = service.api('pet',{})
            assert pet['state']=='running' and pet['stage']=='review', pet
            assert service.api('companionState',{},False)['external']['action']=='read'
            emit('Stop')
            assert service.api('pet',{})['state']=='done'
            assert not service.api('agyToggle',{'enabled':False})['enabled']
            assert service.api('pet',{})['state']=='idle'
            assert cfg.read_text('utf8')=='{}'
    print('PASS local-only switch, desktop and Web status through the real service')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='xj-bridge-') as folder:
        with patch.object(Path, 'home', side_effect=AssertionError('real home forbidden')):
            # Never invoke a real client or use the default home in this test.
            verify(Path(folder))

