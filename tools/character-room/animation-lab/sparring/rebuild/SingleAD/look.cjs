const tab=require('../../cdp.cjs'),fs=require('fs');
const D='../../../../../.local/rebuild40/SingleAD/';
const url='http://127.0.0.1:19831/compare?view=sourceAD&weapon=dagger_wand_1h&role=attack&frame=36&focus=hilt';
tab(url,async({ev,wait,send,delay})=>{
 await wait('window.compare?.ready');
 for(const [stem,slot,frames,focus] of [
  ['dual','atk_flurry_start',[26,36,42,46,48,49,51,54,58,60,62,64,66,68,70,72,78,91,102,131],'hips'],
  ['dual','atk_flurry_loop',[0,6,9,14,18,21,26,31,34,40,47,52,58,63],'hips'],
  ['dual','atk_flurry_finish',[10,19,25,31,37,44,50,60,72,87,105,131,151],'hips'],
  ['dual','atk_spin',[76,128,158,192],'hips'],
  ['dagger_wand_1h','idle_forward',[20],'hips'],
  ['dagger_wand_1h','idle',[20],'hips'],
  ['dagger_wand_1h','adv_watch_forward',[20],'hips'],
  ['dagger_wand_1h','adv_watch',[20],'hips'],
  ['dagger_wand_1h','atk_charged_spin',[96,133,172,199],'hips'],
  ['sword_1h','atk_charged_spin',[116,158,193,210],'hips'],
  ['sword_shield_guard','atk_charged_spin',[142,173,204,226],'hips'],
  ['sword_shield_guard','atk_shield_charge_start',[18,48,71],'hips'],
  ['sword_shield_guard','atk_shield_charge_loop',[1,16,31,47,59],'hips'],
  ['sword_shield_guard','atk_shield_charge_finish',[1,19,24,42,99],'hips'],
  ['axe_1h','atk_shield_charge_loop',[7,30,57],'hips'],
  ['axe_1h','atk_shield_charge_finish',[19,21,36],'hips'],
  ['axe_1h','atk_charged_spin',[158,196,228,243],'hips']]){
  if(process.argv[2]&&!stem.includes(process.argv[2]))continue;
  await ev(`(async()=>{document.getElementById('weapon').value='${stem}';await compare.loadBanks();compare.play(false);compare.select('${slot}');document.getElementById('track').value='${focus}';document.getElementById('track').onchange()})()`);
  for(const preset of ['oblique','side'])for(const frame of frames){
   await ev(`document.getElementById('preset').value='${preset}';document.getElementById('preset').onchange();compare.seek(${frame}/120/compare.duration)`);
   await delay(50);
   const img=await send('Page.captureScreenshot',{format:'jpeg',quality:86});
   fs.writeFileSync(D+stem+'-'+slot+'-'+frame+'-'+preset+'.jpg',Buffer.from(img.data,'base64'));
  }
  console.log(stem,frames);
 }
}).catch(e=>{console.error(e);process.exitCode=1});
