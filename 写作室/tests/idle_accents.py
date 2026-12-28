"""Ensure distant idle poses stay on model and yield to writer actions."""
from functools import partial
from pet_frames import Web,root,hosts,ThreadingHTTPServer,threading,sync_playwright
from idle_loop import measure,deltas

def native():
    for actor in ("GPT","Claude","Gemini"):
        base=root/"desktop"/"frames"/actor
        for name in ("wonder","savor"):
            clip=sorted((base/name).glob("*.png"))
            assert len(clip)==36
            assert len({file.read_bytes() for file in clip})==36
            for i in (0,1,35):
                assert clip[i].read_bytes()==(base/"idle"/clip[i].name).read_bytes()
            heights,sizes=zip(*map(measure,clip))
            vertical=max(map(abs,deltas(heights)))
            area=100*max(map(abs,deltas(sizes)))/min(sizes)
            print("PASS",actor,name,"peak step %.3f px, apparent size step %.3f%%"%(vertical,area),flush=True)
            assert vertical<1 and area<.5 and max(sizes)/min(sizes)<1.015

def web():
    server=ThreadingHTTPServer(("127.0.0.1",0),partial(Web,directory=str(root/"web")))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel="msedge",args=["--no-proxy-server","--enable-unsafe-swiftshader"])
            errors=[]
            for name,host in hosts.items():
                if name=="Local":continue
                p=b.new_page()
                p.on("pageerror",lambda err:errors.append(str(err)))
                p.goto("http://127.0.0.1:%d/"%server.server_port)
                p.evaluate("host=>{window.pet=makeWritingPet(document.querySelector('canvas'),{host})}",host)
                p.wait_for_function("pet.loaded()")
                first,other,still,working,desk=p.evaluate("""()=>{
                    const run=(n)=>{for(let i=0;i<n;i++)pet.step(.1)}
                    let moves=[]
                    for(let i=0;i<360;i++){
                        pet.step(.1)
                        const k=pet.frame().scene
                        if(k!=="idle"&&k!==moves.at(-1))moves.push(k)
                        if(moves.length===2)break
                    }
                    run(13)
                    const before=pet.frame().t
                    pet.pause(true);pet.tick(performance.now()+1000)
                    const same=pet.frame().t===before
                    pet.pause(false)
                    pet.setScene("write");pet.step(.1)
                    const next=pet.frame().scene
                    run(20)
                    return [...moves,same,next,pet.frame().desk]
                }""")
                assert (first,other)==(("savor","wonder") if name=="Claude" else ("wonder","savor"))
                assert still and working=="write" and desk==1
                print("PASS",name,first,other,"pause, work interrupts, desk",flush=True)
                p.close()
            assert not errors,errors
            b.close()
    finally:
        server.shutdown();server.server_close()

if __name__=="__main__":
    native();web()
