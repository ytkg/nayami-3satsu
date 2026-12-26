from pathlib import Path
import json,html,shutil,sys,hashlib,re
from urllib.parse import urljoin,urlencode,urlsplit
ROOT=Path(__file__).resolve().parents[1]; PUBLISH='--publish' in sys.argv; OUT=ROOT/('docs' if PUBLISH else 'preview'); BASE='https://nayami.3satsu.com/'
FAVICON_VERSION = hashlib.sha256((ROOT / "assets/favicon.png").read_bytes()).hexdigest()[:12]
books=json.loads((ROOT/'data/books.json').read_text()); themes=json.loads((ROOT/'data/selections.json').read_text())
introductions=json.loads((ROOT/'data/book-introductions.json').read_text())
def selection_text(x):
 intro=introductions.get(x['book'],'')
 return intro+x['reason']
GOALS={'change':('状況を変えたい','行動のヒントを見つける'),'understand':('気持ちを整理したい','考え方や見方を広げる'),'rest':('少し休みたい','物語や日々の言葉にふれる')}
e=html.escape
AFFILIATE_TAG='ytkg04-22'
AFFILIATE_NOTICE='Amazonリンク経由の購入により、紹介料を受け取る場合があります。'
ASSOCIATE_DISCLOSURE='Amazonのアソシエイトとして、「その悩みに、3冊。」は適格販売により収入を得ています。'
# These five publisher records offer their Amazon link only in the e-book shop.
EBOOK_ISBNS={'9784781617787','9784781616797','9784781617282','9784781614441','9784781618371'}
def amazon_link(b,cls):
 isbn=b.get('metadata',{}).get('isbn','').replace('-','')
 product=b.get('amazon')
 if product:
  url=urlsplit(product)
  assert url.scheme=='https' and url.netloc=='www.amazon.co.jp' and url.path.startswith('/dp/') and not url.query,product
  href=product+'?'+urlencode({'tag':AFFILIATE_TAG});label='Amazonで見る'
 elif isbn in EBOOK_ISBNS:
  href='https://www.amazon.co.jp/s?'+urlencode({'k':isbn,'i':'digital-text','tag':AFFILIATE_TAG});label='Amazonで電子書籍を探す'
 else:return ''
 return f'<a class="{cls}" href="{e(href)}" target="_blank" rel="sponsored noopener noreferrer">{label} ↗</a>'
def source_label(b):
 return '版元ドットコムで詳細を見る' if urlsplit(b['url']).hostname in {'www.hanmoto.com','www01.hanmoto.com','hanmoto.com'} else '出版社で詳細を見る'
def affiliate_notice():return f'<p class="affiliate-notice">{AFFILIATE_NOTICE}</p>'
if PUBLISH:
 publication={x['id']:x['goals'] for x in json.loads((ROOT/'data/publication.json').read_text())}
 themes=[{**t,'goals':{g:items for g,items in t['goals'].items() if g in publication[t['id']]}} for t in themes if t['id'] in publication]
 used={x['book'] for t in themes for items in t['goals'].values() for x in items}
 books={k:b for k,b in books.items() if k in used}
 for b in books.values():
  c=b['cover'];f=ROOT/'assets/covers'/c['file']
  assert c['review_status']=='allowed-book-introduction' and f.exists() and hashlib.sha256(f.read_bytes()).hexdigest()==c['sha256'], b['title']
for t in themes: assert t['goals']
def book_url(k):return urljoin(BASE,f'books/{k}/')
def book_schema(k,b):
 meta=b['metadata']; c=b['cover']
 d={'@context':'https://schema.org','@type':'Book','@id':book_url(k)+'#book','url':book_url(k),'name':b['title'],'creditText':b['author'],'publisher':{'@type':'Organization','name':c['publisher']},'isbn':meta['isbn'].replace('-',''),'numberOfPages':meta['pages'],'image':urljoin(BASE,'assets/covers/'+c['file'])}
 # Keep complete publisher credits verbatim; don't turn editors/translators into authors.
 author=b['author'].removesuffix(' 著')
 if not re.search(r'[／/・]|訳|編|監|原作|絵|編集|著',author):
  d['author']=author
 if k in introductions:d['description']=introductions[k]
 if re.fullmatch(r'\d{4}-\d{2}-\d{2}',meta['published']):d['datePublished']=meta['published']
 return d
def theme_schema(t,path):
 return {'@context':'https://schema.org','@type':'CollectionPage','name':t['title'],'url':urljoin(BASE,path.removesuffix('index.html')),'mainEntity':[{'@type':'ItemList','name':GOALS[g][0]+'ときの3冊','numberOfItems':len(items),'itemListElement':[{'@type':'ListItem','position':i,'description':selection_text(x),'item':{'@type':'Book','@id':book_url(x['book'])+'#book','url':book_url(x['book']),'name':books[x['book']]['title']}} for i,x in enumerate(items,1)]} for g,items in t['goals'].items()]}
