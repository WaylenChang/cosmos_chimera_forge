// Exercise the offline page using the same browser as the live player.
const tab=require('../../cdp.cjs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict'),fs=require('node:fs');
const dir='.local/rebuild40/poles/K/';
(async()=>{
 for(const w of [1430,420]){
  await tab(pathToFileURL(dir+'index.html').href,async({wait,ev,send})=>{
   await wait("document.querySelectorAll('#list button').length===36 && document.querySelector('#sheet').naturalWidth>0",15000);
   const layout=await ev("({width:document.body.scrollWidth,inner:innerWidth,scroll:scrollY})");
   console.log(layout);assert(layout.width<=layout.inner);
   const sample=await ev(`rows.map(r=>{pick(r.i);return [$('play').href,$('title').textContent,$('sheet').naturalWidth,$('plot').children.length]})`);
   const receipt=JSON.parse(fs.readFileSync(dir+'focus.json'));
   sample.forEach(([url,title,width,n],i)=>{assert.equal(url,receipt[i].url);assert(n>=4);assert(title.includes(' · '))});
   for(const [label,n] of [['命中頓挫',5],['保留觀察',2],['支撐腳',4],['局部修正',25],['',36]]){
    assert.equal(await ev("$('filter').value='"+label+"';list();$('list').children.length"),n);
   }
   assert.equal(await ev("$('query').value='狂野亂舞';list();$('list').children.length"),1);
   await ev("$('query').value='';list();pick(33);$('next').click()");
   assert.equal(await ev("$('play').href.split('frame=')[1]"),'271');
   await ev("pick(22);$('marks').querySelector('[data-t=\"204\"]').click()");
   assert.equal(await ev("$('play').href.split('frame=')[1]"),'204');
   assert.equal(await ev("$('sheet').getAttribute('src')"),'peak-22-204.jpg');
   await ev("pick(18);$('list').querySelector('[aria-current=true]').scrollIntoView({block:'nearest',inline:'nearest'});window.scrollTo(0,0)");
   await wait("document.querySelector('#sheet').naturalWidth===1340",5000);
   const data=await send('Page.captureScreenshot',{format:'jpeg',quality:87});
   fs.writeFileSync(dir+'review-'+w+'.jpg',Buffer.from(data.data,'base64'));
  },[w,940]);
 }
})().catch(e=>{console.error(e);process.exitCode=1});
