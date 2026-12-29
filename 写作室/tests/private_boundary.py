"""Verify public release contents and local discovery with disposable clients."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def audit_distribution():
    entries = json.loads((ROOT/'author_toolkit/public-index.json').read_bytes())['editions']
    assert len(entries)==63 and len({x['family'] for x in entries.values()})==21
    for number in range(1,22):
        family = [v for v in entries.values() if v['number']==number]
        assert {r['language'] for r in family}=={'zh','ja','en'}
        assert len({r['family'] for r in family})==1
    approved = set()
    for entry in entries.values():
        src = ROOT/entry['file']
        for path,digest in [(src,entry['sha256']), *((src.parent/k,v) for k,v in entry['references'].items())]:
            assert path.resolve().is_relative_to(ROOT)
            assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
            approved.add(digest)
    # Legacy install paths may contain duplicate language copies, never extra texts.
    for folder in (ROOT/'author_toolkit', ROOT/'builtin_skills'):
        for path in folder.rglob('*.md'):
            assert hashlib.sha256(path.read_bytes()).hexdigest() in approved, path.name
    print('PASS 21 numbered public families in three languages, no unlisted Skill text')


def check_local_sources(temp):
    home, data = temp/'home', temp/'data'
    token = 'fixture-private-marker'
    alias = 'carbon-pure-novel-craft'
    for rel in ['.gemini/config/skills', '.codex/skills', '.claude/skills']:
        for name in [alias, token]:
            folder = home/rel/name
            folder.mkdir(parents=True)
            (folder/'SKILL.md').write_text('---\nname: '+name+'\ndescription: '+token+'\n---\n'+token,'utf8')
    os.environ.update(HOME=str(home), USERPROFILE=str(home), XINGJIAN_DATA=str(data),
                      XINGJIAN_TOOLKIT=str(ROOT/'author_toolkit'))
    import service, store, skill_catalog as sc, writing_intent as intent
    assert sc.HOME==home and store.DB.parent==data
    store.init()
    library = service.api('skillCatalog',{},True)
    assert len(library)==69
    assert len([r for r in library if r['bundled']])==63
    assert all(not r['publicNo'] for r in library if r['source'] in ('Codex','反重力','Claude'))
    key = '反重力/'+alias
    assert sc.allowed(data,[key]) and token in sc.material(data,[key])[key]
    for local in (True,False):
        rows = service.api('skillCatalog',{},local)
        public = [r for r in rows if r['publicNo']]
        assert len(public)==63 and all(r['bundled'] for r in public)
        for lang in sc.LANGUAGES:
            menu = intent._menu(lang,[],local)
            assert set(menu)==set(range(1,22)) and all(r['bundled'] for r in menu.values())
            assert token not in str(menu)
    assert all(token not in v for v in sc.material(data,[public[0]['key']]).values())
    print('PASS local discovery, private namesakes unbadged, only public editions in default routing')


if __name__=='__main__':
    audit_distribution()
    with tempfile.TemporaryDirectory() as folder:
        check_local_sources(Path(folder).resolve())
