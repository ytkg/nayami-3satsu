import hashlib
import json,pathlib,collections,re
p=pathlib.Path(__file__).resolve().parents[1]
c=json.loads((p/'data/theme-candidates.json').read_text())
s=json.loads((p/'data/selections.json').read_text())
b=json.loads((p/'data/books.json').read_text())
introductions=json.loads((p/'data/book-introductions.json').read_text())
assert all(k in b and isinstance(v,str) and v.strip() and v.endswith('。') for k,v in introductions.items())
assert len({x['id'] for x in c})==len(c)
assert len({x['title'] for x in c})==len(c)
lookup={x['id']:x for x in c}
assert len({x['id'] for x in s})==len(s)
used=set()
for x in s:
 assert all(x[k]==lookup[x['id']][k] for k in ['title','category','subcategory'])
 assert set(x['goals'])<= {'change','understand','rest'}
 assert x['goals']
 aliases=x.get('aliases',[])
 assert isinstance(aliases,list) and all(isinstance(a,str) and a.strip() for a in aliases) and len(aliases)==len(set(aliases)),x['id']
 within=[]
 for items in x['goals'].values():
  assert len(items)==3
  assert len({a['book'] for a in items})==3
  for a in items:
   assert a['book'] in b and a['reason'].strip(); used.add(a['book']);within.append(a['book'])
 assert len(within)==len(set(within)),x['id']
assert used==set(b)
assert all(x['cover']['credit'] and x['url'].startswith('https://') and x['cover']['review_status'] for x in b.values())
for k,book in b.items():
 cover=book['cover']
 if cover.get('rights_url')=='https://www.hanmoto.com/use_bibliographic_information':
  assert cover['source']==cover['evidence']=='https://www.hanmoto.com/bd/isbn/'+book['metadata']['isbn'].replace('-',''),k
  assert cover['image'].startswith(('https://img.hanmoto.com/','https://cover.openbd.jp/')),k
  assert '書影利用可' in cover['conditions'] and '連絡不要' in cover['conditions'],k
 imprint=re.search(r'（([^（）]+)刊）$',cover['credit'])
 if imprint:
  publisher={'新潮新書':'新潮社','新潮文庫':'新潮社'}.get(imprint.group(1),imprint.group(1))
  assert publisher==cover['publisher'],(k,publisher,cover['publisher'])

