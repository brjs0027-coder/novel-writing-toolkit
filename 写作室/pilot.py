"""Only for producing the bundled original story. Never operates on an existing book."""
import model,editor,store,json
from store import db,enc
from pathlib import Path
store.init()
with db(True) as c:
    assert c.execute("select count(*) from books").fetchone()[0]==0
    b=store.create(c,'第十三声','全城的钟每天只能响十二声，失聪七年的修钟师却在第十三声里听见了自己的乳名。',dict(scale='中篇',size=850,mode=4,lockPlan=False))
    j=dict(b=b,stage='plan',n=1,kind='run',ask='',result='{}')
    p=editor.context(c,j)
a=model.agent()
s,u=model.run(a,p)
(model.DATA/'pilot.json').write_text(enc(dict(text=s,usage=u,prompt=p)),encoding='utf8')
r=editor.validate('plan',model.structured(s),1)
print(r['choice'],r['world'],u,flush=True)

