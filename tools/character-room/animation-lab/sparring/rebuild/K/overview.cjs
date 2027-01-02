// Verify every strip and create compact visual check sheets.
const tab=require('../../cdp.cjs'),fs=require('node:fs'),{pathToFileURL}=require('node:url');
const dir='.local/rebuild40/poles/K/';
(async()=>{
 await tab(pathToFileURL(dir+'overview.html').href,async({wait,ev,send})=>{
   await wait("document.images.length===67&&[...document.images].every(im=>im.naturalWidth===1340&&im.naturalHeight===446)",15000);
   for(let i=0;i<4;i++){
     const count=await ev(`[...document.querySelectorAll('article')].filter((a,j)=>!(a.hidden=Math.floor(j/18)!==${i})).length`);
     const data=await send('Page.captureScreenshot',{format:'jpeg',quality:91});
     fs.writeFileSync(dir+'groups-'+i+'.jpg',Buffer.from(data.data,'base64'));
     console.log('verified',count);
   }
 },[1380,1220]);
})().catch(e=>{console.error(e);process.exitCode=1});
