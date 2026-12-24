from pathlib import Path
import json,html,shutil
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'preview'
books=json.loads((ROOT/'data/books.json').read_text()); themes=json.loads((ROOT/'data/selections.json').read_text())
GOALS={'change':('状況を変えたい','行動のヒントを見つける'),'understand':('気持ちを整理したい','考え方や見方を広げる'),'rest':('少し休みたい','物語や日々の言葉にふれる')}
e=html.escape
def shell(title,body,prefix=''):
 return f'<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{e(title)} | その悩みに、3冊。</title><link rel="stylesheet" href="{prefix}assets/style.css"></head><body><header class="mast"><div class="wrap"><a class="brand" href="{prefix}index.html">その悩みに、<b>3冊。</b></a><nav class="nav"><a href="{prefix}index.html#find">悩みを探す</a><a href="{prefix}about.html">サイトについて</a></nav></div></header>{body}<footer class="footer"><div class="wrap"><p>その悩みに、3冊。</p><p>読書の入口を提案する選書サイトです。専門的な相談や治療を代替するものではありません。</p><p>開発中のプレビュー（選書・書影・掲載条件は確認中）</p></div></footer><script src="{prefix}assets/filter.js"></script></body></html>'
def save(p,text):
 f=OUT/p; f.parent.mkdir(parents=True,exist_ok=True);f.write_text(text)
def goal_buttons(attr,selected=''):
 return '<div class="goals">'+''.join(f'<button class="goal" {attr}="{k}" aria-pressed="{str(k==selected).lower()}"><span class="number">0{i}</span><span class="label">{e(v[0])}</span><span class="desc">{e(v[1])}</span></button>' for i,(k,v) in enumerate(GOALS.items(),1))+'</div>'
if OUT.exists():shutil.rmtree(OUT)
shutil.copytree(ROOT/'assets',OUT/'assets')
cats=list(dict.fromkeys(t['category'] for t in themes))
cat_html='<div class="chips">'+''.join(f'<button class="chip" data-category-filter="{e(c)}" aria-pressed="{str(not c).lower()}">{e(c or "すべて")} <small>0</small></button>' for c in ['']+cats)+'</div>'
entries=[]
for t in themes:
 path=f'themes/{t["id"]}/index.html'
 search=' '.join([t['title'],t['category'],t['subcategory']]+[books[x['book']]['title'] for items in t['goals'].values() for x in items])
 entries.append(f'<a class="theme-card" href="{path}" data-href="{path}" data-category="{e(t["category"])}" data-subcategory="{e(t["subcategory"])}" data-goals="{" ".join(t["goals"])}" data-search="{e(search)}"><small>{e(t["category"])} / {e(t["subcategory"])}</small><h3>{e(t["title"])}</h3><span class="arrow"><span>3つの読書の目的から</span><span>読む →</span></span></a>')
 panels=[]
 for goal,items in t['goals'].items():
  cards=[]
  for x in items:
   b=books[x["book"]]; c=b['cover'];file=c.get('file'); cover=f'<img src="../../assets/covers/{e(file)}" alt="{e(b["title"])}の書影">' if file and (ROOT/'assets/covers'/file).exists() else '<span class="noimg">書影確認中</span>'
   cards.append(f'<article class="book"><div class="cover">{cover}</div><h3>{e(b["title"])}</h3><p class="author">{e(b["author"])} / {e(c["publisher"])}</p><p>{e(x["reason"])}</p><div class="credit">{e(c["credit"])}</div><a class="source" href="{e(b["url"])}" target="_blank" rel="noopener noreferrer">出版社で詳細を見る ↗</a></article>')
  panels.append(f'<section class="goal-panel" data-goal-panel="{goal}"><h2>{GOALS[goal][0]}ときの3冊</h2><div class="book-grid">{"".join(cards)}</div></section>')
 body=f'<main class="detail"><a class="back" href="../../index.html#find">← 悩みを探す</a><p class="eyebrow">{e(t["category"])} / {e(t["subcategory"])}</p><h1>{e(t["title"])}</h1><p class="intro">今、この悩みとどう向き合いたいですか。</p>{goal_buttons("data-goal-tab","change")}{"".join(panels)}</main>'
 save(path,shell(t['title'],body,'../../'))
motif='<div class="motif" aria-hidden="true"><svg viewBox="0 0 280 235" fill="none"><path d="M10 213h260" stroke="#bcb9b4"/><g transform="rotate(-12 70 205)"><rect x="36" y="40" width="52" height="170" fill="#e4e1db" stroke="#383735" stroke-width="1.5"/><path d="M44 46v158M53 65h24M53 71h18" stroke="#686662"/></g><g><rect x="103" y="18" width="63" height="193" fill="#343333"/><path d="M111 26v178M119 47h30M119 53h23" stroke="#cdcbc5"/><circle cx="134" cy="119" r="14" stroke="#aaa6a0"/><path d="M125 119h18M134 110v18" stroke="#aaa6a0"/></g><g transform="rotate(11 190 205)"><rect x="174" y="54" width="58" height="157" fill="#f9f8f5" stroke="#383735" stroke-width="1.5"/><path d="M182 60v144M190 78h27M190 84h21M190 168h27" stroke="#8d8984"/></g></svg></div>'
body=f'<main class="wrap"><section class="hero"><div><span class="eyebrow">A SMALL LIBRARY FOR YOURSELF</span><h1>答えのない日にも、<br>開ける本がある。</h1><p>今の悩みから、今の気持ちに合う3冊を。<br>ひとりで抱える日にも、本を選ぶ時間を。</p><a href="#find" class="cta">悩みから本を探す <span>↓</span></a></div>{motif}</section><section class="section" id="find"><span class="eyebrow">FIND YOUR THREE</span><h2>今、どんなことで悩んでいますか。</h2><p class="lead">具体的な悩みと、読書の目的から絞り込めます。</p><div class="finder"><p class="field-label">悩みを検索</p><input id="keyword" class="search" type="search" aria-label="悩みや本の名前" placeholder="例：自分に自信がない、仕事を辞めたい"><p class="field-label" style="margin-top:20px">カテゴリー</p>{cat_html}<div id="subcategories" hidden><p class="field-label">もっと絞り込む</p><div class="chips" id="subchips"></div></div><p class="field-label">どうしたいですか？</p>{goal_buttons("data-goal-filter")}</div><div class="results-head"><span id="result-count">{len(themes)}テーマ</span><span>選書を確認中のプレビュー</span></div><div class="list">{"".join(entries)}</div><p class="none" id="empty" hidden>条件に合うテーマはまだありません。</p><div class="pagination" hidden id="pagination"><button id="prev" class="chip">← 前へ</button><span id="page-label"></span><button id="next" class="chip">次へ →</button></div></section></main>'
save('index.html',shell('今の悩みから本を探す',body))
save('about.html',shell('このサイトについて','<main class="detail"><h1>その悩みに、3冊。</h1><p>同じ悩みでも、状況を変えたい日、自分の気持ちを整理したい日、少し休みたい日があります。その時々の目的に合わせ、3冊ずつ本を紹介するサイトです。</p><p>本は解決を約束するものではありません。紹介文は書誌と出版社の内容紹介をもとに選書の視点を記します。危険を感じたり、生活に支障があるときは、身近な人や専門家、公的な相談先に相談してください。</p><p>現在は開発中のプレビューです。</p></main>'))
print(len(themes),'themes',len(books),'books')
