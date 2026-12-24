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
