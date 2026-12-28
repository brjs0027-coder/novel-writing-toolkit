"""Task dispatch must use actual language editions, including after a pause."""
from pathlib import Path
import sys,os,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)
    os.environ.update(XINGJIAN_DATA=folder,XINGJIAN_TOOLKIT=str(path/'toolkit'))
    import store,engine,service,editor,translator,skill_catalog as sc
    sc.HOME=path/'empty'
    engine.HOST=dict(host='codex',actor='GPT',model='',exe='offline-test')
    store.init()
    for name,marker in [('author-style-skill-extractor','ZH-rule'),('author-style-skill-extractor-ja','JA-rule'),('author-style-skill-extractor-en','EN-rule'),('chinese-historical-craft','ZH-only')]:
        f=path/'skills'/name/'SKILL.md'
        f.parent.mkdir(parents=True)
        f.write_text('---\nname: '+name+'\ndescription: Test\n---\n'+marker,'utf8')
    choices=['星笺/author-style-skill-extractor','星笺/chinese-historical-craft']
    for lang in ('en','ja','zh'):
        for kind in ('ask','translate'):
            with store.db(True) as c:
                b=store.create(c,'书名','',{'skills':choices})
                store.add(c,b,'正文','请保留原句。')
            data=service.api('open',{'b':b},False)
            current=data['skillLocales'][lang]
            assert current['switched']==int(lang!='zh')
            assert current['disabled']==([] if lang=='zh' else choices[1:])
            assert data['book']['cfg']['skills']==choices
            a=dict(b=b,n=1,rev=data['book']['rev'],kind=kind,target='英语',language=lang,host=engine.binding(),ask='Test',expectedSkills=current['keys'])
            if lang!='zh':
                try:service.api('submit',dict(a,expectedSkills=choices),False)
                except store.Conflict:pass
                else:raise AssertionError('out-of-date skill selection allowed')
            jid=service.api('submit',a,False)
            # Opening the book in another language must not reroute the job.
            service.api('open',dict(b=b),True)
            with store.db() as c:
                j=engine.job(c,jid)
                prompt=(translator if kind=='translate' else editor).context(c,j)
                assert lang.upper()+'-rule' in prompt
                assert ('ZH-only' in prompt)==(lang=='zh')
                assert not any(x+'-rule' in prompt for x in ('ZH','JA','EN') if x!=lang.upper())
    print('PASS six real prompt builders, automatic editions, no mixed languages, stale list guard, original selections')
    for bad in ({'language':'xx'},{'language':'../en'},{'language':None}):
        try:service.api('petLanguage',bad)
        except ValueError:pass
        else:raise AssertionError('invalid language')
    try:service.api('petLanguage',{'language':'ja'},False)
    except ValueError:pass
    else:raise AssertionError('paired client changed PC language')
    assert 'language' not in service.api('pet',{})
    service.api('petLanguage',{'language':'en'})
    assert service.api('pet',{})['language']=='en'
    print('PASS companion language permission and persistence')
