"""Navigate the real shelf before exercising book-specific controls."""

def choose_book(page,b=None):
    page.wait_for_selector('#bookGrid .bookrow')
    assert page.is_visible('#homePage') and not page.is_visible('#reading')
    if b is None:
        b=page.evaluate('()=>H.books.find(x=>String(x.id)===localStorage.xjBook)?.id||H.books[0].id')
    page.locator(f'#bookGrid .bookrow[data-v="{int(b)}"]').click()
    page.wait_for_function('b=>!changing && !!B && bookId===b',arg=int(b))

def open_paragraph(page,index=0,intent='edit'):
    page.locator('#authorTools [data-act=paragraphs]').click()
    page.wait_for_selector('#deskLines')
    if not page.is_visible('#revPane'):
        page.locator(f'[data-paragraph="{int(index)}"] [data-row-action="{intent}"]').click()
    page.wait_for_selector('#revPane')
    assert not page.is_visible('#dialog')

