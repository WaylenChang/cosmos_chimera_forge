const studyF=process.argv.includes('--study-f');
// Live controls and literal repeat on the original browser. Never write viewer preferences.
const reach=true,refined=process.argv[2]==='C';
const revision=studyF?18:reach?16:refined?13:12,version=studyF?'PF':reach?'PE':refined?'PC':'PB',layout=studyF?'linkF':reach?'linkE':refined?'polish':'chain';
const withTab=require('../cdp.cjs'),assert=require('node:assert/strict'),fs=require('node:fs');
const root='http://127.0.0.1:19831/',out='.local/rebuild40/poles/';
async function main(){
 const receipt={};
 for(const [stem,other] of reach?[['spear_2h','banner_2h'],['staff_2h','scythe']]:[['axe_hammer_2h','spear_2h'],['axe_2h','scythe'],['banner_2h','staff_2h']]){
  await withTab(root+'compare?view='+layout+'&weapon='+stem+'&role=atk_jump&queue=atk_jump_right,atk_sweep_r&rate=1&frame=0&trail=1&repeat=0',async({ev,wait,send,resize,delay})=>{
   await wait('window.compare?.ready');
   const controls=await ev(`(()=>{
    const test=()=>+$('frameNo').value;
    const marks={};
    for(const node of $('ruler').children){
     node.click();marks[node.textContent]=test()
    }
    go(30);$('start').click();go(80);$('end').click();
    if(nearest(lo)!==30||nearest(hi)!==80)throw Error('range');
    $('clear').click();$('prev').click();if(test()!==79)throw Error('previous');
    $('next').click();if(test()!==80)throw Error('next');
    $('jump').click();if(test()!==S.views[1].c.event.tick)throw Error('event');
    for(const focus of ['feet','hilt','hands','hips']){
     $('track').value=focus;$('track').onchange();
     if(!S.views.every(v=>v.lens.position.toArray().every(Number.isFinite)))throw Error(focus);
    }
    $('bones').click();$('bones').click();
    $('rate').value='1×';$('rate').onchange();go(0);
    $('play').click();
    return {marks,repeat:$('repeat').classList.contains('on'),duration:S.duration};
   })()`);
   assert.deepEqual([controls.marks['蹬地'],controls.marks['落地'],controls.marks['承重']],[96,172,191]);
   await wait('flow.turn>=3',16000);
   await ev("play(false);true");
   controls.repeated=await ev("S.role");
   assert.equal(controls.repeated,'chr_atk_'+stem+'_jump');
   await ev("S.select('guard');$('track').value='hilt';$('track').onchange();go(48);true");
   const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:87});
   fs.writeFileSync(out+(studyF?'F/':reach?'E/':refined?'C/':'')+'guard-'+stem+'.jpg',Buffer.from(shot.data,'base64'));
   await resize(430,800);await delay(300);
   controls.narrow=await ev('[document.documentElement.scrollWidth,innerWidth,canvas.clientWidth,canvas.clientHeight]');
   receipt[stem]=controls;
  },[1360,800]);
  await withTab(root+'?weapon='+stem+'&opponent='+other+'&version='+version,async({ev,wait,send})=>{
   await wait('window.stage?.versions');
   const data=await ev(`(()=>{
    stage.play(false);seek(stage.sim.turns[0].wall);
    return {names:stage.actors.map(a=>a.row.stem),revision:stage.actors.map(a=>a.row.revision),outcomes:stage.sim.turns.map(t=>t.outcome)};
   })()`);
   assert.deepEqual(data.names,[stem,other]);assert.deepEqual(data.revision,[revision,revision]);
   receipt[stem].duel=data;
   const shot=await send('Page.captureScreenshot',{format:'jpeg',quality:90});
   fs.writeFileSync(out+(studyF?'F/':reach?'E/':refined?'C/':'')+'duel-'+stem+'.jpg',Buffer.from(shot.data,'base64'));
  },[1140,700]);
  console.log(stem,receipt[stem]);
 }
 fs.writeFileSync(out+(studyF?'F/':reach?'E/':refined?'C/':'')+'controls.json',JSON.stringify(receipt,null,2));
}
main().catch(e=>{console.error(e);process.exitCode=1});
