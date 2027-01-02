const tab=require('../../cdp.cjs'),{pathToFileURL}=require('node:url'),assert=require('node:assert/strict'),fs=require('node:fs');
const dir='.local/rebuild40/poles/J/';
(async()=>{
 await tab(pathToFileURL(dir+'index.html').href,async({wait,ev,send})=>{
  await wait("document.querySelector('tbody')?.rows.length===277",12000);
  const layout=await ev("({width:document.body.scrollWidth,inner:innerWidth,section:document.querySelector('section').scrollWidth})");
  console.log(layout);
  assert(layout.width<=layout.inner);
  await ev("$('weapon').value='spear_2h';render()");
  assert.equal(await ev("document.querySelector('tbody').rows.length"),40);
  const data=await send('Page.captureScreenshot',{format:'jpeg',quality:87});
  fs.writeFileSync(dir+'comparison-table.jpg',Buffer.from(data.data,'base64'));
  assert.equal(await ev("$('weapon').value='';$('issue').value='gap';render();document.querySelector('tbody').rows.length"),59);
  assert.equal(await ev("$('issue').value='';$('kind').value='combo';render();document.querySelector('tbody').rows.length"),2134);
  assert.equal(await ev("$('kind').value='';$('issue').value='repaired';render();document.querySelector('tbody').rows.length"),46);
  assert.equal(await ev("$('issue').value='';$('q').value='狂野亂舞';render();document.querySelector('tbody').rows.length"),8);
  await ev("$('q').value='';render()");
  console.log(await ev("$('issue').value='arm';render();document.querySelector('tbody').rows.length"),'arm flags');
 },[1420,800]);
})().catch(e=>{console.error(e);process.exitCode=1});