print('OK',len(c),'候補',len(s),'選書案',len(b),'冊',sum(len(x['goals'])*3 for x in s),'延べ冊数')
if (p/'docs').exists():
 from html.parser import HTMLParser
 import hashlib,html
 from urllib.parse import urlparse,unquote,parse_qs,urljoin
 import xml.etree.ElementTree as ET
 pub=json.loads((p/'data/publication.json').read_text())
 mapping={t['id']:t for t in s}
 ids={x['id'] for x in pub};assert len(ids)==len(pub)
 used={x['book'] for r in pub for g in r['goals'] for x in mapping[r['id']]['goals'][g]}
 docs=p/'docs'
 favicon=(p/'assets/favicon.png').read_bytes()
 assert favicon[:8]==b'\x89PNG\r\n\x1a\n' and favicon[12:16]==b'IHDR'
 assert int.from_bytes(favicon[16:20],'big')==int.from_bytes(favicon[20:24],'big')==64
 assert favicon==(docs/'assets/favicon.png').read_bytes()
 base="https://nayami.3satsu.com/"
 assert (docs/"robots.txt").read_text()=="User-agent: *\nDisallow:\n\nSitemap: "+base+"sitemap.xml\n"
 assert len(list((docs/'themes').glob('*/index.html')))==len(ids)
 assert len(list((docs/'books').glob('*/index.html')))==len(used)
 expected=set()
 for k in used:
  cover=b[k]['cover'];assert cover['review_status']=='allowed-book-introduction'
  expected.add(cover['file']);f=docs/'assets/covers'/cover['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==cover['sha256']
 assert {a.name for a in (docs/'assets/covers').iterdir()}==expected
 class Parser(HTMLParser):
  def __init__(self):super().__init__();self.links=[];self.amazon=[];self.schemas=[];self.structured=False;self.canonical=None
  def handle_starttag(self,tag,attrs):
   self.links.extend(v for k,v in attrs if k in ['href','src'] and v)
   a=dict(attrs)
   if tag=='script' and a.get('type')=='application/ld+json':self.structured=True
   if tag=='link' and a.get('rel')=='canonical':self.canonical=a['href']
   u=urlparse(a.get('href',''))
   if tag=='a' and u.netloc=='www.amazon.co.jp':
    assert u.scheme=='https' and parse_qs(u.query).get('tag')==['ytkg04-22'],a
    assert {'sponsored','noopener','noreferrer'}<=set(a.get('rel','').split()) and a.get('target')=='_blank',a
    assert u.path.startswith('/dp/') or (u.path=='/s' and parse_qs(u.query).get('i')==['digital-text']),a
    self.amazon.append(a)
  def handle_data(self,data):
   if self.structured:self.schemas.append(json.loads(data))
  def handle_endtag(self,tag):
   if tag=='script':self.structured=False
 affiliate_count=0
 expected_urls=set()
 pub_goals={r['id']:r['goals'] for r in pub}
 goal_names={'change':'状況を変えたい','understand':'気持ちを整理したい','rest':'少し休みたい'}
 for f in docs.rglob('*.html'):
  content=f.read_text();assert 'プレビュー' not in content and 'noindex' not in content
  ps=Parser();ps.feed(content);affiliate_count+=len(ps.amazon)
  rel=f.relative_to(docs).as_posix()
  assert ps.canonical==urljoin(base,rel.removesuffix('index.html')),rel
  expected_urls.add(ps.canonical)
  parts=rel.split('/')
  if len(parts)==3 and parts[0]=='books':
   k=parts[1];book=b[k];meta=book['metadata']
   assert len(ps.schemas)==1 and ps.schemas[0]['@type']=='Book',rel
   schema=ps.schemas[0]
   assert schema['url']==ps.canonical and schema['@id']==ps.canonical+'#book',rel
   assert schema['name']==book['title'] and schema['creditText']==book['author'],rel
   assert schema['publisher']['name']==book['cover']['publisher'],rel
   assert schema['isbn']==meta['isbn'].replace('-','') and schema['numberOfPages']==meta['pages'],rel
   if k in introductions:
    assert schema['description']==introductions[k] and f'<p class="book-description">{html.escape(introductions[k])}</p>' in content,rel
   assert html.escape(meta['isbn']) in content and book['url'] in content,rel
  elif len(parts)==3 and parts[0]=='themes':
   k=parts[1];theme=mapping[k]
   assert len(ps.schemas)==1 and ps.schemas[0]['@type']=='CollectionPage',rel
   schema=ps.schemas[0]
   assert schema['name']==theme['title'] and schema['url']==ps.canonical,rel
   groups={x['name']:x for x in schema['mainEntity']}
   assert set(groups)=={goal_names[g]+'ときの3冊' for g in pub_goals[k]},rel
   for g in pub_goals[k]:
    group=groups[goal_names[g]+'ときの3冊']
    assert group['@type']=='ItemList' and group['numberOfItems']==len(group['itemListElement'])==3,rel
    for i,(item,selection) in enumerate(zip(group['itemListElement'],theme['goals'][g]),1):
     bookid=selection['book']
     text=introductions.get(bookid,'')+selection['reason']
     assert item['position']==i and item['description']==text,rel
     assert item['item']['name']==b[bookid]['title'] and item['item']['url']==urljoin(base,f'books/{bookid}/'),rel
     assert f'<p class="book-introduction">{html.escape(text)}</p>' in content,rel
  else:assert not ps.schemas,rel
  footer=content.split('<footer class="footer">',1)[1].split('</footer>',1)[0]
  assert '<nav class="footer-sisters" aria-label="姉妹サイト">' in footer,rel
  assert re.findall(r'<a href="([^"]+)">その(?:問い|子)に、3冊。</a>',footer)==['https://toi.3satsu.com/','https://ehon.3satsu.com/'],rel
  prefix='../'*(len(parts)-1)
  assert f'<link rel="icon" type="image/png" sizes="64x64" href="{prefix}assets/favicon.png?v={hashlib.sha256(favicon).hexdigest()[:12]}">' in content,rel
  assert len(re.findall(r'<link rel="icon"[^>]*>',content))==1,rel
  assert f'<script src="{prefix}assets/mast-scroll.js"></script>' in content,rel
  assert f'href="{prefix}index.html">その悩みに、3冊。</a>' in footer,rel
  assert f'href="{prefix}about.html">このサイトについて</a>' in footer,rel
  assert '専門的な相談や治療を代替するものではありません。' in footer,rel
  assert 'Amazonのアソシエイトとして、「その悩みに、3冊。」は適格販売により収入を得ています。' in footer,rel
  if rel=='about.html':
   main=content.split('<main class="wrap about">',1)[1].split('</main>',1)[0]
   assert '<h1>このサイトについて</h1>' in main,rel
   assert re.findall(r'<h2>(.*?)</h2>',main)==['選書について','書誌・書影について','アフィリエイトについて','姉妹サイト'],rel
   assert '公的な相談先に相談してください。' in main,rel
   assert all(url in main for url in ['https://toi.3satsu.com/','https://ehon.3satsu.com/']),rel
  if ps.amazon:assert 'Amazonリンク経由の購入により、紹介料を受け取る場合があります。' in content
  for url in ps.links:
   u=urlparse(url)
   if u.scheme or u.netloc or not u.path: continue
   target=f.parent/unquote(u.path)
   if target.is_dir():target/= 'index.html'
   assert target.is_file(),(str(f),url)
 urls=ET.parse(docs/'sitemap.xml').getroot()
 assert len(urls)==len(expected_urls)==len(list(docs.rglob('*.html')))
 assert {x[0].text for x in urls}==expected_urls
 print('AIO OK: robots.txt, canonicals, sitemap, visible ISBNs and selection JSON-LD aligned')
 assert affiliate_count >= len(used),affiliate_count
 print('AFFILIATE OK',affiliate_count,'links; disclosure and sponsorship verified')
 print('INTRODUCTIONS',len(set(introductions)&used),'/',len(used),'books',sum(x['book'] in introductions for r in pub for g in r['goals'] for x in mapping[r['id']]['goals'][g]),'/' ,sum(len(r['goals'])*3 for r in pub),'selections')
 reviews=json.loads((p/'data/reviewed-selections.json').read_text())
 reviewed=sum(reviews.get(r['id']+'|'+g+'|'+x['book'])==hashlib.sha256((introductions.get(x['book'],'')+x['reason']).encode()).hexdigest() for r in pub for g in r['goals'] for x in mapping[r['id']]['goals'][g])
 print('REVIEWED REASONS',reviewed,'/',sum(len(r['goals'])*3 for r in pub))
 print('PRODUCTION OK',len(ids),'themes',len(used),'books',len(urls),'pages',sum(len(r['goals']) for r in pub),'goal sets')
