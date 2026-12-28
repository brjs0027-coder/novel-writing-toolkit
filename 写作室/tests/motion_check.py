"""Check animation output and deployment mapping without accessing the user's library."""
from pet_frames import Web,root,hosts,partial,ThreadingHTTPServer,threading,sync_playwright

def check(page,host,name):
    page.evaluate("""host=>{
        window.pet=makeWritingPet(document.querySelector('canvas'),{host})
        pet.pause(true)
    }""",host)
    page.wait_for_function("()=>pet.loaded()")
    assert page.evaluate("pet.actor")==name
    result=page.evaluate("""()=>{
        let samples=[],actions=[],images=new Set(),start
        function sample(m,count){
            pet.setScene(m)
            for(let i=0;i<count;i++){
                pet.step(.1)
                const f=pet.frame()
                if(i%5===0)images.add(document.querySelector('canvas').toDataURL())
                if(!i)actions.push([m,f.scene,f.desk])
                samples.push(f)
            }
        }
        sample('idle',10)
        pet.react();sample('idle',21)
        sample('write',38);sample('read',80)
        sample('idle',16)
        pet.react('done');sample('idle',26)
        pet.react('error');sample('idle',28)
        let writing=samples.filter(f=>f.scene==='write'&&f.desk===1)
        let reading=samples.filter(f=>f.scene==='read'&&f.desk===1)
        const span=(arr,p)=>Math.max(...arr.map(f=>f[p]))-Math.min(...arr.map(f=>f[p]))
        return [actions,images.size,span(writing,'tipX'),span(reading,'flip'),pet.frame().desk]
    }""")
    actions,frames,pen,flip,desk=result
    assert [v[1] for v in actions]==['idle','pet','write','read','idle','cheer','think'],result
    assert 0<actions[2][2]<1 and actions[3][2]==1 and 0<actions[4][2]<1 and desk==0,result
    assert frames>=22,result
    if name!='Local':
        assert pen>19 and flip>.8,result
    print('PASS',name,'unique frames',frames,'pen travel',pen,'page turn',flip)

def run():
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Web,directory=str(root/'web')))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
            errors=[]
            for name,host in hosts.items():
                p=b.new_page()
                p.on('pageerror',lambda e:errors.append(str(e)))
                p.goto('http://127.0.0.1:%d/'%server.server_port)
                check(p,host,name)
                assert p.evaluate("""()=>['claude-sonnet','gemini-2.5-pro','gpt-oss:20b','llama3:8b']
                    .map(model=>petIdentity({host:'ollama',model}))""")==['Claude','Gemini','GPT','Local']
                assert p.evaluate("petIdentity({host:'antigravity',model:'claude-sonnet-4'})==='Claude'")
                p.close()
            assert not errors,errors
            b.close()
    finally:
        server.shutdown()
        server.server_close()
if __name__=='__main__':run()
