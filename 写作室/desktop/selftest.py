"""Headless executable checks. Only a disposable loopback service is contacted."""
from pathlib import Path
import os
import struct
import subprocess
import sys
import tempfile
import threading
from unittest.mock import patch

sys.dont_write_bytecode = True
DESKTOP = Path(__file__).resolve().parent
ROOT = DESKTOP.parent
sys.path.insert(0, str(ROOT))


def check(*args):
    executable = "桌宠候选.exe" if "--candidate" in sys.argv else "桌宠.exe"
    result = subprocess.run([str(DESKTOP / executable), *map(str, args)],
                            cwd=DESKTOP, capture_output=True, timeout=100,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode != 0:
        raise AssertionError((args, result.returncode, result.stdout, result.stderr))
    print(result.stdout.decode("ascii", "replace").strip(), flush=True)


def check_sequences():
    # Distinct frames and consecutive numbering catch repeated stills or
    # incomplete exports that playback intentionally tolerates at runtime.
    for actor in ("GPT", "Claude", "Gemini", "Local"):
        counts = []
        if actor!='Local':
            lids = DESKTOP / "frames" / actor / "blink" / "000.png"
            with lids.open("rb") as f:
                header=f.read(24)
            assert header[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack(">II",header[16:])==(512,576),lids
            assert lids.read_bytes()!=(lids.parents[1]/"idle"/"000.png").read_bytes(),lids
            counts.append("blink=1")
        accents=() if actor=='Local' else ('wonder','savor')
        for name in ("idle", "pet", "snack", "rest", "cheer", "drag", "summon", "write", "read")+accents:
            frames = sorted((DESKTOP / "frames" / actor / name).glob("*.png"))
            if name in accents:
                for i in (0,1,35):
                    assert frames[i].read_bytes()==(DESKTOP/"frames"/actor/"idle"/frames[i].name).read_bytes(), (actor,name,i)
            if name == "summon" or name in accents:
                assert len(frames) == 36, (actor, name, len(frames))
                for frame in frames:
                    with frame.open("rb") as f:
                        header = f.read(24)
                    assert header[:16] == b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR", frame
                    assert struct.unpack(">II", header[16:]) == (512, 576), frame
            elif not frames and (name in ("drag", "snack") or actor == "Local" and name != "idle"):
                continue
            limit = 50 if name in ("write", "read") else 36
            assert 0 < len(frames) <= limit, (actor, name, len(frames))
            assert all(p.stem == f"{i:03d}" for i, p in enumerate(frames)), (actor, name)
            distinct = len({p.read_bytes() for p in frames})
            assert (actor == "Local" and name != "summon") or distinct > 1, (actor, name, "static")
            counts.append(f"{name}={distinct}/{len(frames)}")
        print("PASS", actor, "distinct PNG frames", ", ".join(counts))


def run():
    protocol_only = "--protocol-only" in sys.argv
    check("--logic-only" if protocol_only else "--self-test")
    if not protocol_only:
        check_sequences()
        check("--window-test")
    with tempfile.TemporaryDirectory(dir=DESKTOP) as work, patch.dict(os.environ, XINGJIAN_DATA=work):
        import start, store, model, engine
        assert store.DB == Path(work) / "books.db"
        store.init()
        server = start.ThreadingHTTPServer(("127.0.0.1", 0), start.Handler)
        start.main = server
        port = server.server_port
        assert port > 19000
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            calls = []
            original = start.service.api
            legacy = False

            def watch(op, data, local):
                assert local and op in ("pet", "home", "pulse")
                calls.append(op)
                if legacy and op == "pet":
                    raise ValueError("无此操作")
                return original(op, data, local)

            with patch.object(start.service, "api", watch), \
                 patch.object(model, "run", side_effect=AssertionError("No generation allowed")), \
                 patch.object(model, "locate", return_value="mock-cli"):
                engine.HOST = model.agent("codex")
                check("--service-test", port, "GPT", "idle", "idle", 0)
                assert start.service.DATA == Path(work)
                original("petToggle", {"disabled": True}, True)
                check("--service-test", port, "GPT", "idle", "idle", 0, "disabled")
                original("petToggle", {"disabled": False}, True)
                check("--service-test", port, "GPT", "idle", "idle", 0)
                cases = [("codex", "", "GPT", "draft", "running", "write"),
                         ("claude", "", "Claude", "review", "pausing", "read"),
                         ("antigravity", "", "Gemini", "polish", "running", "write"),
                         ("ollama", "qwen3:8b", "Local", "review", "paused", "idle")]
                for host, name, actor, stage, state, motion in cases:
                    engine.HOST = model.agent(host, name)
                    with store.db(True) as conn:
                        book = store.create(conn, "临时检查", "")
                        job = conn.execute("insert into jobs (b,state,stage,spec,stamp) values(?,?,?,?,?)",
                                           (book, state, stage, engine.binding(), 1)).lastrowid
                    check("--service-test", port, actor, motion, state, job)
                assert calls == ["pet"] * 7, calls
                calls.clear()
                legacy = True
                engine.HOST = model.agent("ollama", "gpt-oss:20b")
                with store.db(True) as conn:
                    conn.execute("update jobs set state='done'")
                    conn.execute("update jobs set state='running',stage='line' where id=?", (job,))
                check("--service-test", port, "GPT", "write", "running", job)
                assert calls == ["pet", "home", "pulse"], calls
                print("PASS local authentication, active job state and legacy fallback")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    run()

