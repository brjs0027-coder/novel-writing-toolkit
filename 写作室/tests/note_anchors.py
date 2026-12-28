"""Exercise annotation anchors against a disposable studio, without a mic or AI.

The recorder boundary is a test double. The UI, HTTP storage, Markdown export and
prompt building use product code. Run with python -B tests/note_anchors.py.
"""
import json
from author_tools import isolated_studio, ready, sync_playwright


BODY = '🌙引子。\n\n同一句。\n同一句。\n结尾。'
QUOTE = '同一句'
NOTE = '只改第二次出现的这句。'


def units(text):
    return len(text.encode('utf-16-le')) // 2


def check_prompt(server, book, note):
    import editor
    with server.store.db() as c:
        row = server.store.chapter(c, book, 1)
        assert row['notes'] == [note]
        for stage in ['review', 'polish']:
            prompt = editor.context(c, dict(id=-1, b=book, n=1, stage=stage, ask='', result='{}'))
            ctx = json.loads(prompt.split('【本次资料】\n', 1)[1])
            assert ctx['作者批注'] == [note]
            target, = ctx['批注定位']
            assert target['段号'] == 4 and target['段内起始字'] == 1
            assert target['后文'] == '。\n结尾。'
    text = '🌙\r\n \r\n同一句同一句'
    offset = units('🌙\n \n同一句')
    notes = [dict(quote=''), dict(quote=QUOTE, start=offset), dict(quote=QUOTE),
             dict(quote=QUOTE, start=-1), dict(quote=QUOTE, start=1),
             dict(quote='🌙\n \n同一句'), dict(quote=QUOTE, start=True)]
    valid, ambiguous, missing, surrogate, across, invalid = editor.annotation_targets(text, notes)
    assert (valid['批注序号'], valid['段号'], valid['段内起始字']) == (2, 2, 4)
    assert across['段号'] == 1 and across['至段号'] == 2
    assert all('状态' in x and '段号' not in x for x in (ambiguous, missing, surrogate, invalid))


