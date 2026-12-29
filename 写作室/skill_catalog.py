"""Local writing Skill discovery and bounded, read-only context selection.

Never derive file names from API input. Rediscover trusted roots and look up
opaque keys. Bundled editions and the author’s local resources stay separate.
"""
import os
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import skill_library

ROOT=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
HOME=Path.home()
MAX_BYTES=500_000
BUDGET=15_600
MAX_SELECTED=6
# Known writing IDs get curated metadata. An arbitrary manifest cannot publish
# its own description to a paired browser by mentioning "writing" in its text.
WRITING={
 'carbon-pure-novel-craft':('写作精修','纯 4C 中档直写与去 AI 味重修','从头写新章，或按整段对白和情节重修旧稿，检查人物反应、场景衔接和结局。沿用当前部署。'),
 'review-habit-extractor':('习惯提炼','从改稿提炼习惯','比较原稿、改定稿、批注和痛点标签，归纳作者改句与塑造人物的规律。'),
 'author-style-skill-extractor':('习惯提炼','从样文提炼文风','分析样章里的用词、段长和叙述节奏，拆出通用文风和角色偏好。'),
 'protagonist-persona-extractor':('习惯提炼','从样文提炼人设','只观察主角如何说话、决策、用人和分配资源，提炼可复用的行为标准。'),
 'novel-layered-architecture-framework':('构思规划','长篇分层框架','梳理世界规则、作者风格、角色约束的优先级与跨章状态记录。'),
 'novel-market-topic-scout':('构思规划','网文选题与立项','按题材、目标读者、冲突和连载潜力比较选题。不会自动联网抓取榜单。'),
 'novel-three-layer-architect':('写作精修','通用文风与结构','把情节、分镜和成文分开处理，检查因果、动作与段落节奏。'),
 'web-novel-prose-craft':('写作精修','中文网文精修','调整中文叙述、对白和动作，让信息从场景中自然显现。'),
 'iron-pragmatist-protagonist':('人物设定','务实统帅','校准领袖的利益判断、资源边界、用人层级和对亲近者的态度。'),
 'pragmatic-leader-protagonist':('人物设定','务实主事者','让决策者按现实资源与代价行动，避免逞强和刻意耍狠。'),
 'english-to-chinese-novel-craft':('翻译改写','英译中','将英文小说译成自然中文，核对称谓、专名、文化语境和对白。'),
 'japanese-to-chinese-novel-craft':('翻译改写','日译中','区分日文题材、敬语和省略主语，处理专名、人物关系与中文语序。'),
 'japanese-webnovel-craft':('翻译改写','中英转日文','把中文或英文小说改写为日文连载，调整敬语、句尾和分段。'),
 'foreign-to-japanese-webnovel-craft':('翻译改写','外语转日文','按日文小说习惯处理外语叙述、称呼、对白层次和换行。'),
 'english-webnovel-craft':('翻译改写','英文小说写作与改写','生成或修订英文连载，处理叙述语态、地道对白和平台阅读节奏。'),
 'chinese-historical-craft':('题材考据','中国历史','核对历史制度、称谓、器物、社会关系和时代语感。'),
 'japanese-historical-craft':('题材考据','日本历史','核对朝廷、武家、官职和不同时代的叙事习惯。'),
 'western-historical-craft':('题材考据','西方历史','检查欧洲历史题材中的政治宗教、军制、物质条件与礼仪。'),
 'chinese-xianxia-craft':('题材考据','中式仙侠','校准修炼、道法、节气和术语，核对法术与时间线边界。'),
 'asoiaf-shared-writing':('题材考据','冰火世界设定','参考既有世界观中的地理、势力关系与人物行为边界。'),
 'helium-novel-adapter':('写作精修','Helium 中文语感','针对 Helium 的中文搭配、对白和句法偏差提供纠偏参考，不切换模型。'),
 'multi-model-novel-pipeline':('写作精修','分步审改策略','借鉴分镜、起草和局部精修的分步安排，由当前宿主独立执行。'),
 'novel-draft-routing':('写作精修','章节分镜与审校','提炼章节推进、分镜交接和校准原则，不调度其他模型。'),
 'ai-prestige-drama-director':('构思规划','小说影视改编','评估小说开篇的改编潜力，提取场景、节拍和镜头设计。只作文字参考。'),
 'x-post-craft':('写作精修','短帖与推介文','改写中日英短帖、连帖和推介文字，不会发布。'),
 'chinese-novelist':('写作精修','中文小说创作','参考已安装的小说创作说明，组织章节、情节与正文。'),
}


