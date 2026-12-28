"""Offline audio transcription. The caller must check local/pairing auth first.

No downloads or user-provided filenames. An operator may point the launcher at
an existing local faster-whisper folder or whisper.cpp model using environment
variables. Otherwise Windows can use its installed desktop recognizer.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import wave
from pathlib import Path

_MAX_BYTES = 8 * 1024 * 1024
_SECONDS = 60
_RATE = 16000
_LIMIT = _SECONDS * _RATE * 2
_FLAGS = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
_busy = threading.BoundedSemaphore(1)
_LANGS = ('zh', 'en', 'ja')


def _path(name, fallback=None, directory=False):
    raw = os.getenv(name) or fallback
    if not raw:
        return ''
    path = Path(raw)
    if not path.is_absolute() or str(path).startswith(('\\\\', '//')):
        return ''
    try:
        ok = path.is_dir() if directory else path.is_file() and os.access(path, os.X_OK)
        return str(path) if ok else ''
    except OSError:
        return ''


def _ffmpeg():
    return _path('XINGJIAN_FFMPEG', shutil.which('ffmpeg'))


def _powershell():
    if os.name == 'nt':
        p = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32/WindowsPowerShell/v1.0/powershell.exe'
        if p.is_file():
            return str(p)
    return ''


def _installed():
    if not _powershell():
        return []
    import winreg
    langs = set()
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Speech\Recognizers\Tokens') as key:
            for i in range(winreg.QueryInfoKey(key)[0]):
                try:
                    name = winreg.EnumKey(key, i)
                    with winreg.OpenKey(key, name + r'\Attributes') as attrs:
                        codes = winreg.QueryValueEx(attrs, 'Language')[0]
                        for code in codes.split(';'):
                            lang = {4: 'zh', 9: 'en', 17: 'ja'}.get(int(code, 16) & 0x3ff)
                            if lang:
                                langs.add(lang)
                except (OSError, ValueError, AttributeError):
                    continue
    except OSError:
        pass
    return [x for x in _LANGS if x in langs]


def _python():
    return _path('XINGJIAN_ASR_PYTHON', None if getattr(sys, 'frozen', False) else sys.executable)


def _whisper_cli():
    return _path('XINGJIAN_WHISPER_CLI', shutil.which('whisper-cli'))


def availability():
    """Only report capabilities, never the computer's folder names or model path."""
    model = os.getenv('XINGJIAN_ASR_MODEL', '').strip()
    engine = ''
    langs = []
    if model:
        p = Path(model)
        # A broken explicit selection must not fall back to another recognizer.
        if p.is_absolute() and not str(p).startswith(('\\\\', '//')):
            if p.is_file() and _whisper_cli():
                engine = 'whisper.cpp'
                langs = ['en'] if '.en.' in p.name.lower() else list(_LANGS)
            elif all((p / n).is_file() for n in ('model.bin', 'config.json', 'tokenizer.json')) and _python():
                lib = os.getenv('XINGJIAN_ASR_LIB')
                cuda = os.getenv('XINGJIAN_ASR_CUDA')
                if ((not lib or (_path('XINGJIAN_ASR_LIB', directory=True)
                                 and (Path(lib) / 'faster_whisper/__init__.py').is_file()))
                        and (not cuda or _path('XINGJIAN_ASR_CUDA', directory=True))):
                    engine = 'faster-whisper'
                    langs = ['en'] if p.name.lower().endswith('.en') else list(_LANGS)
    elif os.getenv('XINGJIAN_ASR_DISABLED') != '1':
        langs = _installed()
        if langs:
            engine = 'sapi'
    if os.getenv('XINGJIAN_ASR_DISABLED') == '1':
        engine, langs = '', []
    return dict(available=bool(langs), engine=engine, languages=langs,
                compressed=bool(langs and _ffmpeg()), maxBytes=_MAX_BYTES, maxSeconds=_SECONDS)


def _raw_wav(audio):
    try:
        with wave.open(io.BytesIO(audio), 'rb') as w:
            if w.getparams()[:3] != (1, 2, _RATE):
                return None
            if w.getnframes() * 2 > _LIMIT:
                raise ValueError('请把录音控制在 60 秒以内')
            data = w.readframes(w.getnframes())
            if len(data) != w.getnframes() * 2:
                raise ValueError('录音不完整，请重新录制')
            return data
    except (wave.Error, EOFError, struct.error, OverflowError):
        return None


def _wav(pcm):
    data = io.BytesIO()
    with wave.open(data, 'wb') as w:
        w.setparams((1, 2, _RATE, 0, 'NONE', 'NONE'))
        w.writeframes(pcm)
    return data.getvalue()


