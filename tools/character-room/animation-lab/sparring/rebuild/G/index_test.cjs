const fs=require('node:fs'),assert=require('node:assert/strict'),withTab=require('../../cdp.cjs');
const {pathToFileURL}=require('node:url'),path=require('node:path');
const out='.local/rebuild40/poles/G/';
async function main(){
 await withTab(pathToFileURL(path.resolve(out+'index.html')).href,async({ev,wait,send,resize})=>{
  await wait("document.querySelector('output')?.textContent==='155 / 155 招'",10000);
  const r=await ev(`(()=>{const $=id=>document.getElementById(id);
   const filter=(key,val)=>{$(key).value=val;$(key).dispatchEvent(new Event('input',{bubbles:true}));return document.querySelectorAll('tbody tr:not([hidden])').length};
   return [document.querySelectorAll('tbody a').length,filter('weapon','staff_2h'),filter('film','0'),filter('film',''),filter('term','atk_whirlwind'),filter('term',''),filter('weapon',''),filter('film','3'),filter('film',''),document.body.scrollWidth<=innerWidth]})()`);
  assert.deepEqual(r,[326,38,17,38,4,38,155,59,155,true]);
  const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:86});
  fs.writeFileSync(out+'index.jpg',Buffer.from(shot.data,'base64'));
  await resize(390,760);
  assert(await ev('document.body.scrollWidth<=innerWidth'));
  console.log('Verified 326 action links, filter counts and page width.');
 },[1280,760]);
}
main().catch(e=>{console.error(e);process.exitCode=1});
