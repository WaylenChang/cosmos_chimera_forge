const tab=require('../../cdp.cjs'),fs=require('fs');
const D='../../../../../.local/rebuild40/SingleX/';
const url='http://127.0.0.1:19831/compare?view=sourceX&weapon=dagger_wand_1h&role=attack&frame=36&focus=hilt';
tab(url,async({ev,wait,send,delay})=>{
 await wait('window.compare?.ready');
 for(const [stem,slot,frames,focus] of [
  ['dagger_wand_1h','idle',[30],'hips'],
  ['dagger_wand_1h','attack',[48,61,66,78,82,101],'hips'],
  ['dagger_wand_1h','atk_front',[65,80],'hips'],
  ['dagger_wand_1h','atk_rise',[57,94,106],'hilt'],
  ['dual','atk_melee_sweep_l',[113,126,166,173],'hips'],
  ['sword_1h','atk_front',[41,56,68,76,90],'hips'],
  ['sword_shield_guard','atk_jump',[157,171],'hips']]){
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
