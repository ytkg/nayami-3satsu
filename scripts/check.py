import json,pathlib,collections
p=pathlib.Path(__file__).resolve().parents[1]
c=json.loads((p/'data/theme-candidates.json').read_text())
s=json.loads((p/'data/selections.json').read_text())
b=json.loads((p/'data/books.json').read_text())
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
print('OK',len(c),'候補',len(s),'選書案',len(b),'冊',sum(len(x['goals'])*3 for x in s),'延べ冊数')
if (p/'docs').exists():
 from html.parser import HTMLParser
 import hashlib
 from urllib.parse import urlparse,unquote,parse_qs
 import xml.etree.ElementTree as ET
 pub=json.loads((p/'data/publication.json').read_text())
 mapping={t['id']:t for t in s}
 ids={x['id'] for x in pub};assert len(ids)==len(pub)
 used={x['book'] for r in pub for g in r['goals'] for x in mapping[r['id']]['goals'][g]}
 docs=p/'docs'
 assert len(list((docs/'themes').glob('*/index.html')))==len(ids)
 assert len(list((docs/'books').glob('*/index.html')))==len(used)
 expected=set()
 for k in used:
  cover=b[k]['cover'];assert cover['review_status']=='allowed-book-introduction'
  expected.add(cover['file']);f=docs/'assets/covers'/cover['file'];assert hashlib.sha256(f.read_bytes()).hexdigest()==cover['sha256']
 assert {a.name for a in (docs/'assets/covers').iterdir()}==expected
 class Parser(HTMLParser):
  def __init__(self):super().__init__();self.links=[];self.amazon=[]
  def handle_starttag(self,tag,attrs):
   self.links.extend(v for k,v in attrs if k in ['href','src'] and v)
   a=dict(attrs);u=urlparse(a.get('href',''))
   if tag=='a' and u.netloc=='www.amazon.co.jp':
    assert u.scheme=='https' and parse_qs(u.query).get('tag')==['ytkg04-22'],a
    assert {'sponsored','noopener','noreferrer'}<=set(a.get('rel','').split()) and a.get('target')=='_blank',a
    assert u.path.startswith('/dp/') or (u.path=='/s' and parse_qs(u.query).get('i')==['digital-text']),a
    self.amazon.append(a)
 affiliate_count=0
 for f in docs.rglob('*.html'):
  content=f.read_text();assert 'プレビュー' not in content and 'noindex' not in content
  ps=Parser();ps.feed(content);affiliate_count+=len(ps.amazon)
  assert 'Amazonのアソシエイトとして' in content
  if ps.amazon:assert 'Amazonリンク経由の購入により、紹介料を受け取る場合があります。' in content
  for url in ps.links:
   u=urlparse(url)
   if u.scheme or u.netloc or not u.path: continue
   target=f.parent/unquote(u.path)
   if target.is_dir():target/= 'index.html'
   assert target.is_file(),(str(f),url)
 urls=ET.parse(docs/'sitemap.xml').getroot()
 assert len(urls)==len(list(docs.rglob('*.html')))
 assert affiliate_count >= len(used),affiliate_count
 print('AFFILIATE OK',affiliate_count,'links; disclosure and sponsorship verified')
 print('PRODUCTION OK',len(ids),'themes',len(used),'books',len(urls),'pages',sum(len(r['goals']) for r in pub),'goal sets')