def _format(buf):
    if buf[:4] == b'RIFF' and buf[8:12] == b'WAVE':
        return 'wav'
    if buf[:4] == b'\x1a\x45\xdf\xa3':
        return 'matroska'
    if buf[:4] == b'OggS':
        return 'ogg'
    if buf[4:8] == b'ftyp':
        return 'mov'
    if buf[:4] == b'fLaC':
        return 'flac'
    if buf[:3] == b'ID3':
        return 'mp3'
    if buf[0] == 255 and (buf[1] & 224) == 224:
        return 'aac' if not (buf[1] & 6) else 'mp3'
    if buf.startswith(b'#!AMR'):
        return 'amr'
    raise ValueError('录音格式不受支持，请使用 WAV、M4A、MP3 或 WebM')


def _pcm(audio):
    if not isinstance(audio, bytes) or len(audio) < 16 or len(audio) > _MAX_BYTES:
        raise ValueError('录音为空或超过 8 MB')
    fmt = _format(audio)
    data = _raw_wav(audio) if fmt == 'wav' else None
    if data is None:
        ff = _ffmpeg()
        if not ff:
            raise ValueError('本机只可识别 16 kHz、16 位单声道 WAV 录音')
        # Explicit demuxer, no file/network protocols or playlists. A bounded
        # seekable pipe handles iPhone audio whose moov follows the media.
        cmd = [ff, '-nostdin', '-v', 'error', '-max_alloc', '33554432',
               '-threads', '1', '-protocol_whitelist', 'pipe,cache', '-f', fmt]
        if fmt == 'mov':
            cmd += ['-read_ahead_limit', str(_MAX_BYTES), '-i', 'cache:pipe:0']
        else:
            cmd += ['-i', 'pipe:0']
        cmd += ['-map', '0:a:0', '-t', str(_SECONDS + 1), '-ac', '1',
                '-ar', str(_RATE), '-f', 's16le', 'pipe:1']
        proc = subprocess.run(cmd, input=audio, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, timeout=15, creationflags=_FLAGS)
        if proc.returncode:
            raise ValueError('无法解码录音，请重新录制')
        data = proc.stdout
    if len(data) > _LIMIT:
        raise ValueError('请把录音控制在 60 秒以内')
    if len(data) < _RATE // 2 or len(data) % 2:
        raise ValueError('录音太短，请重新录制')
    if not any(abs(value) >= 90 for value in memoryview(data).cast('h')):
        raise ValueError('录音中没有检测到声音')
    return data


_SAPI = r"""$ErrorActionPreference="Stop"
[Console]::OutputEncoding=New-Object System.Text.UTF8Encoding($false)
Add-Type -AssemblyName System.Speech
$id=$env:XJ_SPEECH_LANG
$rec=[System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers()|Where-Object {$_.Culture.TwoLetterISOLanguageName -eq $id}|Select-Object -First 1
if(!$rec){exit 33}
$engine=New-Object System.Speech.Recognition.SpeechRecognitionEngine($rec)
$stream=New-Object System.IO.MemoryStream
try {
 [Console]::OpenStandardInput().CopyTo($stream)
 $stream.Position=0
 $engine.LoadGrammar((New-Object System.Speech.Recognition.DictationGrammar))
 $engine.SetInputToWaveStream($stream)
 $engine.EndSilenceTimeout=[TimeSpan]::FromMilliseconds(550)
 for($i=0;$i -lt 120;$i++){
  $line=$engine.Recognize([TimeSpan]::FromSeconds(8))
  if(!$line){break}
  [Console]::WriteLine($line.Text)
  if($engine.AudioState -eq [System.Speech.Recognition.AudioState]::Stopped){break}
 }
} finally {$engine.Dispose();$stream.Dispose()}"""


def _windows(data, lang):
    proc = subprocess.run([_powershell(), '-NoLogo', '-NoProfile', '-NonInteractive', '-Command', _SAPI],
                          input=_wav(data), env=dict(os.environ, XJ_SPEECH_LANG=lang),
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                          timeout=90, creationflags=_FLAGS)
    if proc.returncode:
        raise ValueError('Windows 语音识别不可用，请检查本机语言包')
    return (' ' if lang == 'en' else '').join(proc.stdout.decode('utf-8').splitlines())


def _cpp(data, lang):
    with tempfile.TemporaryDirectory(prefix='xj-speech-') as folder:
        src = Path(folder) / 'input.wav'
        src.write_bytes(_wav(data))
        dest = Path(folder) / 'text'
        command = [_whisper_cli(), '-m', os.environ['XINGJIAN_ASR_MODEL'], '-f', str(src),
                   '-l', lang, '-otxt', '-of', str(dest), '-nt', '-t', '4']
        result = subprocess.run(command, cwd=folder, stdin=subprocess.DEVNULL,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                timeout=180, creationflags=_FLAGS)
        if result.returncode or not dest.with_suffix('.txt').is_file():
            raise ValueError('本机 whisper.cpp 未能完成转写')
        return dest.with_suffix('.txt').read_text('utf-8-sig').strip()

