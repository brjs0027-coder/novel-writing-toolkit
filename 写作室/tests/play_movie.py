"""Capture the native game and animation together from scripted inputs, without the desktop."""
from pathlib import Path
import os, sys, uuid, subprocess as sp
import imageio_ffmpeg
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'desktop'
def movie(out):
    out.mkdir(exist_ok=True,parents=True)
    compiler=Path(os.environ['WINDIR'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
    exe=D/('capture-'+uuid.uuid4().hex+'.exe')
    flags=sp.CREATE_NO_WINDOW
    try:
        sp.run([str(compiler),'/nologo','/codepage:65001','/utf8output','/optimize+',
                '/main:DeskWriter.PlayWindow','/reference:System.Windows.Forms.dll',
                '/reference:System.Drawing.dll','/reference:System.Web.Extensions.dll',
                '/out:'+str(exe),*map(str,D.glob('*.cs')),str(ROOT/'tests/PlayFilm.cs')],
                creationflags=flags,check=True)
        with sp.Popen([str(exe),str(out)],stdout=sp.PIPE,creationflags=flags) as capture:
            try:
                sp.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo',
                        '-pixel_format','bgra','-video_size','1080x810','-framerate','24','-i','pipe:0',
                        '-an','-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','veryfast',
                        '-movflags','+faststart',str(out/'桌宠小游戏.mp4')],stdin=capture.stdout,
                        creationflags=flags,check=True,timeout=150)
            finally:
                capture.stdout.close()
            if capture.wait(10):
                raise RuntimeError("Player preview failed")
    finally:
        exe.unlink(missing_ok=True)
    print('PASS',out/'桌宠小游戏.mp4')
if __name__=='__main__':movie(Path(sys.argv[1]).resolve())
