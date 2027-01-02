// Contact sheet from the live R6 WebGL viewport, one sampled pose per route.
const withTab=require('../cdp.cjs'),fs=require('node:fs'),assert=require('node:assert/strict');
const out='.local/rebuild40/greatsword/';
const url='http://127.0.0.1:19831/compare?weapon=sword_2h&view=library&role=attack&frame=140';
function sheet(){
 S.play(false);
 const list=[['adv_run',15,1.38],['atk_dash',32,1.16],['atk_sweep_r',35,1.03],
 ['atk_front',31,.55],['atk_jump',33,1.15],['atk_roll_right',25,-.5],
 ['atk_whirlwind',78,.66],['def_parry',15,.16],['hit_side',18,.67]];
 const image=document.createElement('canvas'),ctx=image.getContext('2d');
 image.width=1320;image.height=1084;
 ctx.fillStyle='#0e1823';ctx.fillRect(0,0,image.width,image.height);
 ctx.fillStyle='#aef4df';ctx.font='bold 23px system-ui';ctx.fillText('大劍   /   R6      ·      828C 動作對照室',23,39);
 for(const [i,[name,frame,view]] of list.entries()){
  const slot=Object.keys(S.views[1].row.clips).find(k=>S.views[1].row.clips[k].route===name);
  S.select(slot);yaw=view;pitch=.12;zoom=.87;$('track').value='hips';go(frame*4);
  const x=(i%3)*440,y=58+342*Math.floor(i/3);
  const w=canvas.width/2,h=canvas.height,d=Math.min(w/436,h/339);
  ctx.drawImage(canvas,1.5*w-218*d,h/2-169.5*d,436*d,339*d,x+2,y,436,339);
  ctx.fillStyle='#0a1822aa';ctx.fillRect(x+2,y+303,436,36);
  ctx.fillStyle='#e1f7ff';ctx.font='16px system-ui';ctx.fillText(S.views[1].c.label,x+15,y+327);
  ctx.fillStyle='#89d7ce';ctx.font='14px monospace';ctx.fillText((frame/30).toFixed(3)+' s',x+350,y+327);
 }
 return image.toDataURL('image/jpeg',.94).split(',')[1];
}
withTab(url,async({ev,wait,errors})=>{
 await wait('window.compare?.ready');
 const image=await ev('('+sheet.toString()+')()');
 assert.deepEqual(errors,[]);
 fs.writeFileSync(out+'R6-poses.jpg',Buffer.from(image,'base64'));
},[1480,850]).catch(e=>{console.error(e);process.exitCode=1});