# The optional model is never downloaded. Frames travel only over anonymous
# pipes. Reuse the local model for a minute between adjacent paragraphs.
_WORKER = r"""
import sys, os, json
lib=os.getenv("XINGJIAN_ASR_LIB")
if lib:
    sys.path.insert(0,lib)
cuda=os.getenv("XINGJIAN_ASR_CUDA")
if cuda:
    os.environ["PATH"]=cuda+os.pathsep+os.environ.get("PATH","")
    if os.name=="nt":
        dll=os.add_dll_directory(cuda)
from faster_whisper import WhisperModel
import numpy as np
model=WhisperModel(os.environ["XINGJIAN_ASR_MODEL"],device="cuda" if cuda else "cpu",
                   compute_type="float16" if cuda else "int8",cpu_threads=4,local_files_only=True)
def step(header):
    lang,size=header.decode("ascii").split()
    pcm=sys.stdin.buffer.read(int(size))
    if len(pcm)!=int(size):raise EOFError()
    x=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
    hint="以下是普通话简体中文的小说批注。" if lang=="zh" else None
    parts,_=model.transcribe(x,language=lang,beam_size=2,temperature=0,
                              condition_on_previous_text=False,initial_prompt=hint)
    text="".join(part.text for part in parts).strip()
    sys.stdout.buffer.write(json.dumps(text,ensure_ascii=False).encode("utf-8")+b"\n")
    sys.stdout.buffer.flush()
for line in sys.stdin.buffer:
    step(line)
"""

_guard = threading.Lock()
_worker = _settings = _expiry = None


def _stop(timer=None):
    global _worker, _expiry
    with _guard:
        if timer is not None and _expiry is not timer:
            return
        if _expiry is not None:
            _expiry.cancel()
        proc = _worker
        _worker = _expiry = None
        if proc is None:
            return
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=5)
        proc.stdin.close()
        proc.stdout.close()


def _watch(seconds):
    global _expiry
    with _guard:
        if _expiry is not None:
            _expiry.cancel()
        handle = threading.Timer(seconds, lambda: _stop(handle))
        handle.daemon = True
        _expiry = handle
        handle.start()


_cpu_for = None


def _fast(data, lang):
    # Optional fallback is confined to this process and this model. Do not
    # send a failed recording to a different recognizer or an online service.
    global _cpu_for
    opts = (_python(), os.getenv('XINGJIAN_ASR_MODEL'), os.getenv('XINGJIAN_ASR_LIB'),
            os.getenv('XINGJIAN_ASR_CUDA'))
    if not opts[-1] or os.getenv('XINGJIAN_ASR_AUTO_CPU') != '1':
        return _recognize(data, lang, opts)
    if _cpu_for != opts:
        try:
            return _recognize(data, lang, opts)
        except ValueError:
            _cpu_for = opts
    return _recognize(data, lang, (*opts[:-1], ''))


def _recognize(data, lang, opts):
    global _worker, _settings
    _watch(180)
    try:
        if _worker is None or _worker.poll() is not None or opts != _settings:
            _stop()
            _settings = opts
            _worker = subprocess.Popen([_python(), '-I', '-B', '-c', _WORKER],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=subprocess.DEVNULL, creationflags=_FLAGS,
                                       env=dict(os.environ, XINGJIAN_ASR_CUDA=opts[-1] or '',
                                                HF_HUB_OFFLINE='1',
                                                HF_HUB_DISABLE_TELEMETRY='1'))
            _watch(180)
        proc = _worker
        proc.stdin.write(f'{lang} {len(data)}\n'.encode('ascii') + data)
        proc.stdin.flush()
        result = proc.stdout.readline(65536)
        if not result or not result.endswith(b'\n'):
            raise ValueError()
        text = json.loads(result.decode('utf8'))
        if not isinstance(text, str):
            raise ValueError()
        _watch(60)
        return text
    except (OSError, ValueError, subprocess.SubprocessError):
        _stop()
        raise ValueError('本机 faster-whisper 未能完成转写，请检查模型和依赖') from None


def transcribe(raw_bytes, lang):
    """Recognize a single bounded clip. Never writes into a book or contacts a model host."""
    if not _busy.acquire(blocking=False):
        raise ValueError('电脑正在转写另一段录音，请稍后重试')
    try:
        state = availability()
        if not state['available']:
            raise ValueError('电脑没有可用的本机语音识别器')
        if not isinstance(lang, str) or lang not in state['languages']:
            raise ValueError('本机转写暂不支持这个语言')
        data = _pcm(raw_bytes)
        speech = {'sapi': _windows, 'faster-whisper': _fast, 'whisper.cpp': _cpp}
        recognized = speech[state['engine']](data, lang).strip()
        if not recognized or recognized in ('[BLANK_AUDIO]', '[Silence]'):
            raise ValueError('没有听清，请重新录音')
        if len(recognized) > 4000:
            raise ValueError('转写内容过长，请分段录音')
        return recognized
    except (OSError, subprocess.SubprocessError, UnicodeError):
        raise ValueError('本机语音识别失败，请检查识别器或录音格式') from None
    finally:
        _busy.release()
