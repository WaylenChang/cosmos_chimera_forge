const tab=require('../../cdp.cjs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict'),fs=require('node:fs');
const dir='.local/rebuild40/poles/L/';
(async()=>{
 for(const w of [1430,420]){
  await tab(pathToFileURL(dir+'index.html').href,async({wait,ev,send})=>{
   await wait("document.querySelectorAll('#list button').length===9 && document.querySelector('#sheet').naturalWidth>0",15000);
   const layout=await ev("({width:document.body.scrollWidth,inner:innerWidth})");
   console.log(layout);assert(layout.width<=layout.inner);
   const receipt=JSON.parse(fs.readFileSync(dir+'focus.json'));
   for(let i=0;i<9;i++){
     const url=await ev("pick("+i+");$('play').href");
     assert.equal(url,receipt[i].url);
     await wait("document.querySelector('#sheet').naturalWidth===1340",5000);
     assert.equal(await ev("$('next').click();+$('slide').value"),receipt[i].tick+1);
     assert(await ev("$('plot').children.length>=5 && !$('metric').textContent.includes('NaN')"));
   }
   await ev("pick(0);window.scrollTo(0,0)");
   await wait("document.querySelector('#sheet').naturalWidth===1340",5000);
   const data=await send('Page.captureScreenshot',{format:'jpeg',quality:87});
   fs.writeFileSync(dir+'review-'+w+'.jpg',Buffer.from(data.data,'base64'));
  },[w,940]);
 }
})().catch(e=>{console.error(e);process.exitCode=1});