def shell(title,body,prefix='',path='',description='日々の悩みから、今の気持ちに合う3冊を探す選書サイト。',schema=None):
 path=path[:-10] if path.endswith('index.html') else path
 seo=f'<meta name="description" content="{e(description)}"><link rel="canonical" href="{e(urljoin(BASE,path))}">' if PUBLISH else '<meta name="robots" content="noindex,nofollow">'
 structured=f'<script type="application/ld+json">{json.dumps(schema,ensure_ascii=False).replace("<",chr(92)+"u003c")}</script>' if PUBLISH and schema else ''
 notice='' if PUBLISH else '<p>開発中のプレビュー（選書・書影・掲載条件は確認中）</p>'

 return f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{seo}{structured}<title>{e(title)} | その悩みに、3冊。</title><link rel="stylesheet" href="{prefix}assets/style.css"><link rel="icon" type="image/png" sizes="64x64" href="{prefix}assets/favicon.png?v={FAVICON_VERSION}"></head><body><header class="mast"><div class="wrap"><a class="brand" href="{prefix}index.html">その悩みに、<b>3冊。</b></a><nav class="nav"><a href="{prefix}index.html#find">悩みを探す</a><a href="{prefix}books/index.html">本の一覧</a></nav></div></header>{body}<footer class="footer"><div class="wrap"><div class="footer-grid"><div class="footer-main"><a class="footer-brand" href="{prefix}index.html">その悩みに、3冊。</a><p class="footer-description">読書の入口を提案する選書サイトです。</p><a class="footer-about" href="{prefix}about.html">このサイトについて</a></div><nav class="footer-sisters" aria-label="姉妹サイト"><p>姉妹サイト</p><a href="https://toi.3satsu.com/">その問いに、3冊。</a><a href="https://ehon.3satsu.com/">その子に、3冊。</a></nav></div><div class="footer-disclosure"><p>専門的な相談や治療を代替するものではありません。</p>{notice}<p>{ASSOCIATE_DISCLOSURE}</p></div></div></footer><script src="{prefix}assets/filter.js"></script><script src="{prefix}assets/mast-scroll.js"></script></body></html>'
def save(p,text):
 f=OUT/p; f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text)
def goal_buttons(attr,selected='',available=None):
 return '<div class="goals">'+''.join(f'<button class="goal" {attr}="{k}" aria-pressed="{str(k==selected).lower()}"><span class="number">0{i}</span><span class="label">{e(v[0])}</span><span class="desc">{e(v[1])}</span></button>' for i,(k,v) in enumerate(GOALS.items(),1) if available is None or k in available)+'</div>'
if OUT.exists():shutil.rmtree(OUT)
(OUT/'assets/covers').mkdir(parents=True,exist_ok=True)
for f in ['style.css','filter.js','favicon.svg','favicon.png','mast-scroll.js']:shutil.copyfile(ROOT/'assets'/f,OUT/'assets'/f)
for b in books.values():
 f=b['cover'].get('file')
 if f and (ROOT/'assets/covers'/f).exists():shutil.copyfile(ROOT/'assets/covers'/f,OUT/'assets/covers'/f)

