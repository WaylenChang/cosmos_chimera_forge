const tab=require('../../cdp.cjs'),fs=require('fs');
const D='../../../../../.local/rebuild40/SingleW/';
const url='http://127.0.0.1:19831/compare?view=sourceW&weapon=dagger_wand_1h&role=attack&frame=36&focus=hilt';
tab(url,async({ev,wait,send,delay})=>{
 await wait('window.compare?.ready');
 for(const [stem,slot,frames,focus] of [
  ['dagger_wand_1h','attack',[18,36,58,78,108,132],'hilt'],
  ['dual','atk_flurry_loop',[14,15,16],'hips'],
  ['sword_1h','atk_roll_left',[65,209],'hips'],
  ['sword_shield_guard','block',[70,88],'hips'],
  ['axe_1h','follow',[135,144],'feet']]){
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
