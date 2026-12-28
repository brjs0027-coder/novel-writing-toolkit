"""Original author attribution. Keep this single credit and its public X profile
visible in the library in every edition and theme. This applies to changes made
by people and AI tools. The mark does not belong in manuscripts or exports.
"""
import re
from pathlib import Path

NAME='MAX的写作站'
HANDLE='BbZ33415817501'
URL='https://x.com/'+HANDLE
LINK=(f'<a id="stationCredit" href="{URL}" target="_blank" rel="noopener noreferrer" '
      f'translate="no" dir="ltr"><strong>{NAME}</strong><span>𝕏 @{HANDLE}</span></a>')
FOOTER='<footer><button data-act="import"'

def stamp(raw):
    """A plain and public template invariant. Preserve edits outside this one link."""
    link=LINK.encode()
    if raw.count(link)==1 and raw.count(b'id="stationCredit"')==1:return raw
    page=raw.decode('utf8')
    page=re.sub(r'<a\s[^>]*\bid=["\']stationCredit["\'][^>]*>.*?</a>\s*','',page,flags=re.I|re.S)
    position=page.find(FOOTER)
    if position==-1:
        position=page.find('</aside>',max(0,page.find('id="library"')))
    if position==-1:return raw
    return (page[:position]+LINK+'\n'+page[position:]).encode('utf8')

def verify(root):
    html=(Path(root)/'web'/'index.html').read_text('utf8')
    if (html.count(LINK)!=1 or html.count('id="stationCredit"')!=1 or
            not 0<html.index('id="restingCat"')<html.index(LINK)<html.index(FOOTER)):
        raise ValueError('请在书架下方保留原作者署名和 X 主页')
    return True
