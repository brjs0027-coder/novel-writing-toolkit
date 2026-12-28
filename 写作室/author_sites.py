"""Official starting points for the host AI. No site client or credentials here."""
from urllib.parse import urlsplit

# id, official name, entry, alternative search terms. The host checks the actual interface.
SITES={
'zh': [
 ('qidian','起点中文网','write.qq.com/','起点 阅文 作家专区 内投 Qidian'),
 ('fanqie','番茄小说','fanqienovel.com/main/writer/book','番茄作家助手 番茄小说网 Fanqie Tomato'),
 ('qimao','七猫中文网','zuozhe.qimao.com/','七猫作家助手 Qimao'),
 ('zongheng','纵横中文网','author.zongheng.com/','Zongheng'),
 ('ciweimao','刺猬猫阅读','author.ciweimao.com/','刺猬猫 欢乐书客 Ciweimao'),
 ('xirang','息壤中文网','xr.unionread.net/','息壤 息壤阅读 Xirang'),
 ('youdu','有毒小说','','有毒 有毒小说网 Youdu'),
 ('jjwxc','晋江文学城','www.jjwxc.net/','Jinjiang JJWXC'),
 ('faloo','飞卢小说网','www.faloo.com/','Faloo'),
 ('17k','17K 小说网','www.17k.com/','17k'),
 ('sf','菠萝包轻小说','book.sfacg.com/','SF 轻小说'),
 ('fr','红袖添香','www.hongxiu.com/','阅文 Hongxiu'),
 ('qdmm','起点女生网','www.qdmm.com/','阅文 女频 Qidian'),
 ('xxsy','潇湘书院','www.xxsy.net/','阅文 Xiaoxiang'),
 ('jjm','书耽','www.shubl.com/','Shudan'),
 ('gongzi','长佩文学','www.gongzicp.com/','Gongzicp Changpei'),
 ('duyuedu','独阅读','author.nkwwlkj.cn/homepage','独阅读作者平台 Duyuedu'),
 ('kujiang','酷匠网','www.kujiang.com/help/author','Kujiang'),
 ('6yxs','6月小说网','www.6yxs.com/','六月小说 June'),
 ('qiyuan','起源小说','www.xn--yet934b7ovflb.com/','Qiyuan'),
 ('shaonian','少年梦阅读','www.shaoniandream.com/','Shaonian'),
 ('sanwugeng','三五更中文网','www.sanwugeng.com/','Sanwugeng'),
 ('duomi','朵米阅读','www.dmread.cn/','Duomi'),
 ('tie','铁血读书','book.tiexue.net/','Tiexue'),
 ('cmoa','POPO 原創市集','www.popo.tw/','台湾 台灣 原创'),
 ('kadokado','KadoKado 角角者','www.kadokado.com.tw/','台湾 台灣'),
 ('mirror','鏡文學','www.mirrorfiction.com/','镜文学 台湾 台灣')
],
'ja': [
 ('narou','小説家になろう','syosetu.com/','成为小说家吧 小説家 小说家 小說家 なろう syosetu Narou Shosetsuka'),
 ('kakuyomu','カクヨム','kakuyomu.jp/','Kakuyomu 角川'),
 ('alphapolis','アルファポリス','www.alphapolis.co.jp/','AlphaPolis'),
 ('estar','エブリスタ','estar.jp/','Everystar EStar'),
 ('novelup','ノベルアップ＋','novelup.plus/','Novel Up Plus'),
 ('pixiv','pixiv 小説','www.pixiv.net/novel/','pixiv 小说'),
 ('solispia','ソリスピア','solispia.com/','Solispia'),
 ('note','note','note.com/','ノート'),
 ('novema','ノベマ！','novema.jp/','Novema'),
 ('prcm','プリ小説','novel.prcm.jp/','プリショウセツ Prcm'),
 ('prologue','Prologue','prologue-nola.com/','プロローグ 短編'),
 ('noichigo','野いちご','www.no-ichigo.jp/','No Ichigo'),
 ('berrys','ベリーズカフェ','www.berrys-cafe.jp/','Berrys Cafe'),
 ('hameln','ハーメルン','syosetu.org/','Hameln'),
 ('nola','Nolaノベル','nola-novel.com/','ノラ')
],
'en': [
 ('royalroad','Royal Road','www.royalroad.com/author-dashboard','RR RoyalRoad'),
 ('webnovel','Webnovel','inkstone.webnovel.com/','Inkstone 起点国际'),
 ('wattpad','Wattpad','www.wattpad.com/myworks','Wattpad'),
 ('scribble','Scribble Hub','www.scribblehub.com/','ScribbleHub'),
 ('inkitt','Inkitt','www.inkitt.com/','Inkitt'),
 ('freereels','FreeReels','novel.free-reels.com/','Free Reels'),
 ('tapas','Tapas','tapas.io/','Tapas Novels'),
 ('ao3','Archive of Our Own','archiveofourown.org/works/new','AO3'),
 ('honeyfeed','Honeyfeed','www.honeyfeed.fm/','HoneyFeed'),
 ('fictionpress','FictionPress','www.fictionpress.com/','Fiction Press'),
 ('dreame','Dreame','www.dreame.com/','Stary Writing'),
 ('goodnovel','GoodNovel','www.goodnovel.com/','Good Novel'),
 ('penana','Penana','www.penana.com/','Penana'),
 ('medium','Medium','medium.com/','Medium'),
 ('substack','Substack','substack.com/','Substack'),
 ('patreon','Patreon','www.patreon.com/','Patreon')
]}

def choices(lang):
    return [dict(id=i,name=n,lang=code,url=('https://'+url if url else ''),tags=tags,
                 **({'verifyBrand':True} if i=='youdu' else {}),
                 skill='fanqie-publish' if i=='fanqie' else 'author-submission')
            for code in sorted(SITES,key=lambda k:k!=lang)
            for i,n,url,tags in SITES[code]]

def site(i):
    match=next((s for s in choices('zh') if s['id']==i),None)
    if not match:raise ValueError('请选择投稿平台')
    return match

def public_link(url):
    """Validate pasted/returned links for display, stripping tokens and anchors."""
    if not isinstance(url,str) or len(url)>700:return ''
    try:
        u=urlsplit(url)
        if (u.scheme!='https' or not u.hostname or '.' not in u.hostname or
                u.username or u.password or u.port not in (443,None) or
                any(x in url for x in ('\\','\n','\r','\t',' '))):return ''
        return 'https://'+u.hostname+u.path
    except ValueError:return ''
