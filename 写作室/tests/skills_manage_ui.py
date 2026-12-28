"""Real loopback UI, temporary library, simulated home and paired Edge context.

Run standalone with python -B tests/skills_manage_ui.py.
"""
from contextlib import ExitStack
import os
from pathlib import Path
import secrets
import sys
import tempfile
import threading
import time
from unittest.mock import patch

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def exercise(stack, folder):
    pw = stack.enter_context(sync_playwright())
    browser = pw.chromium.launch(channel='msedge', args=['--no-proxy-server', '--enable-unsafe-swiftshader'])
    stack.callback(browser.close)
    stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(folder),
        XINGJIAN_TOOLKIT=str(folder/'toolkit'), USERPROFILE=str(folder), HOME=str(folder)))
    stack.enter_context(patch.object(Path, 'home', return_value=folder))
    (folder/'host.json').write_text('{"host":"ollama","model":"test"}', 'utf8')
    import model
    stack.enter_context(patch.object(model, 'locate', return_value=None))
    calls = stack.enter_context(patch.object(model, 'run', side_effect=AssertionError('No model calls')))
    import start, skill_catalog, store, deployment
    stack.enter_context(patch.object(deployment, 'STANDARD', False))
    stack.enter_context(patch.object(deployment, 'models', return_value=['test']))
    stack.enter_context(patch.object(skill_catalog, 'ROOT', folder/'app'))
    assert store.DB.parent == model.HOME == skill_catalog.HOME == folder
    external = folder/'.codex/skills/review-habit-extractor/SKILL.md'
    external.parent.mkdir(parents=True)
    content = '---\nname: review-habit-extractor\n---\n外部文本\n'
    external.write_text(content, 'utf8')
    store.init()
    with store.db(True) as c:
        book = store.create(c, 'Paper cranes')
        store.add(c, book, 'Dawn', 'It was morning.')

    def listen(address):
        server = start.ThreadingHTTPServer((address, 0), start.Handler)
        stack.callback(server.server_close)
        thread = threading.Thread(target=server.serve_forever, args=(.05,), daemon=True)
        thread.start()
        stack.callback(thread.join, 3)
        stack.callback(server.shutdown)
        return server

    start.main = listen('127.0.0.1')
    start.LAN = listen('127.0.0.2')
    start.PAIR = secrets.token_urlsafe(24)
    start.EXPIRES = time.time()+300
    errors = []

    def page(phone=False):
        p = browser.new_page(viewport={'width':320 if phone else 1366, 'height':768},
                             has_touch=phone, is_mobile=phone, service_workers='block')
        p.set_default_timeout(7000)
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.goto('http://%s:%d/#%s' % (*(start.LAN if phone else start.main).server_address,
                                    start.PAIR if phone else ''))
        from shelf_actions import choose_book
        choose_book(p)
        p.wait_for_function('()=>!!C && !changing && !!acts.skills')
        assert p.evaluate('H.local') != phone
        return p

    def fits(p, name):
        assert p.evaluate("""()=>['dialog','panel','skillPicker','skEditor','skList','choices'].every(id=>
            $(id).scrollWidth<=$(id).clientWidth+1)"""), name

    def ready(p):
        p.wait_for_function('()=>!!$("skillPicker")?.state?.catalog && !$("skillPicker").inert')

    def write(p):
        p.click('#skWrite')
        p.locator('#skEditor').wait_for(state='hidden')
        ready(p)

    def toggle(p, card):
        card.locator('[data-act=skToggle]').click()
        p.click('[data-act=skCommitToggle]')
        ready(p)

    def save(p):
        p.click('#skSave')
        p.locator('#dialog').wait_for(state='hidden')

    pc = page()
    pc.click('#pickSkills')
    ready(pc)
    pc.click('.skItem input')
    pc.click('[data-act=nativeSkillSync]')
    assert '请先保存' in pc.inner_text('#dialog .notice')
    pc.click('#skNew')
    pc.fill('#skName', 'rhythm')
    pc.fill('#skTitle', '节奏')
    pc.fill('#skDescription', '<script>untrusted()</script>')
    pc.fill('#skText', '保留节奏。')
    write(pc)
    assert pc.locator('#skSelected button').count() == 1
    assert not pc.locator('#choices script').count() and 'untrusted()' in pc.inner_text('#choices')
    pc.click('[data-act=skEdit]')
    assert pc.locator('#skName').get_attribute('readonly') is not None and pc.is_disabled('#skLanguage')
    assert '保留节奏。' in pc.input_value('#skText')
    pc.fill('#skTitle', '节奏修订')
    pc.fill('#skText', '保留原有节奏。')
    write(pc)
    assert '节奏修订' in pc.inner_text('#choices')
    pc.click('[data-act=skEdition]')
    assert pc.input_value('#skName') == 'rhythm'
    pc.select_option('#skLanguage', 'ja')
    pc.fill('#skTitle', 'リズム')
    pc.fill('#skText', 'テンポを保つ。')
    write(pc)
    assert pc.is_disabled('.skItem input')
    pc.click('#skNew')
    pc.set_input_files('#skFile', {'name':'SKILL.md','mimeType':'text/markdown','buffer':b'\xff\xfe'})
    pc.locator('.notice').wait_for()
    assert 'UTF-8' in pc.inner_text('.notice')
    text = '---\nname: rhythm-en\ntitle: Rhythm\n---\nKeep the beat.'
    pc.set_input_files('#skFile', {'name':'SKILL.md','mimeType':'text/markdown','buffer':text.encode()})
    pc.wait_for_function('()=>$("skLanguage").value==="en"')
    assert pc.input_value('#skText') == text
    write(pc)
    pc.fill('#skSearch', '')
    external_card = pc.locator('.skItem').filter(has_text='review-habit-extractor')
    external_card.locator('[data-act=skEdit]').click()
    assert pc.input_value('#skName') == 'review-habit-extractor-copy'
    pc.fill('#skTitle', '本机副本')
    write(pc)
    assert external.read_text('utf8') == content
    pc.fill('#skSearch', '')
    fits(pc, 'desktop')
    external_card = pc.locator('.skItem.chosen')
    external_card.locator('[data-act=skPick]').click()
    chinese = pc.locator('.skItem').filter(has_text='rhythm-zh')
    chinese.locator('[data-act=skPick]').click()
    assert pc.locator('#skSelected button').count() == 1 and '节奏修订' in pc.inner_text('#skSelected')
    toggle(pc, chinese)
    assert pc.locator('.skItem.skOther').filter(has_text='rhythm-').count() == 3
    toggle(pc, chinese)
    assert '节奏修订' in pc.inner_text('#skSelected')
    save(pc)
    assert pc.evaluate('B.cfg.skills') == ['写作室/rhythm-zh']
    print('PASS add, edit, import, language variants, safe copy, replace and trial selection')

    for lang in ('en','ja'):
        pc.select_option('#languageSwitch select', lang)
        assert pc.evaluate('activeSkills()') == ['写作室/rhythm-'+lang]
        pc.click('#pickSkills')
        ready(pc)
        pc.set_viewport_size({'width':320,'height':650})
        fits(pc, lang)
        pc.click('#skNew')
        fits(pc, lang+' editor')
        pc.click('[data-act=skBack]')
        pc.set_viewport_size({'width':1366,'height':768})
        save(pc)
        assert pc.evaluate('B.cfg.skills') == ['写作室/rhythm-zh']

    pc.click('#pickSkills')
    ready(pc)
    toggle(pc, chinese)
    assert pc.evaluate('activeSkills().length') == 0
    save(pc)
    assert pc.evaluate('B.cfg.skills') == ['写作室/rhythm-zh']
    pc.click('#pickSkills')
    ready(pc)
    pc.select_option('#skCategories','disabled')
    toggle(pc, chinese)
    assert pc.evaluate('activeSkills()') == ['写作室/rhythm-ja']
    save(pc)

    # Authorize a real preview against the disposable Codex directory only.
    pc.click('#pickSkills')
    ready(pc)
    assert 'Codex' not in pc.inner_text('#skScope')
    pc.click('[data-act=nativeSkillSync]')
    pc.click('[data-plan=codex]')
    pc.locator('#linkConfirm').wait_for()
    assert external.read_text('utf8') == content
    pc.click('#linkConfirm')
    pc.locator('[data-restore=codex]').wait_for()
    assert not external.exists()
    pc.click('#skillLinks [data-act=skills]')
    ready(pc)
    assert 'Codex' in pc.inner_text('#skScope')
    save(pc)
    phone = page(True)
    phone.tap('#pickSkills')
    ready(phone)
    fits(phone, 'paired')
    assert 'Codex' in phone.inner_text('#skScope')
    assert not phone.locator('#skNew,[data-act=skEdit],[data-act=skToggle],[data-act=nativeSkillSync]').count()
    assert '节奏修订' in phone.inner_text('#skSelected') and '保留原有节奏' not in phone.inner_text('#choices')
    phone.tap('#skSelected button')
    phone.tap('.skItem:has-text("本机副本") input')
    save(phone)
    assert phone.evaluate('B.cfg.skills') == ['写作室/review-habit-extractor-copy-zh']
    phone.close()

    pc.reload()
    from shelf_actions import choose_book
    choose_book(pc)
    pc.wait_for_function('()=>!!C && !changing')
    pc.click('#bar [data-act=more]')
    pc.click('#roomTools [data-act=translateBook]')
    pc.fill('#trInstructions','Keep chapter titles.')
    pc.click('#translator [data-act=skills]')
    ready(pc)
    pc.click('[data-act=nativeSkillSync]')
    pc.click('[data-restore=codex]')
    pc.click('#linkConfirm')
    pc.locator('[data-restore=codex]').wait_for(state='detached')
    pc.click('#skillLinks [data-act=skills]')
    ready(pc)
    assert external.read_text('utf8') == content and 'Codex' not in pc.inner_text('#skScope')
    assert not pc.locator('#skSelected button').count()
    pc.click('#skRemoveAll')
    pc.click('#skSave')
    pc.locator('#translator').wait_for()
    assert pc.input_value('#trInstructions') == 'Keep chapter titles.'
    assert pc.evaluate('B.cfg.skills') == []
    assert not errors, errors
    calls.assert_not_called()
    print('PASS locale switching, disabled selection retention, restore, paired removal, client scope, inactive clear and translation return')


if __name__ == '__main__':
    with ExitStack() as stack:
        exercise(stack, Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='xj-skill-ui-'))))
