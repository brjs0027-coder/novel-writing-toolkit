"""Run with python -B tests/public_skills.py. Temporary library, no external AI."""
import sys, json, os, tempfile, hashlib, re
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))


def run(folder):
    import skill_catalog as sc, store, service, engine, editor, translator, host_link, model
    from skill_library import handle
    assert model.DATA==folder/'data' and sc.HOME==folder/'home'
    store.init()
    model.run=lambda *a,**kw: (_ for _ in ()).throw(AssertionError("No model calls in this test"))
    engine.HOST=dict(host='antigravity',actor='Gemini',model='',exe='offline-test',label='Antigravity')
    catalog=service.api('skillCatalog',{},False)
    assert len(catalog)==72
    assert all(row['bundled'] and row['group']!='其他工具' for row in catalog)
    public={lang:{x['publicNo']:x['key'] for x in catalog if x['publicNo'] and x['language']==lang} for lang in sc.LANGUAGES}
    paths=sc.paths(model.DATA)
    idx=sc._bundle()
    assert len(paths)==len(idx)==72 and all(set(v)==set(range(1,22)) for v in public.values())
    for key,row in idx.items():
        f=root/row['file']
        assert f==paths[key] and hashlib.sha256(f.read_text('utf8').encode()).hexdigest()==row['sha256']
        for ref,h in row['references'].items():
            assert hashlib.sha256((f.parent/ref).read_text('utf8').encode()).hexdigest()==h
        if row['number']:
            assert public[row['language']][row['number']]==key
    for src,entries in public.items():
        source=[entries[n] for n in range(1,22)]
        profiles=sc.profiles(model.DATA,source,False)
        for lang,d in profiles.items():
            assert d['keys']==[public[lang][n] for n in range(1,22)] and not d['disabled']
    print('PASS 72 bundled editions, 21 public families × 3 source × 3 target languages')
    for lang,entries in public.items():
        for i in range(1,22,3):
            keys=[entries[n] for n in range(i,i+3)]
            ctx={}
            sc.fill_context(model.DATA,keys,ctx)
            assert ctx['本书选定技能']=={k:paths[k].read_text('utf8')for k in keys}
        keys=sorted(entries.values(),key=lambda k:len(paths[k].read_text('utf8')),reverse=True)[:6]
        chapter='原样保留每个字。' * 3600
        ctx={'正文':chapter}
        sc.fill_context(model.DATA,keys,ctx,prefix='first\n')
        assert ctx['正文']==chapter and len('first\n'+model.enc(ctx))<=69000
        for k,value in ctx['本书选定技能'].items():
            original=paths[k].read_text('utf8')
            assert value.startswith(original[:128]) and value.endswith(original[-256:])
    print('PASS full texts for all 63 public editions in groups of three, long chapter with 6 largest preserves head and tail')
    for lang,focus,ref in [('zh','拜占庭','byzantium.md'),('ja','ビザンツ','byzantium-ja.md')]:
        k=public[lang][16]
        ctx={}
        sc.fill_context(model.DATA,[k],ctx,focus=focus)
        assert ctx['本书选定技能'][k].endswith((paths[k].parent/'references'/ref).read_text('utf8'))
        neutral={}
        sc.fill_context(model.DATA,[k],neutral,focus='普通的午后')
        assert neutral['本书选定技能'][k]==paths[k].read_text('utf8')
    print('PASS matching references only, no script execution')
    pick=[public['zh'][n] for n in (21,3,4)]
    for lang in sc.LANGUAGES:
        keys=[public[lang][n] for n in (21,3,4)]
        for kind in ('ask','review','translate'):
            with store.db(True) as c:
                b=store.create(c,'书名','',{'skills':pick})
                store.add(c,b,'正文','天刚亮，船已经停在岸边。')
            d=service.api('open',dict(b=b),False)
            assert d['skillLocales'][lang]['keys']==keys
            req=dict(b=b,n=1,rev=d['book']['rev'],kind=kind,target='英语',language=lang,host=engine.binding(),ask='请保留原文中的动作。',expectedSkills=keys)
            j=service.api('submit',req,False)
            with store.db(True) as c:
                task=engine.job(c,j)
                text=(translator if kind=='translate' else editor).context(c,task)
                data=json.loads(text.splitlines()[-1])
                values=data.get('本书选定技能',data.get('skills'))
                assert len(text)<=69000 and list(values)==keys,(kind,lang)
                assert values=={k:paths[k].read_text('utf8')for k in keys}
                assert store.book(c,b)['cfg']['skills']==pick
                engine.control(c,j,'cancel')
    print('PASS 9 actual request bodies in 3 languages from a paired caller with complete 21 + 03 + 04; no paid inference')
    # In a six-Skill selection, a long chapter can leave only a few thousand
    # characters per Skill. Confirm the actual first editorial instruction
    # survives both the limited and the expanded request, including aliases.
    seen=set()
    for language in sc.LANGUAGES:
        pool=[k for k,row in idx.items() if row['language']==language and (
              row['number'] in (2,3,4,5,21,*range(7,19)) or
              row['family'] in ('web-novel-prose-craft','pragmatic-leader-protagonist'))]
        assert len(pool)==19
        for offset in range(0,len(pool),6):
            keys=(pool+pool)[offset:offset+6]
            short=sc.material(model.DATA,keys)
            assert list(short)==keys and sum(map(len,short.values()))<=sc.BUDGET
            ctx={'正文':'他翻开账本。'*6300}
            sc.fill_context(model.DATA,keys,ctx)
            shared=ctx['本书选定技能']
            for k in keys:
                raw=paths[k].read_text('utf8').split('\n---',1)[1].lstrip()
                first=re.sub(r'^# [^\n]+\n','',raw).strip().split('\n\n')[0]
                assert len(first)>20 and first in short[k] and first in shared[k],(language,k)
                seen.add(k)
            assert len(model.enc(ctx))<=69000
    assert len(seen)==57
    print('PASS 57 complete lead instructions in six-Skill combinations, both limited and long-chapter contexts')
    # Even with a matching filename, a private installation gets no PUBLIC badge or higher budget.
    native=sc.HOME/'.gemini/config/skills/carbon-pure-novel-craft/SKILL.md'
    native.parent.mkdir(parents=True)
    native.write_text('私有修改。'*5500,'utf8')
    found=service.api('skillCatalog',{},True)
    assert sum(1 for x in found if x['publicNo'])==63
    assert not next(x for x in found if x['key']=='反重力/carbon-pure-novel-craft')['bundled']
    key='反重力/carbon-pure-novel-craft'
    mix={}
    sc.fill_context(model.DATA,[pick[0],key],mix)
    assert len(mix['本书选定技能'][key])<=sc.BUDGET and mix['本书选定技能'][pick[0]]==paths[pick[0]].read_text('utf8')
    handle(model.DATA,'skillToggle',dict(key=pick[0],enabled=False),True)
    assert all(not p['keys']for p in sc.profiles(model.DATA,[pick[0],key]).values())
    try:sc.fill_context(model.DATA,pick,{})
    except ValueError:pass
    else:raise AssertionError('disabled edition leaked')
    handle(model.DATA,'skillToggle',dict(key=pick[0],enabled=True),True)
    for h,lang in [('antigravity','zh'),('codex','en'),('claude','ja')]:
        req=dict(b=b,client=h,language=lang)
        plan=service.api('skillLinkPlan',req,True)
        assert plan['mirrors']==[public[lang][n]for n in (21,3,4)],plan['mirrors']
        service.api('skillLinkApply',dict(req,token=plan['token'],confirm=True),True)
        managed=list((sc.HOME/host_link.HOSTS[h][1]).glob('wr-link-*/SKILL.md'))
        assert len(managed)==3
        assert any(paths[public[lang][21]].read_text('utf8').split('\n---',1)[1].strip() in f.read_text('utf8') for f in managed)
    print('PASS pause, resume, private boundaries, exact 4C text in isolated Antigravity, Codex and Claude link directories')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t:
        d=Path(t).resolve()
        with patch.dict(os.environ,HOME=str(d/'home'),USERPROFILE=str(d/'home'),XINGJIAN_TOOLKIT=str(root/'author_toolkit'),XINGJIAN_DATA=str(d/'data')):
            run(d)