def _link(p):
    return p.is_symlink() or bool(getattr(p.lstat(),'st_file_attributes',0)&stat.FILE_ATTRIBUTE_REPARSE_POINT)


def _files(root,pattern):
    """Only regular, bounded UTF-8 manifests immediately under an approved root."""
    try:
        if not root.is_dir() or _link(root):return
        for f in sorted(root.glob(pattern)):
            try:
                if f.parent!=root and _link(f.parent):continue
                if _link(f) or not f.is_file() or not 0<f.stat().st_size<=MAX_BYTES:continue
                if not f.resolve().is_relative_to(root.resolve()):continue
                text=f.read_text('utf-8-sig')
                if not text.strip() or '\x00' in text:continue
                yield f,text
            except (OSError,UnicodeError,RuntimeError):continue
    except (OSError,RuntimeError):return


def _toolkits():
    # An explicit override is respected. A legacy checkout must not hide the
    # current public editions for someone upgrading from the original toolkit.
    if os.getenv('XINGJIAN_TOOLKIT'):
        yield Path(os.environ['XINGJIAN_TOOLKIT']).expanduser()
        return
    yield ROOT/'author_toolkit'
    yield HOME/'novel-writing-toolkit'
    yield ROOT.parent/'novel-writing-toolkit'


def _sources(data):
    yield '内置',ROOT/'builtin_skills'
    yield '星笺',Path(data)/'skills'
    yield 'Codex',HOME/'.codex/skills'
    yield 'Claude',HOME/'.claude/skills'
    yield '反重力',HOME/'.gemini/config/skills'
    yield 'Antigravity',HOME/'.gemini/antigravity/skills'
    yield '反重力 CLI',HOME/'.gemini/antigravity-cli/skills'
    yield 'Gemini',HOME/'.gemini/skills'
    yield '共享',HOME/'.agents/skills'


def _field(text,key):
    # Read single-line and folded descriptions without executing a YAML loader.
    if not text.startswith('---\n'):return ''
    header=text[4:].split('\n---',1)[0]
    m=re.search('^'+key+r':[ \t]*(.*(?:\n[ \t]+.*)*)',header,re.M)
    if not m:return ''
    return ' '.join(m[1].strip().lstrip('>|-').strip(' \t\n"\'').split())


def _known(slug):
    return WRITING.get(_family(slug))

def _family(slug):
    family=re.sub(r'-(?:en|ja|zh)$','',slug)
    return 'japanese-webnovel-craft' if family=='foreign-to-japanese-webnovel-craft' else family

def _edition(name,text):
    # A Skill about English prose can itself be written in Chinese.
    suffix=re.search(r'-(zh|ja|en)$',name)
    if suffix:return suffix[1]
    head,sep,body=text.lstrip('\ufeff').partition('\n---')
    explicit=_field(head,'language').lower().split('-')[0] if sep else ''
    if explicit in ('zh','ja','en'):return explicit
    if name=='japanese-webnovel-craft' and '日文' in body and '中文' in body:return 'zh'
    sample=(body if sep else text)[:10000]
    kanji=len(re.findall(r'[\u3400-\u9fff]',sample))
    kana=len(re.findall(r'[\u3041-\u30ff]',sample))
    latin=len(re.findall(r'[a-zA-Z]',sample))
    if kana>=15 and kana>kanji*.16:return 'ja'
    if latin>80 and latin>kanji*8:return 'en'
    return 'zh'


