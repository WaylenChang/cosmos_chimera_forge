const tab=require('../../cdp.cjs'),fs=require('fs');
const D='../../../../../.local/rebuild40/SingleY/';
const url='http://127.0.0.1:19831/compare?view=sourceY&weapon=dagger_wand_1h&role=attack&frame=36&focus=hilt';
tab(url,async({ev,wait,send,delay})=>{
 await wait('window.compare?.ready');
 for(const [stem,slot,frames,focus] of [
  ['dual','atk_flurry',[44,126,182,239,252,258,264],'hips'],
  ['dual','atk_flurry_loop',[2,14,34,62],'hips'],
  ['dual','atk_flurry_finish',[109,126,130],'hips'],
  ['dagger_wand_1h','attack',[64,78,83,94,103],'hips'],
  ['dagger_wand_1h','atk_rise',[92,106,122],'hips'],
  ['sword_1h','atk_front',[68],'hips'],
  ['sword_shield_guard','block',[68],'hips'],
  ['axe_1h','atk_front',[75],'hips']]){
  await ev(`(async()=>{document.getElementById('weapon').value='${stem}';await compare.loadBanks();compare.play(false);compare.select('${slot}');document.getElementById('track').value='${focus}';document.getElementById('track').onchange()})()`);
  for(const preset of ['oblique','side'])for(const frame of frames){
   await ev(`document.getElementById('preset').value='${preset}';document.getElementById('preset').onchange();compare.seek(${frame}/120/compare.duration)`);
   await delay(50);
   const img=await send('Page.captureScreenshot',{format:'jpeg',quality:86});
   fs.writeFileSync(D+stem+'-'+frame+'-'+preset+'.jpg',Buffer.from(img.data,'base64'));
  }
  console.log(stem,frames);
 }
}).catch(e=>{console.error(e);process.exitCode=1});
