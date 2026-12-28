"""Render the actual Windows desktop companion on a fixed 60 Hz clock.

Uses the shipped C# renderer and assets. No screen capture, application launch,
HTTP, tray access, input automation, audio or user data is involved.
"""
from pathlib import Path
import os
import re
import shutil
import subprocess
import tempfile

from imageio_ffmpeg import get_ffmpeg_exe

ROOT = Path(__file__).resolve().parents[1]
DESKTOP = ROOT / "desktop"
OUT = ROOT.parent / "outputs" / "桌宠动作实录.mp4"
FPS = 60
# Number of output samples. The rates of the PNG sequences stay unchanged.
SCENES = [
    ("idle", 145), ("cheer", 100), ("idle", 26),
    ("pet", 90), ("idle", 23), ("rest", 112), ("idle", 44),
    ("summon", 90), ("write", 244), ("read", 225), ("reverse", 90), ("idle", 36)
]

CS = r"""
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;

namespace DeskWriter
{
    internal static class Preview
    {
        private static void Main(string[] args)
        {
            int fps = Int32.Parse(args[1]), total = 0;
            const int w = Sprites.SourceWidth, h = Sprites.SourceHeight;
            if (w != 512 || h != 576) throw new InvalidDataException("HD frames required");
            byte[] bytes = new byte[w*h*4];
            using (Sprites sprites = new Sprites(args[0]))
            using (Motion motion = new Motion())
            using (Bitmap canvas = new Bitmap(w,h,PixelFormat.Format32bppArgb))
            using (Graphics paint = Graphics.FromImage(canvas))
            using (Stream output = Console.OpenStandardOutput())
            {
                for (int i=2; i<args.Length; i+=2)
                {
                    bool reverse = args[i]=="reverse";
                    string action = reverse ? "summon" : args[i];
                    int frames = Int32.Parse(args[i+1]);
                    sprites.Select("GPT",action,false);
                    if (sprites.Count<2) throw new InvalidDataException(action);
                    for (int n=0; n<frames; n++,total++)
                    {
                        long now = 1000L + (long)Math.Round(total*1000.0/fps);
                        double position = n*(double)Sprites.Rate(action)/fps;
                        int a = (int)position % sprites.Count, b = (a+1) % sprites.Count;
                        double u = position-Math.Floor(position);
                        double desk=0;
                        if (action=="summon")
                        {
                            b = Math.Min(a+1,sprites.Count-1);
                            if (reverse) { a=sprites.Count-1-a; b=sprites.Count-1-b; }
                            desk = (a+(b-a)*u)/(sprites.Count-1.0);
                        }
                        Bitmap pose=motion.Render("GPT/"+action,sprites[a],sprites[b],u,now,false,desk,a,b);
                        if (sprites.BrokenFrames!=0 || pose.Width!=w || pose.Height!=h) throw new InvalidDataException(action);
                        paint.Clear(Color.FromArgb(255,250,243));
                        paint.DrawImageUnscaled(pose,0,0);
                        BitmapData data=canvas.LockBits(new Rectangle(0,0,w,h),ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);
                        try { Marshal.Copy(data.Scan0,bytes,0,bytes.Length); }
                        finally { canvas.UnlockBits(data); }
                        output.Write(bytes,0,bytes.Length);
                    }
                }
            }
        }
    }
}
"""


def compile_sampler(work):
    compiler = next(
        exe for name in ("Framework64", "Framework")
        if (exe := Path(os.environ["WINDIR"]) / "Microsoft.NET" / name / "v4.0.30319" / "csc.exe").is_file()
    )
    # LoadBlink resolves against the helper executable's directory.
    blink = Path("frames/GPT/blink/000.png")
    (work / blink.parent).mkdir(parents=True)
    shutil.copyfile(DESKTOP / blink, work / blink)
    code = work / "Preview.cs"
    code.write_text(CS, encoding="utf-8")
    exe = work / "Preview.exe"
    sources = [DESKTOP / f"{name}.cs" for name in ("Motion", "Sprites", "Studio")]
    subprocess.run(
        [compiler, "/nologo", "/codepage:65001", "/target:exe", "/optimize+",
         "/reference:System.Drawing.dll", "/reference:System.Web.Extensions.dll",
         "/out:" + str(exe), *sources, code],
        cwd=work, check=True, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW,
    )
    return exe


def render(exe, encoder, dest):
    sequence = [str(value) for scene in SCENES for value in scene]
    with subprocess.Popen(
        [exe, DESKTOP / "frames", str(FPS), *sequence],
        stdout=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW,
    ) as sampler:
        try:
            subprocess.run(
                [encoder, "-hide_banner", "-loglevel", "error", "-xerror",
                 "-f", "rawvideo", "-pixel_format", "bgra", "-video_size", "512x576",
                 "-framerate", str(FPS), "-i", "pipe:0", "-an",
                 "-vf", "scale=iw:ih:out_color_matrix=bt709,format=yuv420p",
                 "-c:v", "libx264", "-threads", "3", "-crf", "14", "-preset", "medium",
                 "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
                 "-movflags", "+faststart", dest],
                stdin=sampler.stdout, check=True, timeout=180, creationflags=subprocess.CREATE_NO_WINDOW,
            )
            if sampler.wait(10):
                raise RuntimeError("Native preview rendering failed")
        finally:
            sampler.stdout.close()
            if sampler.poll() is None:
                sampler.kill()


def verify(encoder, movie):
    result = subprocess.run(
        [encoder, "-hide_banner", "-nostats", "-xerror", "-i", movie,
         "-map", "0:v:0", "-progress", "pipe:1", "-f", "null", "-"],
        capture_output=True, check=True, timeout=90, creationflags=subprocess.CREATE_NO_WINDOW,
    )
    info = result.stderr.decode("utf-8", "replace")
    stats = dict(line.split("=", 1) for line in result.stdout.decode().splitlines() if "=" in line)
    total = sum(count for _, count in SCENES)
    assert "Audio:" not in info and "512x576" in info and re.search(r"\b60 fps\b", info), info
    assert int(stats["frame"]) == total and stats["progress"] == "end", stats
    assert abs(int(stats["out_time_us"])/1e6 - total/FPS) < .02, stats
    print(f"PASS full decode: {total} frames, {total/FPS:.2f} s, {FPS} fps, silent H.264")


def main():
    encoder = get_ffmpeg_exe()
    with tempfile.TemporaryDirectory(prefix="native-preview-", dir=DESKTOP) as tmp:
        work = Path(tmp)
        exe = compile_sampler(work)
        movie = work / "preview.mp4"
        render(exe, encoder, movie)
        verify(encoder, movie)
        OUT.parent.mkdir(exist_ok=True)
        os.replace(movie, OUT)
    assert not work.exists()
    print(f"PASS sampler cleanup. {OUT.name} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