def _discover(data):
    for slug,text,_,_ in skill_library.entries(data):
        yield skill_library.SOURCE,slug,None,text
    # App-owned folders use the distribution index. Client roots remain
    # local sources and never acquire a public badge, even with the same ID.
    index=_bundle()
    for org,root in _sources(data):
        for f,text in _files(root,'*/SKILL.md'):
            name=f.parent.name
            if org=='内置' and index and not _verified(index,org+'/'+name,f,text):continue
            if name.startswith('wr-link-') and '<!-- writing-room managed edition -->' in text:continue
            if name.startswith('.') or len(name)>215 or any(ord(s)<32 for s in name):continue
            yield org,name,f,text
        if org in ('Codex','Claude','反重力'):
            for f,text in _files(root,'*/.writing-room-paused'):
                name=f.parent.name
                if _known(name) and not (f.parent/'SKILL.md').exists():yield org,name,f,text
    seen=set()
    for root in _toolkits():
        for folder,pattern in [(root,'[0-9][0-9]_*Skill_*.md'),(root/'ja-skills','*/SKILL.md'),(root/'en-skills','*/SKILL.md'),
                               (root/'zh-skills','*/SKILL.md'),
                               (root/'日本語版_Skills','[0-9][0-9]_*Skill_*.md'),(root/'skills','[0-9][0-9]_*Skill_*.md')]:
            for f,text in _files(folder,pattern):
                name=_field(text,'name')
                if not name:continue
                if folder.name in ('en-skills','ja-skills','日本語版_Skills') and _family(name)==name:
                    name+='-en' if folder.name=='en-skills' else '-ja'
                if name in seen or not _known(name):continue
                if root==ROOT/'author_toolkit' and index and not _verified(index,'小说工具箱/'+name,f,text):continue
                seen.add(name)
                yield '小说工具箱',name,f,text


def paths(data):
    return {org+'/'+name:path for org,name,path,_ in _discover(data)}


def catalog(data,local=True):
    out=[]
    disabled=skill_library.disabled(data)
    managed={slug:(title,description) for slug,_,title,description in skill_library.entries(data)}
    index=_bundle()
    for source,name,path,text in _discover(data):
        own=source==skill_library.SOURCE
        if own and name not in managed:continue
        meta=('写作精修',*managed[name]) if own else _known(name)
        if not meta:
            if not local:continue
            description=_field(text,'description')
            if len(description)>200:description=description[:199]+'…'
            meta=('其他工具',name,description or '此技能未标明用途，请核对本机说明后再选择。')
        group,title,description=meta
        key=source+'/'+name
        bundled=_verified(index,key,path,text)
        out.append(dict(key=key,source=source,name=name,title=title,group=group,language=_edition(name,text),family=_family(name),
                        publicNo=bundled.get('number',0),bundled=bool(bundled),
                        description=description,chars=len(text),managed=own,enabled=_family(name) not in disabled))
    return out


def allowed(data,selected,local=True,existing=()):
    """Allow keeping or removing old choices, never introducing arbitrary paths."""
    if not isinstance(selected,list) or len(selected)>MAX_SELECTED:return False
    if not all(isinstance(k,str) for k in selected) or len(set(selected))!=len(selected):return False
    keys={x['key'] for x in catalog(data,local) if x['enabled']}
    return all(k in keys or k in existing for k in selected)


# Published Skill metadata travels with the installation. Neither a host Skill
# with a matching ID nor an author's personal copy inherits a release badge.
def _bundle():
    path=ROOT/'author_toolkit'/'public-index.json'
    try:
        if not path.is_file() or _link(path) or _link(path.parent) or path.stat().st_size>300_000:return {}
        payload=json.loads(path.read_text('utf8'))
        if isinstance(payload,dict) and payload.get('version')==1 and isinstance(payload.get('editions'),dict):
            return {k:v for k,v in payload['editions'].items()
                    if isinstance(v,dict) and type(v.get('number')) is int
                    and 1<=v['number']<=21 and v.get('language') in LANGUAGES}
    except (OSError,ValueError,RuntimeError):pass
    return {}


