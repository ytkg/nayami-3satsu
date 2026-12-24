const cards=[...document.querySelectorAll('.theme-card')];
const q=document.querySelector('#keyword');
const cats=[...document.querySelectorAll('[data-category-filter]')];
const goalButtons=[...document.querySelectorAll('[data-goal-filter]')];
let category='',subcategory='',goal='',page=1;
const size=24;
const clean=x=>x.normalize('NFKC').toLowerCase().trim();
function filter(){
 const terms=clean(q?.value||'').split(/\s+/).filter(Boolean);
 const matches=c=>terms.every(t=>clean(c.dataset.search).includes(t))&&(!goal||c.dataset.goals.split(' ').includes(goal));
 const inCat=c=>matches(c)&&(!category||category===c.dataset.category);
 const result=cards.filter(c=>inCat(c)&&(!subcategory||subcategory===c.dataset.subcategory));
 const pages=Math.max(1,Math.ceil(result.length/size));page=Math.min(page,pages);
 const visible=new Set(result.slice((page-1)*size,page*size));
 for(const c of cards){c.hidden=!visible.has(c);c.href=c.dataset.href+(goal?'?goal='+goal:'');}
 for(const b of cats){let value=b.dataset.categoryFilter;b.querySelector('small').textContent=cards.filter(c=>matches(c)&&(!value||c.dataset.category===value)).length;b.setAttribute('aria-pressed',String(value===category));}
 const panel=document.querySelector('#subcategories');panel.hidden=!category;
 const sub=document.querySelector('#subchips');sub.replaceChildren();
 if(category){for(const key of ['',...new Set(cards.filter(c=>c.dataset.category===category).map(c=>c.dataset.subcategory))]){const n=cards.filter(c=>inCat(c)&&(!key||key===c.dataset.subcategory)).length;if(n===0&&key!==subcategory)continue;const btn=document.createElement('button');btn.className='chip';btn.setAttribute('aria-pressed',String(key===subcategory));btn.append(document.createTextNode(key||'すべて'));const count=document.createElement('small');count.textContent=n;btn.append(count);btn.onclick=()=>{subcategory=key;page=1;filter()};sub.append(btn);}}
 for(const b of goalButtons)b.setAttribute('aria-pressed',String(b.dataset.goalFilter===goal));
 document.querySelector('#result-count').textContent=result.length+'テーマ';document.querySelector('#empty').hidden=result.length!==0;
 document.querySelector('#pagination').hidden=pages===1;document.querySelector('#page-label').textContent=page+' / '+pages;document.querySelector('#prev').disabled=page===1;document.querySelector('#next').disabled=page===pages;
}
if(q){q.addEventListener('input',()=>{page=1;filter()});for(const b of cats)b.addEventListener('click',()=>{category=b.dataset.categoryFilter;subcategory='';page=1;filter()});for(const b of goalButtons)b.addEventListener('click',()=>{goal=goal===b.dataset.goalFilter?'':b.dataset.goalFilter;page=1;filter()});for(const [id,step] of [['#prev',-1],['#next',1]])document.querySelector(id).addEventListener('click',()=>{page+=step;filter();document.querySelector('.results-head').scrollIntoView()});filter()}
const tabs=[...document.querySelectorAll('[data-goal-tab]')];if(tabs.length){const panels=[...document.querySelectorAll('[data-goal-panel]')];let selected=new URLSearchParams(location.search).get('goal');if(!tabs.some(b=>b.dataset.goalTab===selected))selected=tabs[0].dataset.goalTab;function show(){for(const b of tabs)b.setAttribute('aria-pressed',String(b.dataset.goalTab===selected));for(const p of panels)p.hidden=p.dataset.goalPanel!==selected;}for(const b of tabs)b.addEventListener('click',()=>{selected=b.dataset.goalTab;show()});show()}
