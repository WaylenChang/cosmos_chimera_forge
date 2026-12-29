// Collect every loaded preset including the loop from the last slot to the first.
// The clock is controlled for diagnostics. Never use these frames to report FPS.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
module.exports=async function({ev,menu,out,step822,save}){
 const cases=Object.entries(menu.presets);
 assert.equal(cases.length,91);
 const from=Number(process.env.FIRST822||0),end=Number(process.env.END822||cases.length);
 assert(from>=0&&end<=cases.length&&end>from);
 for(let index=from;index<end;index++){
  const [title,want]=cases[index];
  const rows=[],starts=[];
  assert(want.length>1);
  await ev("(()=>{const b=[...document.querySelectorAll('[data-preset]')].find(e=>e.dataset.preset==="+JSON.stringify(title)+");b.click();if($('comboPlay').disabled)throw Error('Disabled');$('comboPlay').click();return true})()");
  // Generic selections replace the view at launch. Rebind only before
  // the first sample of a preset. Remounts inside the take still fail.
  const launch=await ev("(()=>{const v=views[0];if(v===test822.v)return null;if(!playback96.canSequence(v)||test822.names.some(n=>!v.bones.get(n)))throw Error('Unready generic view '+v?.clip?.name);playback96.stop();cancelAnimationFrame(frame);test822.v=v;test822.now=performance.now();return v.clip.name})()");
  if(launch){assert.equal(launch,want[0]);console.log('REMOUNT',index,launch)}
  let ready=false;
  while(!ready){
   const block=await ev('('+step822.toString()+')(24)');
   for(const r of block){
    const i=rows.length;rows.push(r);
    const first=rows[0];
    assert(r.done.length===3&&r.done.every((v,j)=>v===first.done[j]+i)&&r.body===first.body+i,'Missing worker tick '+title+' '+JSON.stringify({i,done:r.done,body:r.body,first:first.done,body0:first.body,clip:r.clip,tick:r.tick}));
    assert(r.bones.flat().every(Number.isFinite)&&r.soles.flat(2).every(Number.isFinite));
    const slot=starts.length%want.length;
    if(starts.length<=want.length&&r.phase==='play'&&r.slot===slot&&r.clip===want[slot])starts.push(i);
   }
   ready=starts.length===want.length+1&&rows.length-starts.at(-1)>16&&!rows.at(-1).blend&&rows.at(-1).phase==='play';
   if(rows.length>Math.max(1650,360*want.length))throw Error('Unresolved slot '+title+' '+JSON.stringify({want,starts,last:rows.at(-1).clip,slot:rows.at(-1).slot}));
   if(rows.length%120===0)console.log('TICKS',index,rows.length,starts.length,rows.at(-1).clip);
  }
  const name='preset-'+index;
  save(name,{index,title,want,starts,rows});
  console.log('RECEIPT',path.join(out,name+'.json'));
 }
};