def _verified(index,key,path,text):
    entry=index.get(key)
    if not isinstance(entry,dict) or path is None or not path.is_relative_to(ROOT):return {}
    if path.relative_to(ROOT).as_posix()!=entry.get('file'):return {}
    if hashlib.sha256(text.encode('utf8')).hexdigest()!=entry.get('sha256'):return {}
    if type(entry.get('number'))!=int or not 0<=entry['number']<=99:return {}
    return entry


# Reference text is optional. Only the selected bundled edition's exact,
# reviewed Markdown files are eligible. Never follow a path in a prompt.
_TOPICS={
    'medieval-europe-crusades-en':r'中世|十字军|十字軍|封建|medieval|feudal|crusad',
    'crusades-levant':r'十字军|十字軍|圣地|聖地|耶路撒冷|エルサレム|crusad|levant|jerusalem',
    'maritime-republics-europe':r'威尼斯|热那亚|海商|ヴェネツィア|ベネチア|ジェノヴァ|venice|venetian|genoa|maritime',
    'byzantium':r'拜占庭|东罗马|東ローマ|ビザンツ|君士坦丁堡|byzant|constantinople',
    'type-a-japanese-historical':r'幕府|武士|大名|平安時代|战国|戦国|日本史|samurai|shogun|sengoku',
    'type-b-western-fantasy-isekai':r'西幻|异世界|異世界|魔法|ファンタジ|fantasy|isekai',
    'type-c-sino-fantasy-court':r'中华风|宮廷|宫廷|中華風|皇帝|皇后|後宮|后宫|imperial court',
    'type-d-occult-xianxia-modern':r'仙侠|仙俠|妖怪|都市|現代|现代|怪異|修仙|xianxia|occult',
}


def _references(verified,focus):
    if not focus:return
    for key,(path,entry) in verified.items():
        expected=entry.get('references')
        if not isinstance(expected,dict) or not expected:continue
        matches={rel for rel in expected if isinstance(rel,str) and re.fullmatch(r'references/[a-z0-9-]+\.md',rel)
                 and (topic:=_TOPICS.get(Path(rel).stem.removesuffix('-ja'))) and re.search(topic,focus,re.I)}
        if not matches:continue
        for file,text in _files(path.parent/'references','*.md'):
            rel='references/'+file.name
            if rel in matches and hashlib.sha256(text.encode('utf8')).hexdigest()==expected[rel]:
                yield key,'\n\n['+rel+']\n'+text


def _clip(text,size,keep_end=False):
    if len(text)<=size:return text
    if keep_end:
        # Public editions often end with the latest revisions and exceptions.
        marker='\n[…]\n'
        n=max(0,size-len(marker))
        tail=2*n//5
        return text[:n-tail]+marker[:size]+(text[-tail:] if tail else '')
    marker='\n（受技能总字数限制，此处只引用前文。）'
    return text[:max(0,size-len(marker))]+marker[:size]


