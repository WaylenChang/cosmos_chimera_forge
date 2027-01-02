const tab=require('../../cdp.cjs'),fs=require('fs');
const base='http://127.0.0.1:19831/';
const path=process.argv[2]||'compare?weapon=dagger_wand_1h&view=sourceW&role=attack&frame=78';
tab(base+path,async({ev,delay,send,errors})=>{
 for(let i=0;i<70;i++){
  if(await ev('window.compare?.ready||window.stage?.versions||document.querySelector("#alert")?.textContent?.includes("Error")'))break;
  await delay(200);
 }
 console.log(await ev('window.compare?[compare.ready,compare.role,compare.views.map(o=>o.row.revision),compare.flowState.combo,document.querySelector("#alert").textContent]:window.stage?[stage.versions,stage.actors.map(x=>x.url),document.querySelector("#alert").textContent]:document.body.innerText.slice(0,150)'));
 if(process.argv[3])console.log(await ev(process.argv[3]));
 await delay(180);
 const img=await send('Page.captureScreenshot',{format:'jpeg',quality:84});
 fs.writeFileSync('../../../../../.local/rebuild40/SingleW/'+(process.argv[4]||'draft')+'.jpg',Buffer.from(img.data,'base64'));
}).catch(e=>{console.error(e);process.exitCode=1});