cats=list(dict.fromkeys(t['category'] for t in themes))
cat_html='<div class="chips">'+''.join(f'<button class="chip" data-category-filter="{e(c)}" aria-pressed="{str(not c).lower()}">{e(c or "すべて")} <small>0</small></button>' for c in ['']+cats)+'</div>'
entries=[]
for t in themes:
 path=f'themes/{t["id"]}/index.html'
 search=' '.join([t['title'],t['category'],t['subcategory'],*t.get('aliases',[])]+[books[x['book']]['title']+' '+books[x['book']]['author'] for items in t['goals'].values() for x in items])
 entries.append(f'<a class="theme-card" href="{path}" data-href="{path}" data-category="{e(t["category"])}" data-subcategory="{e(t["subcategory"])}" data-goals="{" ".join(t["goals"])}" data-search="{e(search)}"><small>{e(t["category"])} / {e(t["subcategory"])}</small><h3>{e(t["title"])}</h3><span class="arrow"><span>{e(GOALS[next(iter(t["goals"]))][0]) if len(t["goals"])==1 else str(len(t["goals"]))+"つの読書の目的から"}</span><span>読む →</span></span></a>')
 panels=[]
 for goal,items in t['goals'].items():
  cards=[]
  for x in items:
   b=books[x["book"]]; c=b['cover'];file=c.get('file'); cover=f'<img src="../../assets/covers/{e(file)}" alt="{e(b["title"])}の書影">' if file and (ROOT/'assets/covers'/file).exists() else '<span class="noimg">書影確認中</span>'
   cards.append(f'<article class="book"><div class="cover">{cover}</div><h3><a href="../../books/{e(x["book"])}/index.html">{e(b["title"])}</a></h3><p class="author">{e(b["author"])} / {e(c["publisher"])}</p><p class="book-introduction">{e(selection_text(x))}</p><div class="credit">{e(c["credit"])}</div><div class="purchase-links"><span>{amazon_link(b,"amazon-link")}</span><a class="publisher-link" href="{e(b["url"])}" target="_blank" rel="noopener noreferrer">{source_label(b)} ↗</a></div></article>')
  panels.append(f'<section class="goal-panel" data-goal-panel="{goal}"><h2>{GOALS[goal][0]}ときの3冊</h2><div class="book-grid">{"".join(cards)}</div></section>')
 body=f'<main class="detail"><a class="back" href="../../index.html#find">← 悩みを探す</a><p class="eyebrow">{e(t["category"])} / {e(t["subcategory"])}</p><h1>{e(t["title"])}</h1><p class="intro">今、この悩みとどう向き合いたいですか。</p>{goal_buttons("data-goal-tab",next(iter(t["goals"])),t["goals"])}{affiliate_notice()}{"".join(panels)}</main>'
 first_goal, first_items=next(iter(t['goals'].items()))
 description=t['title']+'ときに。'+GOALS[first_goal][0]+'ときの3冊：'+'、'.join('『'+books[x['book']]['title']+'』' for x in first_items)+'。選書理由を紹介します。'
 save(path,shell(t['title']+'ときに読む本',body,'../../',path,description,theme_schema(t,path)))
