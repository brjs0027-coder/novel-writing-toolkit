"""Export the native paper-fold animation against three illustrated desktops.

Run from the project root with a freshly built test executable, e.g.
python -B tests/goodbye.py desktop/桌宠候选.exe --preview
The executable draws synthetic desktop backdrops and writes raw BGRA to stdout.
It does not capture the display or open the companion window.
"""

import argparse
import math
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile

from imageio_ffmpeg import get_ffmpeg_exe

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "掀角告别.mp4"
FPS = 60
SIZE = "1536x576"


def render(exe, encoder, dest):
    with sp.Popen(
        [exe, "--portal-film"], stdout=sp.PIPE, cwd=exe.parent,
        creationflags=sp.CREATE_NO_WINDOW,
    ) as sampler:
        try:
            sp.run(
                [encoder, "-hide_banner", "-loglevel", "error", "-xerror",
                 "-f", "rawvideo", "-pixel_format", "bgra", "-video_size", SIZE,
                 "-framerate", str(FPS), "-i", "pipe:0", "-an",
                 "-vf", "scale=iw:ih:out_color_matrix=bt709,format=yuv420p",
                 "-c:v", "libx264", "-threads", "3", "-crf", "14", "-preset", "medium",
                 "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
                 "-movflags", "+faststart", dest],
                stdin=sampler.stdout, check=True, timeout=240, creationflags=sp.CREATE_NO_WINDOW,
            )
            if sampler.wait(10):
                raise RuntimeError("Native portal renderer failed")
        finally:
            sampler.stdout.close()
            if sampler.poll() is None:
                sampler.kill()


def verify(encoder, movie):
    result = sp.run(
        [encoder, "-hide_banner", "-nostats", "-xerror", "-i", movie,
         "-map", "0:v:0", "-progress", "pipe:1", "-f", "null", "-"],
        capture_output=True, check=True, timeout=90, creationflags=sp.CREATE_NO_WINDOW,
    )
    info = result.stderr.decode("utf-8", "replace")
    stats = dict(line.split("=", 1) for line in result.stdout.decode().splitlines() if "=" in line)
    source = (ROOT / "desktop" / "Portal.cs").read_text(encoding="utf-8")
    duration = int(re.search(r"\bconst\s+int\s+Duration\s*=\s*(\d+)", source)[1])
    total = math.ceil(duration*FPS/1000) + 18 + 2*8 + 27
    if "Audio:" in info or SIZE not in info or f"{FPS} fps" not in info:
        raise ValueError("Expected a silent 1536x576 60 fps video")
    if int(stats["frame"]) != total or stats["progress"] != "end":
        raise ValueError(f"Incomplete animation: {stats}")
    if abs(int(stats["out_time_us"])/1e6 - total/FPS) > .02:
        raise ValueError(f"Incorrect duration: {stats}")
    print(f"PASS full decode: {total} frames, {total/FPS:.2f} s, {FPS} fps, silent H.264")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, help="Windows test build next to frames/")
    parser.add_argument("--preview", action="store_true", help="also validate poses and save fold-check.png")
    args = parser.parse_args()
    exe = args.candidate.resolve(strict=True)
    installed = ROOT / "desktop" / "桌宠.exe"
    if exe.suffix.lower() != ".exe" or (installed.exists() and exe.samefile(installed)):
        parser.error("Please specify the candidate executable, not the installed companion.")
    if not (exe.parent / "frames" / "GPT" / "idle" / "000.png").is_file():
        parser.error("Candidate requires its frames folder alongside it.")
    if args.preview:
        result = sp.run(
            [exe, "--portal-preview"], cwd=exe.parent, capture_output=True,
            timeout=120, creationflags=sp.CREATE_NO_WINDOW,
        )
        if result.returncode:
            raise RuntimeError(result.stderr.decode("utf-8", "replace"))
        print(result.stdout.decode("ascii", "replace").strip(), flush=True)
    encoder = get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix="goodbye-", dir=OUT.parent) as work:
        movie = Path(work) / "film.mp4"
        render(exe, encoder, movie)
        verify(encoder, movie)
        os.replace(movie, OUT)
    print(f"PASS {OUT.name} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

