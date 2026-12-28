#!/bin/sh
# Resolve the folder even when launched by Finder with a different working directory.
set -eu
cd -P "$(dirname "$0")/.."
if [ "$(uname -s)" != Darwin ]; then
    printf '%s\n' 'macOS only. On Windows use 写作室.exe.'
    exit 2
fi
# Finder may not inherit the interactive Homebrew or user installation paths.
PATH="$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin:$HOME/.npm-global/bin"
export PATH
umask 077
# Do not run Apple's command stub if developer tools have not been provisioned.
for interpreter in "$(command -v python3 || :)" /opt/homebrew/bin/python3 /usr/local/bin/python3 \
    "$HOME/.pyenv/shims/python3" /Library/Frameworks/Python.framework/Versions/Current/bin/python3 \
    /opt/homebrew/opt/python@3.*/bin/python3.* /usr/local/opt/python@3.*/bin/python3.* \
    /usr/bin/python3
do
    [ -x "$interpreter" ] && [ -f "$interpreter" ] || continue
    case "$interpreter" in
        *-config) continue ;;
        /usr/bin/python3) /usr/bin/xcode-select -p >/dev/null 2>&1 || continue ;;
    esac
    if "$interpreter" -I -B -c 'import sqlite3, sys; sys.exit(sys.version_info < (3,11))' 2>/dev/null; then
        exec "$interpreter" -B -X utf8 macos/launch.py "$@"
    fi
done
printf '%s\n' '需要 Python 3.11 或更高版本（含 SQLite）。' \
    'Python 3.11+ with SQLite is needed.' \
    'SQLite 対応の Python 3.11 以降が必要です。'
exit 1
