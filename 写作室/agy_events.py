"""Opt-in bridge for native Antigravity App/CLI hooks. No input or transcript storage."""
import json
import os
from pathlib import Path
import re
import tempfile
import threading
import time


NAMESPACE = 'xingjian-writing-companion'
EVENT = 'agy-event.json'
_LOCK = threading.RLock()
_BAD = '反重力 Hooks 配置格式异常，已保留原文件。'
_CONFLICT = '反重力中已有不同的同名连接，未覆盖原配置。'


def _path(home):
    base = Path.home() if home is None else Path(home)
    path = base / '.gemini' / 'config' / 'hooks.json'
    for target in (path, path.parent, path.parent.parent):
        if target.is_symlink() or getattr(target, 'is_junction', lambda: False)():
            raise ValueError('反重力 Hooks 使用了链接路径，无法安全修改。')
    return path


def _hook(root, data):
    exe = Path(root).absolute() / 'desktop' / '桌宠.exe'
    data = Path(data).absolute()
    # cmd.exe /c strips the first/last quotes on some multi-argument commands.
    # Prefix with @ to keep the quotes and prevent environment interpolation.
    for item in (exe, data):
        if str(item).startswith('\\\\') or re.search(r'["%!&|<>^\x00-\x1f]', str(item)):
            raise ValueError('请使用不含命令行特殊字符的本机安装目录。')
    cmd = f'@"{exe}" --agy-event "{data}"'
    return exe, {event: [dict(type='command', command=cmd, timeout=2)]
                 for event in ('PreInvocation', 'Stop')}


def _bytes(path):
    try:
        with path.open('rb') as f:
            raw = f.read(2_000_001)
            if len(raw) > 2_000_000:
                raise ValueError('反重力 Hooks 配置过大，已保留原文件。')
            return raw
    except FileNotFoundError:
        return None


def _object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError(_BAD)
    return obj


def _reject(_):
    raise ValueError(_BAD)


def _load(path, expected):
    raw = _bytes(path)
    try:
        text = raw.decode('utf-8-sig') if raw is not None else '{}'
        cfg = json.loads(text, object_pairs_hook=_object, parse_constant=_reject)
    except (ValueError, RecursionError):
        raise ValueError(_BAD) from None
    if not isinstance(cfg, dict):
        raise ValueError(_BAD)
    if NAMESPACE in cfg:
        own = cfg[NAMESPACE]
        if not isinstance(own, dict) or type(own.get('enabled', True)) is not bool or (
                {k: v for k, v in own.items() if k != 'enabled'} != expected):
            raise ValueError(_CONFLICT)
    return raw, text, cfg


def _without_own(text):
    """Remove just our top-level key and a comma, preserving other bytes."""
    dec = json.JSONDecoder()
    pos = text.index('{') + 1
    previous = None
    while True:
        start = re.compile(r'\s*').match(text, pos).end()
        name, pos = dec.raw_decode(text, start)
        pos = re.compile(r'\s*:\s*').match(text, pos).end()
        _, end = dec.raw_decode(text, pos)
        comma = re.compile(r'\s*').match(text, end).end()
        if name == NAMESPACE:
            if text[comma] == ',':
                return text[:start] + text[comma+1:]
            return text[:start if previous is None else previous] + text[end:]
        previous = comma
        pos = comma + 1


def _commit(path, old, text):
    bom = b'\xef\xbb\xbf' if old and old.startswith(b'\xef\xbb\xbf') else b''
    content = bom + text.encode('utf-8')
    if len(content) > 2_000_000:
        raise ValueError('反重力 Hooks 配置过大，已保留原文件。')
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.xingjian-', delete=False) as f:
            tmp = Path(f.name)
            f.write(content)
            f.flush()
            os.fsync(f.fileno())
        if _bytes(path) != old:
            raise ValueError('反重力 Hooks 正在变动，请重试。')
        if old is None and os.name == 'nt':
            tmp.rename(path)  # refuse a concurrently created config
        else:
            os.replace(tmp, path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def _state(file):
    if file.is_symlink():
        raise ValueError('桌宠事件路径异常。')
    if not file.exists():
        return None
    try:
        with file.open('rb') as f:
            value = json.loads(f.read(128))
        if (not isinstance(value, dict) or set(value) != {'action','until'} or
                value['action'] not in ('read','write','done') or type(value['until']) is not int):
            raise ValueError
        return value
    except (ValueError, RecursionError):
        raise ValueError('桌宠事件文件格式异常。') from None


def activity(data, host):
    """Return only a live action. No file access on unrelated deployments."""
    if host != 'antigravity':
        return None
    try:
        value = _state(Path(data) / EVENT)
        now = time.time()
        if value and now < value['until'] <= now + (6 if value['action'] == 'done' else 181):
            return value
    except (OSError, ValueError):
        pass
    return None


def status(root, data, host, *, home=None):
    """Read-only. Even on another host a registered bridge can be disconnected."""
    try:
        with _LOCK:
            exe, expected = _hook(root, data)
            _, _, cfg = _load(_path(home), expected)
            registered = NAMESPACE in cfg
            active = registered and cfg[NAMESPACE].get('enabled', True)
            if host != 'antigravity':
                reason = '已暂停，请切换到反重力部署。' if registered else '请先部署到反重力。'
            elif os.name != 'nt' or not exe.is_file():
                reason = '需要 Windows 桌宠程序。'
            elif registered and not active:
                reason = '此连接已被反重力停用。可断开后重新连接。'
            elif registered and not _state(Path(data) / EVENT):
                reason = '连接状态缺失，请断开后重新连接。'
            else:
                reason = ''
            return dict(enabled=registered, supported=registered or not reason, reason=reason)
    except (OSError, ValueError) as e:
        return dict(enabled=False, supported=False,
                    reason=str(e) if isinstance(e, ValueError) else '无法读取反重力 Hooks 配置。')


def toggle(root, data, host, enabled, *, home=None):
    """Only called on explicit local opt-in/out. Never touch a foreign namespace."""
    if type(enabled) is not bool:
        raise ValueError('请指定连接或断开。')
    if enabled and host != 'antigravity':
        raise ValueError('请先部署到反重力。')
    file = Path(data) / EVENT
    try:
        with _LOCK:
            exe, expected = _hook(root, data)
            path = _path(home)
            old, text, cfg = _load(path, expected)
            own = NAMESPACE in cfg
            if enabled:
                if os.name != 'nt' or not exe.is_file():
                    raise ValueError('需要 Windows 桌宠程序。')
                if own and cfg[NAMESPACE].get('enabled', True) and _state(file):
                    return status(root, data, host, home=home)
                if own:
                    text = _without_own(text)
                    del cfg[NAMESPACE]
                index = text.index('{') + 1
                item = json.dumps({NAMESPACE: expected}, ensure_ascii=False)[1:-1]
                text = text[:index] + item + (',' if cfg else '') + text[index:]
                # The inactive state doubles as an opt-in marker. A callback
                # may only replace this file, never recreate it after opt-out.
                created = _state(file) is None
                if created:
                    with file.open('xb') as f:
                        f.write(b'{"action":"done","until":0}')
                try:
                    _commit(path, old, text)
                except Exception:
                    if created:
                        file.unlink(missing_ok=True)
                    raise
            else:
                if own:
                    _commit(path, old, _without_own(text))
                if _state(file):
                    file.unlink(missing_ok=True)
            return status(root, data, host, home=home)
    except OSError:
        raise ValueError('无法更新连接，请检查反重力和写作室目录是否可写。') from None

