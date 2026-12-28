"""A single optional AppKit companion owned by this Writing Room process.

The child never receives a session token, command line from a request, or
access to the writing API. It gets a fixed set of animation states over stdin.
"""
import atexit
import functools
import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parents[1]
_gate = threading.Lock()
_child = None
_prompt = None
_build = None
_busy = False
_ACTORS = ("GPT","Claude","Gemini","Local")


def _environment():
    # Do not forward model secrets, the browser pairing code or runtime options.
    env = {k:os.environ[k] for k in ("HOME","USER","LOGNAME","TMPDIR","LANG","LC_ALL",
                                     "LC_CTYPE","__CF_USER_TEXT_ENCODING","DEVELOPER_DIR")
           if k in os.environ}
    env["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"
    return env


@functools.lru_cache(maxsize=1)
def compiler():
    if sys.platform != "darwin":
        return None
    try:
        # Avoid invoking the install shim on machines without Developer Tools.
        for cmd in (["/usr/bin/xcode-select","-p"], ["/usr/bin/xcrun","--find","swiftc"]):
            result = subprocess.run(cmd, env=_environment(), stdin=subprocess.DEVNULL,
                                    capture_output=True, timeout=4, check=True)
        path = Path(os.fsdecode(result.stdout).strip())
        return str(path) if path.is_absolute() and path.name == "swiftc" and path.is_file() else None
    except (OSError, subprocess.SubprocessError):
        return None


def _compile(root, folder, quiet=True):
    if not compiler():
        raise RuntimeError("Apple Swift compiler unavailable")
    out = Path(folder) / "WritingRoomPet"
    # xcrun supplies the SDK path for both Command Line Tools and Xcode.
    subprocess.run(["/usr/bin/xcrun","--sdk","macosx","swiftc","-swift-version","5","-O",
                    "-framework","AppKit",str(root / "macos/Pet.swift"),"-o",str(out)],
                   stdin=subprocess.DEVNULL, env=_environment(), cwd=folder, check=True,
                   timeout=32 if quiet else 120, capture_output=quiet)
    return out


def verify(root):
    """Mac-only compile and decode test, no window and no state changes."""
    with tempfile.TemporaryDirectory(prefix="wr-check-") as folder:
        exe = _compile(root, folder, quiet=False)
        subprocess.run([str(exe),str(root / "desktop/frames"),"--verify"],
                       stdin=subprocess.DEVNULL, env=_environment(), cwd=folder,
                       check=True, timeout=100)


def _executable(root):
    global _build
    if _build is None:
        # Keep the single build private and scoped to this service lifetime.
        folder = tempfile.TemporaryDirectory(prefix="wr-pet-")
        try:
            _compile(root, folder.name)
        except Exception:
            folder.cleanup()
            raise
        _build = folder
    return Path(_build.name) / "WritingRoomPet"


def alive():
    proc = _child
    return proc is not None and proc.poll() is None


def desk(data):
    available = (ROOT / "macos/Pet.swift").is_file() and (ROOT / "desktop/frames/GPT/idle/000.png").is_file()
    return dict(platform="darwin",available=bool(available and compiler()),active=alive(),
                disabled=(data / "pet.disabled").exists(),building=_busy)


def _message(status, action):
    # Even if the status response grows later, IPC stays small and non-sensitive.
    actor = status.get("actor")
    lang = status.get("language")
    state = status.get("state")
    busy = state in ("running","pausing")
    stage = status.get("stage")
    motion = ("write" if stage in ("draft","line","polish","translate") else "read") if busy else "idle"
    data = dict(actor=actor if actor in _ACTORS else "Local",
                language=lang if lang in ("en","ja") else "zh",
                disabled=status.get("disabled") is True,
                motion=motion,
                job=status.get("id") if type(status.get("id")) is int else 0,
                done=state == "done",
                command=action if action in ("drag","rescue","recall") else "")
    return (json.dumps(data,separators=(",",":")) + "\n").encode("ascii")


def _snapshot():
    import service
    import store
    with store.db() as c:
        return service.pet_status(c)


def _pipe(proc, mailbox, first, ready):
    """One writer per child. The worker never runs GUI actions on the HTTP thread."""
    stream = proc.stdin
    try:
        stream.write(first)
        stream.flush()
        if proc.stdout.readline(16) != b"READY\n":
            return
        ready.set()
        last = first
        while proc.poll() is None:
            try:
                action = mailbox.get(timeout=1.0)
            except queue.Empty:
                action = ""
            if action == "recall":
                stream.write(_message({},action))
                stream.flush()
                return
            try:
                payload = _message(_snapshot(),action)
            except Exception:
                # A transient DB error must not change character, start a new
                # motion or reveal text. The next successful read resynchronizes.
                continue
            if action or payload != last:
                stream.write(payload)
                stream.flush()
                last = payload
    except (OSError, ValueError):
        pass
    finally:
        for channel in (proc.stdin, proc.stdout):
            try:
                channel.close()
            except OSError:
                pass


def _stop(proc):
    if proc is None or proc.poll() is not None:
        return
    try:
        proc.terminate()
        proc.wait(1)
    except ProcessLookupError:
        pass
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait()


def _shutdown():
    _stop(_child)


def _spawn(root, command):
    global _child,_prompt
    exe = _executable(root)
    first = _message(_snapshot(), command)
    mailbox = queue.Queue(maxsize=4)
    ready = threading.Event()
    proc = subprocess.Popen([str(exe),str(root / "desktop/frames")], cwd=exe.parent,
                            env=_environment(),stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL,close_fds=True)
    threading.Thread(target=_pipe,args=(proc,mailbox,first,ready),
                     name="MacPetStatus",daemon=True).start()
    deadline = time.monotonic() + 5
    while not ready.wait(.05):
        if time.monotonic() >= deadline or proc.poll() is not None:
            _stop(proc)
            raise RuntimeError("AppKit did not initialize")
    _child,_prompt = proc,mailbox


def handle(op, args, root, data):
    global _busy
    if op not in ("deskTransfer","deskRecall"):
        raise ValueError("未知桌宠操作")
    with _gate:
        if op == "deskTransfer" and (data / "pet.disabled").exists():
            raise ValueError("请先开启 Mac 桌面悬浮窗")
        if op == "deskRecall" and not alive():
            return desk(data)
        command = "recall" if op == "deskRecall" else "drag" if args.get("drag") is True else "rescue"
        if alive():
            try:
                _prompt.put_nowait(command)
            except queue.Full:
                raise ValueError("请稍后再试") from None
        elif not desk(data)["available"]:
            raise ValueError("Mac 悬浮窗需要已有的 Swift 编译器，仍可使用网页桌宠。")
        else:
            _busy = True
            try:
                _spawn(root,command)
            except (OSError,RuntimeError,subprocess.SubprocessError):
                raise ValueError("Mac 桌宠启动失败，请运行 Launch.command --check-native。") from None
            finally:
                _busy = False
        return desk(data)


atexit.register(_shutdown)
