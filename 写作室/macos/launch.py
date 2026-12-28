"""Finder/CLI entry point. No dependencies or permission changes during launch."""
import os
import re
import shutil
import sqlite3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))


def mac_language():
    # Query only the preferred language list. Finder shells can inherit C or
    # en_US.UTF-8 even on a Japanese- or Chinese-language Mac.
    try:
        output = subprocess.run(["/usr/bin/defaults", "read", "-g", "AppleLanguages"],
                                stdin=subprocess.DEVNULL, capture_output=True,
                                check=True, timeout=1.5).stdout.decode("utf8","replace")
    except (OSError, subprocess.SubprocessError):
        return None
    match = re.search(r'(?i)\b(zh|en|ja)(?:[-_][a-z0-9]+)*\b',output)
    return match.group(1).lower() if match else None


def environment(env, home, root):
    result = env.copy()
    if sys.platform == 'darwin' and not result.get('LANGUAGE'):
        language = mac_language()
        if language:
            result['LANGUAGE'] = language
    # Apple Silicon, Intel and home-directory CLI roots. Keep an explicitly
    # chosen executable earlier in PATH. Never infer a host from an app name.
    candidates = [
        "/opt/homebrew/bin", "/usr/local/bin", home / ".local/bin",
        home / ".npm-global/bin", home / ".volta/bin", home / ".bun/bin",
        "/Applications/Codex.app/Contents/Resources",
        home / "Applications/Codex.app/Contents/Resources",
    ]
    paths = result.get("PATH", "").split(os.pathsep)
    paths += [str(path) for path in candidates if Path(path).is_dir()]
    result["PATH"] = os.pathsep.join(dict.fromkeys(name for name in paths if name))
    # Prefer the established data folder if a Mac user has already launched
    # the cross-platform sources directly. Never copy or relocate that library.
    local = root / "data"
    if not result.get("XINGJIAN_DATA") and not (local / "books.db").is_file():
        result["XINGJIAN_DATA"] = str(home / "Library/Application Support/WritingRoom")
    return result


def host_args(argv, env, root):
    if any(a == "--deploy" or a.startswith("--deploy=") for a in argv):
        return argv
    # An explicit AI host invocation is more informative than CLI discovery.
    for marker, host in (("CLAUDECODE","claude"), ("AGY_SESSION_ID","antigravity"),
                         ("CODEX_THREAD_ID","codex"), ("CODEX_APP_RUNTIME_CLI_PATH","codex")):
        if env.get(marker):
            saved = Path(env.get("XINGJIAN_DATA", str(root / "data"))) / "host.json"
            if saved.is_file():
                # Preserve a previously selected model for the same host.
                import json
                try:
                    if json.loads(saved.read_text("utf-8-sig")).get("host") == host:
                        return argv
                except (ValueError, AttributeError, OSError):
                    pass
            return ["--deploy", host, *argv]
    if (Path(env.get("XINGJIAN_DATA", str(root / "data"))) / "host.json").exists():
        return argv
    hosts = [host for cli, host in (("codex","codex"),("claude","claude"),("agy","antigravity"))
             if shutil.which(cli, path=env["PATH"])]
    return ["--deploy", hosts[0], *argv] if len(hosts)==1 else argv


def check(env, native=False):
    from macos import companion
    print("Python", sys.version.split()[0], "SQLite", sqlite3.sqlite_version)
    print("Library", env.get("XINGJIAN_DATA", ROOT/"data"))
    mandatory = ["start.py", "service.py", "web/index.html", "web/pet-play.js", "vendor/qrcode/__init__.py"]
    missing = [name for name in mandatory if not (ROOT/name).is_file()]
    if missing:
        print("Missing", ", ".join(missing))
        return 1
    for cli in ("codex","claude","agy","ollama"):
        print(cli, shutil.which(cli, path=env["PATH"]) or "—")
    print("AppKit", "swiftc available" if companion.compiler() else "web companion only")
    if native:
        try:
            companion.verify(ROOT)
        except (RuntimeError, OSError, subprocess.SubprocessError) as error:
            print("Native check failed:", error, file=sys.stderr)
            return 1
    return 0


def main(argv):
    if sys.platform != "darwin":
        print("macOS only", file=sys.stderr)
        return 2
    env = environment(os.environ, Path.home(), ROOT)
    if argv in (["--check"], ["--check-native"]):
        return check(env, argv == ["--check-native"])
    # Pass --language or XINGJIAN_LANGUAGE through unchanged. Omitting it
    # preserves the saved language and lets the service use the Mac locale as a fallback.
    args = host_args(argv, env, ROOT)
    os.chdir(ROOT)
    os.execve(sys.executable, [sys.executable, "-B", "-X", "utf8", str(ROOT / "start.py"), *args], env)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
