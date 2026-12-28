"""Compare rendered Web pet proportions in memory, without a writing-room service."""
from pet_frames import Web, root, hosts, partial, ThreadingHTTPServer, threading, sync_playwright


SAMPLE = """()=>{
 const c=document.querySelector('canvas'),ctx=c.getContext('2d'),poses={}
 function sample(mode,dt){
   pet.still(mode,dt)
   const px=ctx.getImageData(0,0,512,576).data
   // Locate paired dark lashes, including closed eyes. No rig coordinates
   // are used to estimate apparent head size.
   const expected=mode==='rest'?324:['read','write'].includes(mode)?338:206
   function eye(x0,x1){
     let sx=0,sy=0,n=0
     for(let y=expected-31;y<=expected+29;y++)for(let x=x0;x<=x1;x++){
       const i=(y*512+x)*4
       if(px[i+3]>180 && px[i]+px[i+1]+px[i+2]<295){sx+=x;sy+=y;n++}
     }
     if(n<24)throw Error(mode+' missing lash pixels '+n)
     return [sx/n,sy/n]
   }
   const [x1,y1]=eye(201,250),[x2,y2]=eye(263,312),y=Math.round((y1+y2)/2)
   // Measure the outer silhouette connected to the forehead. This excludes
   // floating hearts but keeps gaps between individual locks within the head.
   const seen=new Uint8Array(c.width*c.height),todo=[(y-22)*512+256]
   while(todo.length){
     const pos=todo.pop(),col=pos%512,row=Math.floor(pos/512)
     if(seen[pos]||col<75||col>437||row<y-110||row>y+30||px[4*pos+3]<128)continue
     seen[pos]=1
     todo.push(pos-1,pos+1,pos-512,pos+512)
   }
   const widths=[]
   for(let j=y-40;j<=y-8;j+=2){
     let l=512,r=0
     for(let x=75;x<=437;x++)if(seen[j*512+x]){l=Math.min(x,l);r=x}
     widths.push(r-l+1)
   }
   widths.sort((a,b)=>a-b)
   let top=576,bottom=0
   for(let j=0;j<576;j++){
     let w=0
     for(let x=174;x<338;x++)if(px[4*(j*512+x)+3]>150)w++
     if(w>=10){top=Math.min(top,j);bottom=j}
   }
   return {width:widths[8],eyes:Math.hypot(x1-x2,y1-y2),y,height:bottom-top+1}
 }
 for(const mode of ['idle','pet','rest','write','read']){
   // A passing heart can touch the hair. Aggregate across a full second
   // rather than depending on an arbitrary instant of the gesture.
   const samples=[.23,.20,.20,.20,.20].map(dt=>sample(mode,dt))
   poses[mode]={}
   for(const key of Object.keys(samples[0])){
     poses[mode][key]=samples.map(s=>s[key]).sort((a,b)=>a-b)[2]
   }
 }
 pet.still('idle')
 const transitions=[]
 if(Number.isFinite(pet.frame().eyeY)){
   for(const [mode,n] of [['pet',14],['idle',14],['rest',35],['idle',35],
                           ['write',94],['read',16],['idle',68],['rest',35],
                           ['write',95],['rest',102],['idle',35]]){
     const start=pet.frame().eyeY
     const from=pet.frame().scene
     let prev=start,peak=0,lowest=start,earlyRest=false
     pet.setScene(mode)
     for(let i=0;i<n;i++){
       pet.step(1/60)
       const {eyeY:current,desk}=pet.frame()
       peak=Math.max(peak,Math.abs(current-prev))
       lowest=Math.min(lowest,current)
       if(from==='write' && mode==='rest' && desk>0 && current-prev>.1)earlyRest=true
       prev=current
     }
     transitions.push({from,mode,start,end:prev,peak,lowest,earlyRest})
   }
 }
 // Repeat the three-second breathing cycle with opposite wrist angles.
 // Keep floating hearts outside the crop. Head, hair and sleeve should
 // stay put even though the fingers visibly change position.
 const wave=age=>{
   pet.still('idle',3-age); pet.still('pet',age)
   return ctx.getImageData(160,220,131,120).data
 }
 const a=wave(.15),b=wave(2.85)
 let hand=0,stray=0
 const wrist=pet.actor==='Claude'?203:215
 for(let i=0;i<a.length;i+=4){
   if(Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2])<32)continue
   const x=160+(i/4)%131,y=220+Math.floor(i/4/131)
   if(Math.abs(x-wrist)<=32&&y>=247&&y<=301)hand++
   else stray++
 }
 return {poses,transitions,hand,stray}
}"""


def check(page, name, host, failures):
    page.evaluate("""host=>{
      const c=document.querySelector('canvas');c.width=512;c.height=576
      window.pet=makeWritingPet(c,{host});pet.pause(true)
    }""", host)
    page.wait_for_function('()=>pet.loaded()')
    assert page.evaluate('pet.actor') == name
    result = page.evaluate(SAMPLE)
    print(name, "wave only, changed pixels in / outside wrist region", result['hand'], result['stray'])
    if result['hand'] < 100 or result['stray'] > 5:
        failures.append((name, 'palm isolation', result['hand'], result['stray']))
    base = result['poses']['idle']
    for mode, features in result['poses'].items():
        ratio = features['width'] / base['width']
        eyes = features['eyes'] / base['eyes']
        print(f"{name:6} {mode:5} head {features['width']}px ({ratio:.3f}x), "
              f"lash spacing {eyes:.3f}x, eye Y {features['y']}, height {features['height']}", flush=True)
        if not 0.90 <= ratio <= 1.10:
            failures.append((name, mode, 'forehead width', ratio))
        # Closed lashes extend further outwards than open pupils.
        if mode != 'rest' and not 0.92 <= eyes <= 1.08:
            failures.append((name, mode, 'eye spacing', eyes))
        if mode in ('rest','write','read') and features['height'] >= .90 * base['height']:
            failures.append((name, mode, 'seated height', features['height']))
    for t in result['transitions']:
        print(f"{name} {t['from']} -> {t['mode']}: eye Y {t['start']:.1f} to {t['end']:.1f}, peak {t['peak']:.2f}px")
        if not 0 <= t['peak'] <= 8 or abs(t['end'] - result['poses'][t['mode']]['y']) > 16:
            failures.append((name, 'eye transition', t))
        if t['earlyRest'] or ({t['from'], t['mode']} == {'rest','write'} and t['lowest'] > 208):
            failures.append((name, 'did not return to standing between sleep and desk', t))


def run():
    failures = []
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(Web, directory=str(root/'web'))) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(channel='msedge', args=['--no-proxy-server','--enable-unsafe-swiftshader'])
                for name in ('GPT','Claude','Gemini'):
                    page = browser.new_page()
                    page.on('pageerror', lambda e: failures.append(str(e)))
                    page.goto(f'http://127.0.0.1:{server.server_port}/')
                    check(page, name, hosts[name], failures)
                    page.close()
                browser.close()
        finally:
            server.shutdown()
    assert not failures, failures
    print('PASS rendered pose proportions and eye-line continuity')


if __name__ == '__main__':
    run()