def _split(values,budget,verified=()):
    left=max(0,int(budget))
    keys=sorted(values,key=lambda k:len(values[k]))
    portions={}
    for i,k in enumerate(keys):
        portions[k]=_clip(values[k],left//(len(keys)-i),k in verified)
        left-=len(portions[k])
    return {k:portions[k] for k in values}


def _selection(data,selected):
    if not isinstance(selected,(list,tuple)) or len(selected)>MAX_SELECTED:raise ValueError('最多选择 6 个技能')
    if not all(isinstance(k,str) for k in selected):raise ValueError('技能名称无效')
    blocked=skill_library.disabled(data)
    index=_bundle()
    found={}
    verified={}
    for org,name,path,text in _discover(data):
        key=org+'/'+name
        if key not in selected or _family(name) in blocked:continue
        found[key]=text
        edition=_verified(index,key,path,text)
        if edition:verified[key]=(path,edition)
        else:verified.pop(key,None)
    if any(k not in found for k in selected):raise ValueError('所选技能已不可用，请重新搭配技能')
    return {k:found[k] for k in selected},verified


def material(data,selected,budget=BUDGET):
    """Fixed-size legacy contexts, preserving selection order and explicit limits."""
    if not selected:return {}
    values,verified=_selection(data,selected)
    return _split(values,budget,verified)


def fill_context(data,selected,ctx,field='本书选定技能',*,prefix='',limit=69000,budget=BUDGET,focus=''):
    """Fit this request to its real encoded size. Never clip the author's manuscript.

    Grow only verified bundled editions. The prior cap on custom, external and
    unverified documents also applies to mixed selections. Give complete
    instructions priority over supplementary reading.
    """
    from model import enc
    if not selected:
        ctx[field]={}
        return
    values,verified=_selection(data,selected)
    base=_split(values,budget,verified)
    if not verified:
        ctx[field]=base
        return
    values={k:(v if k in verified else base[k]) for k,v in values.items()}
    # Remove only the empty JSON object. Keys, quotes and all escapes count.
    room=limit-len(prefix)-len(enc({**ctx,field:{}}))+2
    if len(enc(values))>room:
        if len(enc(base))>room:
            raise ValueError('本次资料过多，请减少技能或拆分过长的章节')
        best=base
        lo=sum(map(len,base.values()))+1
        hi=min(room,sum(map(len,values.values())))
        while lo<=hi:
            mid=(lo+hi)//2
            proposal=_split(values,mid,verified)
            if len(enc(proposal))<=room:
                best=proposal
                lo=mid+1
            else:hi=mid-1
        ctx[field]=best
        return
    left=min(10000,room-len(enc(values)))
    for key,excerpt in _references(verified,focus[:12000]):
        cost=len(enc(excerpt))-2
        if cost<=left:
            values[key]+=excerpt
            left-=cost
    ctx[field]=values



LANGUAGES=('zh','en','ja')

def profiles(data,selected,local=True):
    """Resolve a book's choices without changing them. Only matching editions may run."""
    result={lang:dict(keys=[],disabled=[],blocked=[],switched=0) for lang in LANGUAGES}
    if not selected:return result
    rows=catalog(data,local)
    index={row['key']:row for row in rows}
    for key in selected:
        item=index.get(key)
        for lang,profile in result.items():
            choice=None
            if item and not item['enabled']:
                profile['blocked'].append(key)
            elif item and item['language']==lang:
                choice=item
            elif item:
                # Arbitrary personal manifests may only swap within the same source.
                candidates=[x for x in rows if x['enabled'] and x['family']==item['family'] and x['language']==lang
                            and (x['source']==item['source'] or item['family'] in WRITING and
                                 x['source'] in ('内置','小说工具箱','反重力','Claude','Codex','Gemini','Antigravity','反重力 CLI'))]
                def rank(x):
                    return (not x['bundled'] if item['bundled'] else False,x['source']!=item['source'],x['source']!='内置',x['source']!='小说工具箱',x['key'])
                choice=min(candidates,key=rank,default=None)
            if not choice:
                profile['disabled'].append(key)
            elif choice['key'] not in profile['keys']:
                profile['keys'].append(choice['key'])
                if choice['key']!=key:profile['switched']+=1
    return result

def freeze(c,jid,lang,selected):
    import json
    c.execute("create table if not exists task_editions(j integer primary key references jobs(id) on delete cascade, language text not null, skills text not null)")
    c.execute("insert into task_editions(j,language,skills) values (?,?,?)",(jid,lang,json.dumps(selected,ensure_ascii=False)))

def task_profile(c,j,data,fallback):
    """A queued or resumed job uses its submitted language, never the last device that opened the book."""
    import json
    disabled=skill_library.disabled(data)
    fallback=[k for k in fallback if _family(k.partition('/')[2]) not in disabled]
    if not c.execute("select 1 from sqlite_master where type='table' and name='task_editions'").fetchone():
        return 'zh',fallback
    row=c.execute("select language,skills from task_editions where j=?",(j['id'],)).fetchone()
    if not row:return 'zh',fallback
    lang=row[0]
    keys=[k for k in json.loads(row[1]) if _family(k.partition('/')[2]) not in disabled]
    if keys:
        known={v['key']:v['language'] for v in catalog(data)}
        if any(known.get(key)!=lang for key in keys):
            raise ValueError('所选技能的语言版本已更改，请重新选择')
    return lang,keys
