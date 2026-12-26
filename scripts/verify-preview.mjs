import fs from 'node:fs';
import assert from 'node:assert/strict';
const d=process.argv[2], folder=process.argv[3]||'preview', profile=process.argv[4]||d+'/cdp', port=Number(fs.readFileSync(profile+'/DevToolsActivePort','utf8').split('\n')[0]);
const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
const ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
await new Promise((res,rej)=>{ws.onopen=res;ws.onerror=rej;});
let id=0, pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data); if(m.id){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);}};
const cmd=(method,params={})=>new Promise((resolve,reject)=>{const n=++id;pending.set(n,{resolve,reject});ws.send(JSON.stringify({id:n,method,params}));});
const evaljs=async expression=>(await cmd('Runtime.evaluate',{expression,returnByValue:true})).result.value;
const pause=ms=>new Promise(r=>setTimeout(r,ms));
await cmd('Page.enable');await cmd('Runtime.enable');
await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true});
await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/index.html'});await pause(900);
const selections=JSON.parse(fs.readFileSync(d+'/data/selections.json','utf8'));const pub=JSON.parse(fs.readFileSync(d+'/data/publication.json','utf8'));const records=folder==='docs'?selections.filter(x=>pub.some(y=>y.id===x.id)):selections;const work=records.filter(x=>x.category==='仕事・キャリア').length;const bookCount=folder==='docs'?new Set(pub.flatMap(x=>x.goals.flatMap(g=>selections.find(t=>t.id===x.id).goals[g].map(n=>n.book)))).size:new Set(selections.flatMap(x=>Object.values(x.goals).flat().map(n=>n.book))).size;assert.deepEqual(await evaljs('({w:innerWidth,d:document.documentElement.scrollWidth,n:document.querySelector("#result-count").textContent})'),{w:390,d:390,n:records.length+'テーマ'});if(records.length>24){assert.equal(await evaljs('document.querySelectorAll(".theme-card:not([hidden])").length'),24);assert.equal(await evaljs('document.querySelector("#next").click();document.querySelector("#page-label").textContent'),'2 / '+Math.ceil(records.length/24));}
fs.writeFileSync(d+'/mobile.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
assert.equal(await evaljs('document.querySelector("[data-category-filter=\\\"仕事・キャリア\\\"]").click();document.querySelector("#result-count").textContent'),work+'テーマ');
assert.equal(await evaljs('document.querySelector("#keyword").value="仕事を辞めたい";document.querySelector("#keyword").dispatchEvent(new Event("input"));document.querySelector("#result-count").textContent'),'1テーマ');
assert.equal(await evaljs('document.querySelector("[data-goal-filter=rest]").click();document.querySelector(".theme-card:not([hidden])").href.endsWith("?goal=rest")'),true);
// Alias and selected-purpose regression checks against the browser matcher.
const setQuery=async value=>await evaljs(`document.querySelector("#keyword").value=${JSON.stringify(value)};document.querySelector("#keyword").dispatchEvent(new Event("input"));[...document.querySelectorAll(".theme-card:not([hidden])")].map(c=>c.dataset.href)`);
await evaljs('document.querySelector("[data-goal-filter=rest]").click();document.querySelectorAll("[data-category-filter]")[0].click()');
for(const [query,target] of [['会社を辞めたい','n010-01'],['会社 辞めたい','n010-01'],['退職するか迷う','n010-01'],['職場に馴染めない','n005-02'],['仕事で失敗した','n007-01'],['完璧にできないなら始められない','n044-01'],['本を買って満足','n091-01'],['読書が続かない','n091-02']]){
 const matches=await setQuery(query);
 assert.ok(matches.includes('themes/'+target+'/index.html'),query+': '+matches.join(','));
}
assert.equal((await setQuery('存在しない悩みxyz999999')).length,0);
await setQuery('会社 辞めたい');
assert.equal(await evaljs('document.querySelector("[data-goal-filter=rest]").click();document.querySelector(".theme-card:not([hidden])").href.endsWith("?goal=rest")'),true);
await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/themes/n010-01/index.html?goal=rest'});await pause(700);
assert.deepEqual(await evaljs('({w:innerWidth,d:document.documentElement.scrollWidth,num:document.querySelector(".goal-panel:not([hidden])").querySelectorAll(".book").length,goal:document.querySelector(".goal-panel:not([hidden])").dataset.goalPanel})'),{w:390,d:390,num:3,goal:'rest'});
await evaljs('document.querySelector("[data-goal-tab=change]").click()');await pause(100);
fs.writeFileSync(d+'/detail.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
await cmd('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});
await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/index.html'});await pause(700);
assert.ok(await evaljs('document.documentElement.scrollWidth<=1280'));
fs.writeFileSync(d+'/desktop.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
if(folder==='docs'){await cmd('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:2,mobile:true});await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/themes/n037-02/index.html'});await pause(500);assert.deepEqual(await evaljs('[...document.querySelectorAll("[data-goal-tab]")].map(x=>x.dataset.goalTab)'),['understand','rest']);assert.equal(await evaljs('document.querySelector(".goal-panel:not([hidden])").querySelectorAll(".book").length'),3);await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/books/index.html'});await pause(500);assert.equal(await evaljs('document.querySelectorAll(".book-tile").length'),bookCount);assert.equal(await evaljs('document.documentElement.scrollWidth'),390)}
if(folder==='docs'){
  for (const width of [390,1280]){
    await cmd('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:width===390});
    await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/books/c-own-work/index.html'});await pause(600);
    assert.ok(await evaljs('document.documentElement.scrollWidth')<=width);
    assert.equal(await evaljs('document.querySelector(".amazon-link").href'),"https://www.amazon.co.jp/dp/4480425578?tag=ytkg04-22");
    assert.ok(await evaljs('document.querySelector(".affiliate-notice").getBoundingClientRect().height>0'));
    fs.writeFileSync(d+'/affiliate-book-'+width+'.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
    await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/themes/n010-01/index.html'});await pause(500);
    assert.ok(await evaljs('document.documentElement.scrollWidth')<=width);
    assert.equal(await evaljs('document.querySelector(".goal-panel:not([hidden])").querySelectorAll(".amazon-link").length'),3);
    await evaljs('document.querySelector(".book").scrollIntoView({block:"start",behavior:"instant"})');await pause(300);
    fs.writeFileSync(d+'/affiliate-theme-'+width+'.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
  }
}
if(folder==='docs'){
  for(const width of [390,1280]){
    await cmd('Emulation.setDeviceMetricsOverride',{width,height:844,deviceScaleFactor:1,mobile:width===390});
    for(const route of ['index.html','about.html','themes/n010-01/index.html','books/c-own-work/index.html']){
      await cmd('Page.navigate',{url:'file://'+d+'/'+folder+'/'+route});await pause(400);
      const info=await evaljs(`(()=>{
        const footer=document.querySelector('.footer'),grid=footer.querySelector('.footer-grid'),legal=footer.querySelector('.footer-disclosure'),sisters=footer.querySelector('.footer-sisters');
        const style=getComputedStyle(grid);
        return {overflow:document.documentElement.scrollWidth,viewport:document.documentElement.clientWidth,
          columns:style.gridTemplateColumns.split(' ').length,pad:getComputedStyle(footer).paddingTop,
          label:sisters.getAttribute('aria-label'),
          links:[...sisters.querySelectorAll('a')].map(a=>[a.href,a.target,a.textContent]),
          home:footer.querySelector('.footer-brand').href,
          about:footer.querySelector('.footer-about').href,
          legal:legal.textContent}
      })()`);
      assert.equal(info.overflow,info.viewport);
      assert.ok(info.viewport<=width);
      assert.equal(info.columns,width===390?1:2);
      assert.equal(info.pad,width===390?'24px':'32px');
      assert.equal(info.label,'姉妹サイト');
      assert.deepEqual(info.links,[['https://toi.3satsu.com/','','その問いに、3冊。'],['https://ehon.3satsu.com/','','その子に、3冊。']]);
      assert.equal(info.home,'file://'+d+'/'+folder+'/index.html');
      assert.equal(info.about,'file://'+d+'/'+folder+'/about.html');
      assert.ok(info.legal.includes('専門的な相談や治療を代替するものではありません。'));
      assert.ok(info.legal.includes('Amazonのアソシエイトとして'));
      assert.equal(await evaljs('getComputedStyle(document.querySelector(".mast")).position'),'sticky');
      if(route==='index.html'){
        await evaljs('window.scrollTo({top:0,behavior:"instant"})');await pause(250);
        const mast=await evaljs('({height:document.querySelector(".mast").offsetHeight,top:document.querySelector(".mast").getBoundingClientRect().top,padding:parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)})');
        assert.equal(mast.top,0);assert.equal(mast.padding,mast.height);
        await evaljs('window.scrollTo({top:300,behavior:"instant"})');await pause(350);
        assert.ok(await evaljs('document.querySelector(".mast").classList.contains("is-tucked")'));
        const hidden=await evaljs('({top:document.querySelector(".mast").getBoundingClientRect().top,y:scrollY,pointer:getComputedStyle(document.querySelector(".mast")).pointerEvents,main:document.querySelector("main").getBoundingClientRect().top+scrollY})');
        assert.ok(hidden.top<=-mast.height+1);assert.equal(hidden.pointer,'none');
        await evaljs('window.scrollTo({top:280,behavior:"instant"})');await pause(350);
        const visible=await evaljs('({top:document.querySelector(".mast").getBoundingClientRect().top,y:scrollY,pointer:getComputedStyle(document.querySelector(".mast")).pointerEvents,main:document.querySelector("main").getBoundingClientRect().top+scrollY})');
        assert.equal(visible.top,0);assert.equal(visible.pointer,'auto');assert.equal(hidden.main,visible.main);
        await evaljs('window.scrollTo({top:0,behavior:"instant"})');await pause(250);
        await evaljs('document.querySelector(".mast .nav a").click()');await pause(1000);
        const anchorTop=await evaljs('document.querySelector("#find").getBoundingClientRect().top');
        assert.ok(anchorTop>=mast.height-1&&anchorTop<=mast.height+2,anchorTop);
      }
      if(route==='about.html'){
        assert.equal(await evaljs('document.querySelector(".about h1").textContent'),'このサイトについて');
        assert.deepEqual(await evaljs('[...document.querySelectorAll(".about h2")].map(h=>h.textContent)'),['選書について','書誌・書影について','アフィリエイトについて','姉妹サイト']);
        assert.equal(await evaljs('getComputedStyle(document.querySelector(".about")).paddingTop'),width===390?'28px':'40px');
        fs.writeFileSync(d+'/about-'+width+'.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
        await evaljs('document.querySelector(".footer").scrollIntoView({block:"end",behavior:"instant"})');await pause(200);
        fs.writeFileSync(d+'/footer-'+width+'.png',Buffer.from((await cmd('Page.captureScreenshot',{format:'png'})).data,'base64'));
      }
    }
  }
}
console.log('mobile/desktop layout, category count, search, goal filters, detail tabs, book list, shared footer and About OK');ws.close();