motif='<div class="motif" aria-hidden="true"><svg viewBox="0 0 280 235" fill="none"><path d="M10 213h260" stroke="#bcb9b4"/><g transform="rotate(-12 70 205)"><rect x="36" y="40" width="52" height="170" fill="#e4e1db" stroke="#383735" stroke-width="1.5"/><path d="M44 46v158M53 65h24M53 71h18" stroke="#686662"/></g><g><rect x="103" y="18" width="63" height="193" fill="#343333"/><path d="M111 26v178M119 47h30M119 53h23" stroke="#cdcbc5"/><circle cx="134" cy="119" r="14" stroke="#aaa6a0"/><path d="M125 119h18M134 110v18" stroke="#aaa6a0"/></g><g transform="rotate(11 190 205)"><rect x="174" y="54" width="58" height="157" fill="#f9f8f5" stroke="#383735" stroke-width="1.5"/><path d="M182 60v144M190 78h27M190 84h21M190 168h27" stroke="#8d8984"/></g></svg></div>'
body=f'<main class="wrap"><section class="hero"><div><span class="eyebrow">A SMALL LIBRARY FOR YOURSELF</span><h1>答えのない日にも、<br>開ける本がある。</h1><p>今の悩みから、今の気持ちに合う3冊を。<br>ひとりで抱える日にも、本を選ぶ時間を。</p><a href="#find" class="cta">悩みから本を探す <span>↓</span></a></div>{motif}</section><section class="section" id="find"><span class="eyebrow">FIND YOUR THREE</span><h2>今、どんなことで悩んでいますか。</h2><p class="lead">具体的な悩みと、読書の目的から絞り込めます。</p><div class="finder"><p class="field-label">悩みを検索</p><input id="keyword" class="search" type="search" aria-label="悩みや本の名前" placeholder="例：自分に自信がない、仕事を辞めたい"><p class="field-label" style="margin-top:20px">カテゴリー</p>{cat_html}<div id="subcategories" hidden><p class="field-label">もっと絞り込む</p><div class="chips" id="subchips"></div></div><p class="field-label">どうしたいですか？</p>{goal_buttons("data-goal-filter")}</div><div class="results-head"><span id="result-count">{len(themes)}テーマ</span><span>{len(books)}冊を紹介</span></div><div class="list">{"".join(entries)}</div><p class="none" id="empty" hidden>条件に合うテーマはまだありません。</p><div class="pagination" hidden id="pagination"><button id="prev" class="chip">← 前へ</button><span id="page-label"></span><button id="next" class="chip">次へ →</button></div></section></main>'
save('index.html',shell('今の悩みから本を探す',body,path=''))
save('about.html',shell('このサイトについて','<main class="wrap about"><h1>このサイトについて</h1><p>「その悩みに、3冊。」は、今の悩みから、今の気持ちに合う本を探す選書サイトです。</p><section><h2>選書について</h2><p>同じ悩みでも、状況を変えたい日、自分の気持ちを整理したい日、少し休みたい日があります。その時々の目的に合わせ、3冊ずつ本を紹介します。</p><p>本は解決を約束するものではありません。紹介文は書誌と出版社の内容紹介をもとに選書の視点を記します。危険を感じたり、生活に支障があるときは、身近な人や専門家、公的な相談先に相談してください。</p></section><section><h2>書誌・書影について</h2><p>掲載テーマは、書誌・書影の条件を確認しながら順次増やします。書影は版元ドットコムの各書籍詳細で利用条件を確認し、または出版社の本紹介用途の条件に従い、加工せず掲載しています。書影は本の紹介にのみ使用しています。</p><p>各書籍の詳細ページにはISBNなどの書誌情報と、版元ドットコムまたは出版社で詳細を確認するためのリンクを掲載しています。</p></section><section><h2>アフィリエイトについて</h2><p>Amazonリンクはアソシエイトリンクです。リンク経由の購入により、紹介料を受け取る場合があります。選書は紹介料と切り離して行います。</p></section><section><h2>姉妹サイト</h2><ul class="about-sisters"><li><a href="https://toi.3satsu.com/">その問いに、3冊。</a><p>日々の問いから3冊の本を探す選書サイト。</p></li><li><a href="https://ehon.3satsu.com/">その子に、3冊。</a><p>子どもの日々の場面や気持ちに合わせて、3冊の絵本を探す選書サイト。</p></li></ul></section></main>',path='about.html'))
items=[]
for k,b in books.items():
 c=b['cover'];f=c.get('file')
 cover=f'<img src="../assets/covers/{e(f)}" alt="{e(b["title"])}の書影" loading="lazy">' if f and (OUT/'assets/covers'/f).exists() else '<span class="noimg">書影確認中</span>'
 items.append(f'<a class="book-tile" href="{e(k)}/index.html"><div class="cover">{cover}</div><strong>{e(b["title"])}</strong><span>{e(b["author"])} / {e(c["publisher"])}</span></a>')
 related=[]
 for t in themes:
  gs=[GOALS[g][0] for g,it in t['goals'].items() if any(x['book']==k for x in it)]
  if gs:related.append(f'<a class="theme-card" href="../../themes/{e(t["id"])}/index.html"><small>{e(" / ".join(gs))}</small><h3>{e(t["title"])}</h3><span class="arrow">読む →</span></a>')
 cover=f'<img src="../../assets/covers/{e(f)}" alt="{e(b["title"])}の書影">' if f and (OUT/'assets/covers'/f).exists() else '<span class="noimg">書影確認中</span>'
 meta=b.get('metadata',{})
 data=' / '.join(str(meta[a])+('ページ' if a=='pages' else '') for a in ('format','pages','published') if meta.get(a))
 isbn=f'<p class="author">ISBN：{e(meta["isbn"])}</p>' if meta.get('isbn') else ''
 book_intro=f'<p class="book-description">{e(introductions[k])}</p>' if k in introductions else ''
 body=f'<main class="detail"><a class="back" href="../index.html">← 本の一覧</a><div class="book-focus"><div class="cover">{cover}</div><div><p class="eyebrow">{e(c["publisher"])}</p><h1>{e(b["title"])}</h1><p>{e(b["author"])}</p><p class="author">{e(data)}</p>{isbn}<p class="credit">{e(c["credit"])}</p>{affiliate_notice()}<div class="purchase-links">{amazon_link(b,"amazon-link")}<a class="publisher-link" href="{e(b["url"])}" target="_blank" rel="noopener noreferrer">{source_label(b)} ↗</a></div></div></div>{book_intro}<section class="section"><h2>この本を選んだ悩み</h2><div class="list">{"".join(related)}</div></section></main>'
 save(f'books/{k}/index.html',shell(b['title']+' | 本の詳細',body,'../../',f'books/{k}/',b['title']+'（'+b['author']+'、'+c['publisher']+'）。書誌情報と、この本を紹介している悩み・読書の目的を確認できます。',book_schema(k,b)))
 save_path='books/index.html'
save(save_path,shell('本の一覧',f'<main class="wrap section"><span class="eyebrow">BOOKS</span><h2>本の一覧</h2><p class="lead">{len(books)}冊を掲載。気になった本からも悩みを探せます。</p><div class="book-index">{"".join(items)}</div></main>','../','books/'))
if PUBLISH:
 (OUT/'.nojekyll').touch()
 (OUT/'CNAME').write_text('nayami.3satsu.com\n')
 (OUT/'robots.txt').write_text('User-agent: *\nDisallow:\n\nSitemap: '+BASE+'sitemap.xml\n')
 import xml.etree.ElementTree as ET
 root=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
 for p in sorted(OUT.rglob('*.html')):
  path=p.relative_to(OUT).as_posix(); path=path[:-10] if path.endswith('index.html') else path
  ET.SubElement(ET.SubElement(root,'url'),'loc').text=urljoin(BASE,path)
 ET.ElementTree(root).write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
print(len(themes),'themes',len(books),'books')