def exercise(browser, server, url, phone):
    book = server.service.api('new', dict(title='批注演练'))
    with server.store.db(True) as c:
        server.store.add(c, book, '修改同一句', BODY)
    p = browser.new_page(viewport=dict(width=390 if phone else 1280, height=860),
                         has_touch=phone, is_mobile=phone, service_workers='block', locale='zh-CN')
    p.set_default_timeout(8000)
    errors = []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.add_init_script('localStorage.xjBook=' + str(book))
    p.goto(url)
    from shelf_actions import choose_book
    choose_book(p)
    ready(p)
    assert p.evaluate('H.local') is (not phone)
    p.evaluate("""()=>{window.voiceDesk={attach:data=>window.hook=data,busy:()=>!!window.busyNow}}""")
    hit = p.tap if phone else p.click
    close = '#dialog [data-act=close]'
    from shelf_actions import open_paragraph
    open_paragraph(p)
    for n in (1, 2):
        hit('[data-move=forward]')
        p.wait_for_function('i=>!turning&&pass.index===i', arg=n)
    offset = units(BODY[:BODY.rindex(QUOTE)])
    assert p.evaluate('[hook.field.id,hook.chapter,hook.book,hook.index,hook.source,hook.from]') == [
        'revOpinion', 1, book, 2, BODY, offset]
    p.evaluate("""()=>{const node=$('revSource').firstChild
        getSelection().setBaseAndExtent(node,0,node,3);$('revSelect').click()}""")
    anchor = {'quote': QUOTE, 'from': offset}
    assert p.evaluate('hook.getSelection()') == anchor
    hit('#revClear')
    assert p.evaluate('hook.getSelection().quote') == QUOTE + '。'
    p.evaluate("""()=>{const node=$('revSource').firstChild
        getSelection().setBaseAndExtent(node,0,node,3);$('revSelect').click()}""")
    p.fill('#revOpinion', NOTE)
    p.evaluate('()=>{hook.onTranscript();window.busyNow=true}')
    hit('[data-move=go]')
    assert p.evaluate('[pass.index,C.notes.length]') == [2, 0]
    p.evaluate('window.busyNow=false')
    hit('#revClear')
    assert p.evaluate('hook.getSelection()') == anchor
    # Leave a draft on this device, then recover it through the real shelf.
    p.reload()
    choose_book(p,book)
    ready(p)
    p.evaluate("()=>{window.voiceDesk={attach:data=>window.hook=data,busy:()=>!!window.busyNow}}")
    p.evaluate('()=>acts.paragraphs()')
    assert p.evaluate("[$('revOpinion').value,$('revOpinion').dataset.voice]") == [NOTE, '1']
    hit('[data-move=save]')
    p.wait_for_function('()=>!turning&&!saving&&C.notes.length===1')
    hit('#authorTools [data-act=manuscript]')
    note = dict(quote=QUOTE, note=NOTE, start=offset, voice=True)
    assert p.evaluate('C.notes') == [note]
    p.evaluate('()=>acts.showNotes()')
    assert '第 3 段' in p.inner_text('#info')
    assert p.locator('#info [data-act=notesSkill]').count() == int(not phone)
    hit('#info [data-act=locate]')
    p.wait_for_function('i=>body.selectionStart===i&&body.selectionEnd===i+3', arg=offset)
    p.evaluate('()=>{body.focus();body.setSelectionRange(0,0)}')
    p.keyboard.insert_text('新段。\n')
    p.evaluate('()=>flush()')
    note['start'] += 4
    assert p.evaluate('C.notes') == [note]
    check_prompt(server, book, note)
    p.evaluate('()=>acts.handoff()')
    hit('[data-act=hfTab][data-v=doc]')
    content = p.inner_text('#hfView')
    assert '第 4 段' in content and '语音批注' in content, content[:500]
    hit(close)
    p.evaluate("""()=>{const pos=body.value.indexOf('同一句');body.setSelectionRange(pos,pos+3);acts.annotate()}""")
    first = units('新段。\n🌙引子。\n\n')
    assert p.evaluate('[hook.field.id,hook.from,hook.index,hook.quote]') == ['crit', first, 2, QUOTE]
    p.fill('#crit', '第一处保留。')
    p.evaluate('window.busyNow=true')
    hit('[data-act=addNote]')
    assert p.evaluate('C.notes.length') == 1
    p.evaluate('window.busyNow=false')
    hit('[data-act=addNote]')
    p.wait_for_function('()=>!saving&&C.notes.length===2&&!dlg.open')
    assert p.evaluate("C.notes[1]") == dict(quote=QUOTE, note='第一处保留。', start=first)
    # Removing one known occurrence invalidates just that one. Removing an
    # indistinguishable copy without edit metadata must not silently retarget.
    p.evaluate("i=>{mapTab('paper');body.focus();body.setSelectionRange(i,i+5)}", first)
    p.keyboard.press('Backspace')
    p.evaluate('()=>flush()')
    assert p.evaluate('C.notes.map(x=>x.start)') == [first, -1], p.evaluate('[body.value,C.notes]')
    assert p.evaluate('C.notes.map(x=>notePosition(body.value,x))') == [first, -1]
    assert p.evaluate(r"""()=>{
      const before='同一句。\n同一句。', after='同一句。'
      const notes=[0,5].map(pos=>noteAt(before,'同一句','意见',pos))
      return [notePosition(before,{quote:'同一句'}), ...rebaseNotes(notes,before,after).map(x=>x.start)]
    }""") == [-1, -1, -1]
    assert p.evaluate(r"""()=>noteLabel('甲\n\n乙\n丙',{quote:'\n乙\n丙'})""") == '第 2 至 3 段'
    assert p.evaluate(r"""()=>noteLabel('甲\n甲甲',{quote:'甲',start:3})""") == '第 2 段 · 第 2 字'
    p.evaluate('()=>acts.review()')
    assert p.locator('.hfIntent [data-v=review]').get_attribute('aria-pressed')=='true'
    hit('[data-act=hfTab][data-v=notes]')
    assert '第 3 段' in p.text_content('#hfView')
    assert '原句已变动' in p.text_content('#hfView')
    hit(close)
    p.evaluate('()=>acts.showNotes()')
    hit('#info [data-act=editNote][data-v="0"]')
    assert p.input_value('#crit')==NOTE and p.evaluate('hook.from')==first
    p.fill('#crit','保留这一处停顿。')
    hit('#noteEdit [data-act=addNote]')
    p.wait_for_function("()=>!saving&&!dlg.open")
    assert p.evaluate('C.notes[0]')==dict(note='保留这一处停顿。',voice=True,start=first,quote=QUOTE)
    p.evaluate('window.hook=null')
    hit('#info [data-act=editNote][data-v="1"]')
    assert p.evaluate('window.hook') is None and '原句已变动' in p.inner_text('#noteEdit')
    p.fill('#crit','此处暂不处理。')
    hit('#noteEdit [data-act=addNote]')
    p.wait_for_function('()=>!saving&&!dirty&&!dlg.open')
    assert p.evaluate('C.notes[1]')==dict(note='此处暂不处理。',quote=QUOTE,start=-1)
    assert p.evaluate('C.notes.map(x=>notePosition(body.value,x))')==[first,-1]
    assert not errors, errors
    p.close()
    print('PASS', 'paired touch' if phone else 'desktop',
          'selection, draft, active recorder guard, duplicate edits, Markdown, AI prompt, stale anchors')


if __name__ == '__main__':
    with isolated_studio() as (server, desktop, paired), sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', args=['--no-proxy-server', '--enable-unsafe-swiftshader'])
        exercise(browser, server, desktop, False)
        exercise(browser, server, paired, True)
        browser.close()
