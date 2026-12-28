"""Create real local Skills from notes in isolated storage without running a model."""
import json
from unittest.mock import patch
from author_tools import isolated_studio, ready, sync_playwright


TEXT = '第一条保留。\n《从未发表的句子》\n尾声。'
SECRET = '《从未发表的句子》'
COMMENT = '删掉重复动作。'
NOTES = [
    dict(quote='第一条保留。', note='【上下文接不上】【上下文接不上】' + COMMENT),
    dict(quote=SECRET, note='【Poor flow】 ' + COMMENT, voice=True, start=7),
    dict(quote='尾声。', note='【キャラぶれ】【上下文接不上】'),
    dict(quote=SECRET, note='“' + SECRET + '”<img src=x> 保持悬念。'),
    dict(quote='', note='【人设偏了】' + COMMENT),
]


def exercise(browser, server, url, book, lang):
    page = browser.new_page(viewport={'width': 1280, 'height': 820}, service_workers='block')
    page.set_default_timeout(9500)
    errors, writes = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: writes.append(r.post_data) if r.url.endswith('/api/skillSave') else None)
    page.add_init_script(f"localStorage.xjBook={book};localStorage['writingRoom.language']='{lang}'")
    page.goto(url)
    from shelf_actions import choose_book
    choose_book(page)
    ready(page)
    assert page.evaluate('ui.lang') == lang
    page.evaluate('()=>acts.showNotes()')
    page.click('[data-act=notesSkill]')
    assert page.locator('#nsList input').count() == 4
    assert page.locator('#nsNext').is_disabled()
    assert not page.locator('#noteSkill img').count()
    assert SECRET not in page.inner_text('#noteSkill')
    page.click('#nsCommon')
    assert page.locator('#nsList :checked').count() == 1
    preview = page.text_content('#nsPreview')
    section = dict(zh='检查重点', en='What to check', ja='確認項目')[lang]
    assert section in preview and preview.count(COMMENT) == 1
    assert '悬念' not in preview
    page.click('#nsNone')
    assert page.locator('#nsNext').is_disabled()
    page.check('#nsList input[value="0"]')
    assert page.text_content('#nsPreview') == preview
    page.click('#nsAll')
    preview = page.text_content('#nsPreview')
    assert preview.count(COMMENT) == 1 and SECRET not in preview and '<img src=x>' in preview
    assert preview.count('\n- ') == 4  # two distinct tag rules and two different comments
    for w in [1280, 620, 340]:
        page.set_viewport_size(dict(width=w, height=800))
        assert page.evaluate("()=>['panel','noteSkill','nsList','nsPreview'].every(k=>$(k).scrollWidth<=$(k).clientWidth+1)")
    page.set_viewport_size(dict(width=1280, height=820))
    page.click('#nsNext')
    page.locator('#skText').wait_for()
    assert page.input_value('#skText') == preview
    assert page.input_value('#skLanguage') == lang
    assert not writes
    page.fill('#skName', 'my-edit-' + str(book))
    page.fill('#skTitle', 'My notes')
    page.fill('#skText', preview + '\n- Keep the pause.')
    page.click('#skWriteUse')
    page.wait_for_function("()=>!$('skillPicker').inert && !$('skText') && activeSkills().length>0")
    assert len(writes) == 1 and SECRET not in writes[0]
    key = page.evaluate('activeSkills().at(-1)')
    assert key.endswith('-' + lang), key
    skill = server.service.api('skillRead', dict(key=key))
    assert skill['title'] == 'My notes'
    assert 'Keep the pause.' in skill['text'] and SECRET not in skill['text']
    import editor, skill_catalog
    with server.store.db(True) as c, patch.dict(server.engine.HOST, exe='isolated-fixture'):
        assert server.store.chapter(c, book, 1)['notes'] == NOTES
        # A Japanese edition can activate via the previously selected English
        # family without rewriting that saved family key. Freeze the effective
        # language as a normal review does, then discard the job before commit.
        saved = server.store.book(c, book)['cfg']['skills']
        chosen = skill_catalog.profiles(server.DATA, saved, True)[lang]['keys']
        assert key in chosen
        c.execute('SAVEPOINT preview')
        jid = server.engine.submit(c, book, kind='review', n=1)
        skill_catalog.freeze(c, jid, lang, chosen)
        prompt = editor.context(c, server.engine.job(c, jid))
        c.execute('ROLLBACK TO preview')
        c.execute('RELEASE preview')
        ctx = json.loads(prompt.split('【本次资料】\n', 1)[1])
        assert 'Keep the pause.' in ctx['本书选定技能'][key]
    assert not errors, errors
    page.close()
    print('PASS', lang, 'deduplication, custom tags, no original quotes, preview, editing, save+use, prompt')


def mobile(browser, server, url, book):
    page = browser.new_page(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True, service_workers='block')
    page.add_init_script(f"localStorage.xjBook={book}")
    page.goto(url)
    from shelf_actions import choose_book
    choose_book(page)
    ready(page)
    page.evaluate('()=>acts.showNotes()')
    assert not page.locator('[data-act=notesSkill]').count()
    page.evaluate('()=>acts.notesSkill()')
    assert not page.locator('#noteSkill').count()
    assert page.evaluate("""async()=>{try{await api('skillSave',{text:'test'});return false}catch{return true}}""")
    page.close()
    print('PASS paired browser can view notes but cannot create host skills')


if __name__ == '__main__':
    with isolated_studio() as (server, desktop, paired), sync_playwright() as pw:
        import skill_catalog
        with patch.object(skill_catalog, '_sources', return_value=[]), patch.object(skill_catalog, '_toolkits', return_value=[]):
            books = [server.service.api('new', dict(title='演练' + n)) for n in ('甲', '乙')]
            with server.store.db(True) as c:
                for book in books:
                    server.store.add(c, book, '演练', TEXT, NOTES)
            browser = pw.chromium.launch(channel='msedge', args=['--no-proxy-server', '--enable-unsafe-swiftshader'])
            for lang, book in zip(('zh', 'en', 'ja'), (books[0], books[1], books[1])):
                exercise(browser, server, desktop, book, lang)
            mobile(browser, server, paired, books[0])
            browser.close()
