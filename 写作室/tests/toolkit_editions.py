"""Package test. Isolate all external clients and never invoke a real model."""
import tempfile
from pathlib import Path
import os,sys,json
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))


def run():
    import store,skill_library,skill_catalog as sc,engine,service,translator
    sc.HOME=store.DATA
    store.init()
    engine.HOST=dict(host='codex',model='',label='Codex',exe='fake',actor='GPT')
    items=sc.catalog(store.DATA)
    kinds={x['family'] for x in items}
    assert len(items)==63 and len(kinds)==21,(len(items),len(kinds))
    zh={x['family']:x['key'] for x in items if x['language']=='zh'}
    assert len(zh)==21
    match=sc.profiles(store.DATA,list(zh.values()))
    for lang in ('zh','en','ja'):
        assert len(match[lang]['keys'])==21 and not match[lang]['disabled']
        assert set(x['family'] for x in items if x['key'] in match[lang]['keys'])==kinds
        assert all(x['language']==lang for x in items if x['key'] in match[lang]['keys'])
    print('PASS all 21 bundled writing families × 3 languages have exactly one usable edition each')
    native=store.DATA/'.gemini/config/skills/carbon-pure-novel-craft'
    native.mkdir(parents=True)
    private='---\nname: carbon-pure-novel-craft\nlanguage: zh\n---\n只保留这台电脑上的私有修改。'
    (native/'SKILL.md').write_text(private,'utf8')
    chosen='反重力/carbon-pure-novel-craft'
    versions=sc.profiles(store.DATA,[chosen])
    assert versions['zh']['keys']==[chosen]
    for lang in ('en','ja'):
        assert versions[lang]['keys']==['小说工具箱/carbon-pure-novel-craft-'+lang]
    skill_library.handle(store.DATA,'skillToggle',dict(key=chosen,enabled=False),True)
    assert all(not lang['keys'] for lang in sc.profiles(store.DATA,[chosen]).values())
    skill_library.handle(store.DATA,'skillToggle',dict(key=chosen,enabled=True),True)
    assert sc.profiles(store.DATA,[chosen])==versions and (native/'SKILL.md').read_text('utf8')==private
    print('PASS native Chinese prose preference, JA and EN editions, family pause + resume, native file unchanged')
    pick=zh['novel-three-layer-architect']
    with store.db(True) as c:
        b=store.create(c,'密信','',dict(skills=[pick]))
        store.add(c,b,'回程','她把信藏在袖子里。')
        store.add(c,b,'Letter','She walked into the yard, folded the letter, and hid it in her sleeve.')
        store.add(c,b,'手紙','彼女は手紙を袖に隠した。')
        meta=dict(b=b,n=1,rev=store.book(c,b)['rev'],host=engine.binding(),autoTranslate=True)
    for lang in ('zh','en','ja'):
        selected=match[lang]['keys']
        expected=dict((x['family'],x['key']) for x in items if x['key'] in selected)
        for n,target,want in [(1,'en','english-webnovel-craft'),(1,'ja','japanese-webnovel-craft'),
               (2,'zh','english-to-chinese-novel-craft'),(3,'zh','japanese-to-chinese-novel-craft')]:
            req=dict(meta,language=lang,chapters=str(n),target=target)
            plan=service.api('translationSkills',req)
            assert plan['keys']==[expected[want],expected['novel-three-layer-architect']],(lang,want,plan)
            j=service.api('submit',dict(req,kind='translate',translationKeys=plan['keys'],cap=1))
            with store.db(True) as c:
                ctx=json.loads(translator.context(c,engine.job(c,j)).splitlines()[-1])
                assert list(ctx['skills'])==plan['keys']
                assert store.book(c,b)['cfg']['skills']==[pick]
                engine.control(c,j,'cancel')
    print('PASS actual translation prompts use the previewed pair and chosen style, 4 routes in 3 locales')
    request=dict(meta,target='ja',chapters='1',language='ja')
    before=service.api('translationSkills',request)
    key=before['keys'][0]
    assert key.endswith('foreign-to-japanese-webnovel-craft-ja')
    skill_library.handle(store.DATA,'skillToggle',dict(key=key,enabled=False),True)
    for lang in ('zh','ja','en'):
        assert not service.api('translationSkills',dict(request,language=lang))['suggested']
    try:service.api('submit',dict(request,kind='translate',translationKeys=before['keys'],cap=1))
    except store.Conflict:pass
    else:raise AssertionError('Unexpected application of a disabled edition')
    skill_library.handle(store.DATA,'skillToggle',dict(key=key,enabled=True),True)
    assert service.api('translationSkills',request)['keys']==before['keys']
    assert not service.api('translationSkills',dict(request,autoTranslate=False))['suggested']
    print('PASS disabling the Japanese alias blocks all its editions and stale requests')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        with patch.dict(os.environ,XINGJIAN_TOOLKIT=str(root/'author_toolkit'),XINGJIAN_DATA=folder):
            run()
