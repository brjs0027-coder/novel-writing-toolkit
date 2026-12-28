"""Render transparent native animation frames and a silent motion sample from the production renderer."""
from base64 import b64decode
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import threading,subprocess,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
hosts={'GPT':'codex','Claude':'claude','Gemini':'antigravity','Local':'ollama'}
class Web(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.path=='/':
            self.send_response(200)
            self.send_header('Content-Type','text/html')
            self.end_headers()
            self.wfile.write(b"""<canvas id='a' width='256' height='288'></canvas><script src='/stage.js'></script>""")
        else:super().do_GET()

def frame(p,mode,dt,matte=False):
    data=p.evaluate("""([mode,dt,matte])=>{
        const c=document.querySelector('canvas')
        if(mode==='summon')pet.summon(dt)
        else if(matte){
          if(mode==='pet'||mode==='snack'||mode==='rest'||mode==='cheer') {
           if(pet.frame().scene!==mode)pet.perform(mode,10,true)
          }else {pet.cancel();pet.setScene(mode)}
          pet.step(dt)
          const mat=document.createElement('canvas');mat.width=c.width;mat.height=c.height
          const g=mat.getContext('2d');g.fillStyle='#fffbf4';g.fillRect(0,0,mat.width,mat.height);g.drawImage(c,0,0)
          return mat.toDataURL('image/png').split(',')[1]
        }else pet.still(mode,dt)
        return c.toDataURL('image/png').split(',')[1]
      }""",[mode,dt,matte])
    return b64decode(data)

def render(movie=False,quick=False):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Web,directory=str(root/'web')))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
            framesRoot=root/'desktop'/('frames-hd' if '--stage-hd' in sys.argv else 'frames')
            for name,host in hosts.items():
                p=b.new_page()
                p.on('pageerror',lambda err:print('JS error',str(err)))
                p.goto('http://127.0.0.1:%d/'%server.server_port)
                p.evaluate("""([host,movie])=>{
                  const c=document.querySelector('canvas')
                  c.width=512;c.height=576
                  window.pet=makeWritingPet(c,{host},!movie);pet.pause(true)
                }""",[host,movie or quick])
                p.wait_for_function("()=>pet.loaded()")
                assert p.evaluate('pet.actor')==name
                if '--idle-accents' in sys.argv:
                    if name!='Local':
                        for mode in ('wonder','savor'):
                            dst=framesRoot/name/mode
                            dst.mkdir(exist_ok=True,parents=True)
                            # Each new clip spans exactly one standing idle loop.
                            for i in range(36):
                                path=dst/('%03d.png'%i)
                                pixels=frame(p,mode,1/12 if i else 0)
                                if not path.exists() or path.read_bytes()!=pixels:
                                    path.write_bytes(pixels)
                            # Advance through the final hold before switching clips.
                            p.evaluate('mode=>pet.still(mode,1/12)',mode)
                        print('PASS',name,'idle accents',flush=True)
                    p.close()
                    continue
                if movie:
                    from imageio_ffmpeg import get_ffmpeg_exe
                    movieFile=root/'docs'/(name+'桌宠.mp4')
                    with subprocess.Popen([get_ffmpeg_exe(),'-loglevel','error','-y','-f','image2pipe','-framerate','20','-c:v','png','-i','pipe:0','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(movieFile)],stdin=subprocess.PIPE) as enc:
                        for mode,frames in [('idle',27),('pet',32),('cheer',36),('idle',14),('drag',29),('idle',15),('write',115),('read',92),('idle',32),('snack',39),('idle',24),('rest',50),('idle',28)]:
                            for i in range(frames):enc.stdin.write(frame(p,mode,.05,True))
                        enc.stdin.close()
                        assert enc.wait()==0
                    subprocess.run([get_ffmpeg_exe(),'-v','error','-xerror','-i',str(movieFile),'-f','null','-'],check=True)
                else:
                    if not quick and name!='Local' and '--summon' not in sys.argv and '--idle-only' not in sys.argv:
                        # The desktop can borrow the closed lids during a crouch.
                        dst=framesRoot/name/'blink'
                        dst.mkdir(exist_ok=True,parents=True)
                        (dst/'000.png').write_bytes(frame(p,'idle',2.01))
                        p.evaluate("host=>{window.pet=makeWritingPet(document.querySelector('canvas'),{host});pet.pause(true)}",host)
                        p.wait_for_function("()=>pet.loaded()")
                    for mode,n in [('idle',36),('pet',18),('snack',29),('rest',36),('cheer',20),('drag',16),('summon',36),('write',49),('read',50)]:
                        if '--face-only' in sys.argv and mode not in ('idle','summon'):continue
                        if '--summon' in sys.argv and mode!='summon':continue
                        if '--idle-only' in sys.argv and mode!='idle':continue
                        if mode in ('write','read'):p.evaluate("pet.still('idle')")
                        dst=framesRoot/name/mode
                        if quick:
                            (root.parent/'outputs'/(name+'-'+mode+'.png')).write_bytes(frame(p,mode,1.42 if mode=='read' else .65))
                        else:
                            dst.mkdir(exist_ok=True,parents=True)
                            for i in range(n):
                                (dst/('%03d.png'%i)).write_bytes(frame(p,mode,i/35 if mode=='summon' else 1/12 if i else 0 if mode=='idle' else (.4 if mode in ('write','read') else .03)))
                print('PASS',name,flush=True)
                p.close()
                if movie and name=='Gemini':break
            b.close()
    finally:server.shutdown();server.server_close()
if __name__=='__main__':
    render('--movie' in sys.argv,'--quick' in sys.argv)
