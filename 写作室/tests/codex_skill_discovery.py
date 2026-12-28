"""Optional offline integration with the installed Codex CLI. No model invocation.

Use a temporary CODEX_HOME, a private environment, and the local prompt renderer.
Do not fall back to live inference when the renderer is unavailable.
"""
from pathlib import Path
import os,sys,json,tempfile,subprocess

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def check(home):
    os.environ.update(XINGJIAN_DATA=str(home/'data'),XINGJIAN_TOOLKIT=str(home/'empty'))
    import model
    cli=model.agent('codex')['exe']
    if not cli:
        print('SKIP Codex CLI not found')
        return
    os.environ.update(USERPROFILE=str(home),HOME=str(home))
    import service,store,skill_catalog as sc
    sc.HOME=home
    assert store.DB.parent==home/'data'
    store.init()
    personal=home/'.codex'
    original='review-habit-extractor'
    path=personal/'skills'/original/'SKILL.md'
    path.parent.mkdir(parents=True)
    path.write_bytes(b'---\nname: review-habit-extractor\ndescription: Review a story.\n---\nReview text.\n')
    env={k:v for k,v in os.environ.items() if k.upper() in ('PATH','SYSTEMROOT','TEMP','TMP','COMSPEC','WINDIR','PATHEXT')}
    env.update(HOME=str(home),USERPROFILE=str(home),CODEX_HOME=str(personal),OPENAI_BASE_URL='http://127.0.0.1:1/v1',HTTPS_PROXY='http://127.0.0.1:1',HTTP_PROXY='http://127.0.0.1:1')
    def render(restricted=False):
        cmd=[cli,'debug','prompt-input']
        if restricted:cmd+=['-c','skills.include_instructions=false','-c','skills.bundled.enabled=false']
        run=subprocess.run(cmd+['render-only'],env=env,cwd=home,capture_output=True,timeout=20,check=True)
        data=json.dumps(json.loads(run.stdout))
        assert 'render-only' in data
        return data
    assert original in render()
    k=service.api('skillSave',dict(name='test-dialogue',language='zh',text='保留对白节奏。'))['key']
    with store.db(True) as c:b=store.create(c,'示例作品','',{'skills':[k]})
    options=dict(client='codex',b=b,language='zh')
    plan=service.api('skillLinkPlan',options)
    assert plan['pause']==[original] and plan['mirrors']==[k]
    service.api('skillLinkApply',{**options,'confirm':True,'token':plan['token']})
    mirror,=(personal/'skills').glob('wr-link-*/SKILL.md')
    name=mirror.parent.name
    actual=render()
    assert original not in actual and name in actual
    assert name not in render(True)
    service.api('skillToggle',dict(key=k,enabled=False))
    actual=render()
    assert original not in actual and name not in actual
    service.api('skillToggle',dict(key=k,enabled=True))
    assert name in render()
    service.api('skillLinkRestore',dict(client='codex',book=b))
    actual=render()
    assert original in actual and name not in actual
    print('PASS installed Codex debug prompt-input, isolated native pause, sync, task restriction, toggle, restore')

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='wr-codex-') as folder:
        check(Path(folder).resolve())
