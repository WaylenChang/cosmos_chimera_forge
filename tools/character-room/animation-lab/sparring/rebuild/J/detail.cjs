// Capture shared poses on both mounted actors. Do not change saved marks.
const tab=require('../../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const dir='.local/rebuild40/poles/J/',room='http://127.0.0.1:19831/compare?view=linkJ&repeat=0&frame=0&rate=0.5&weapon=';
const cases=[
 ['axe_2h','atk_dash','atk_roll_backward','hands','oblique',[1,5,10,16]],
 ['axe_2h','atk_roll_backward','','feet','oblique',[39,53,61,68]],
 ['axe_hammer_2h','atk_roll_backward','','hips','side',[43,57,72,84]],
 ['axe_hammer_2h','atk_whirlwind_finish','atk_sweep_r','hands','back',[52,60,68,76]],
 ['axe_hammer_2h','atk_sweep','atk_jump','hands','oblique',[33,39,44,49]],
 ['spear_2h','atk_front','','hips','side',[-35,-27,0,19]],
 ['spear_2h','atk_whirlwind_start','atk_whirlwind_loop','hands','oblique',[-24,-12,-6,-1]],
 ['staff_2h','atk_whirlwind_loop','atk_whirlwind_loop','hips','oblique',[-32,-19,-8,-1]],
 ['scythe','atk_whirlwind_loop','atk_whirlwind_loop','hips','oblique',[-32,-19,-8,-1]],
];
function focus(role,queue,track,cameraName,ticks){
 play(false);S.select(findRole(role));if(queue)queueRole(findRole(queue));
 $('preset').value=cameraName;camera();$('track').value=track;zoom=track==='hips'?.84:1.2;
 const board=document.createElement('canvas'),ctx=board.getContext('2d'),w=340,h=290;
 board.width=w*4;board.height=h*2;
 const part=flow.parts.find(c=>c.clip.combo),pos=part?Math.round(part.start*120):ticks[0]>=0?0:queue?Math.round(S.duration*120):S.views[1].c.event.tick;
 for(const [i,x] of ticks.entries()){
  S.seek((pos+x)/(120*S.duration));draw();
  for(const side of [0,1]){
   const hh=canvas.height,ww=canvas.width/2,f=Math.min(ww/w,hh/h);
   ctx.drawImage(canvas,ww*side+(ww-f*w)/2,(hh-f*h)/2,f*w,f*h,i*w,side*h,w,h);
   ctx.fillStyle='#eef9fc';ctx.font='bold 15px sans-serif';ctx.fillText((side?'J':'I')+'    '+(pos+x),i*w+10,side*h+23);
  }
 }
 return {image:board.toDataURL('image/jpeg',.94).split(',')[1],offset:pos,part:part?.id,v:S.views.map(a=>a.row.revision)};
}
(async()=>{
 const rows=[];
 for(const [stem,role,queue,track,angle,ticks] of cases){
  const url=room+stem+'&role='+role+(queue?'&queue='+queue:'');
  await tab(url,async({wait,ev})=>{
   await wait('window.compare?.ready',30000);
   const {image,...r}=await ev('('+focus.toString()+')(...'+JSON.stringify([role,queue,track,angle,ticks])+')');
   assert.deepEqual(r.v,[22,23]);
   if(queue&&!queue.endsWith('_loop'))assert(r.part?.startsWith('link_'));
   const name='detail-'+stem+'-'+role+(queue?'-'+queue:'')+'.jpg';
   fs.writeFileSync(dir+name,Buffer.from(image,'base64'));
   rows.push({name,url,ticks,track,angle,...r});console.log(name,r.offset,r.part);
  },[1400,845]);
 }
 fs.writeFileSync(dir+'details.json',JSON.stringify(rows,null,2));
})().catch(e=>{console.error(e);process.exitCode=1});
