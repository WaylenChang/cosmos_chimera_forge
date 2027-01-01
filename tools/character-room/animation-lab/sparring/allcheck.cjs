const fs=require('fs'),withTab=require('./cdp.cjs'),assert=require('node:assert/strict');
const out='.local/sparring-0101/';
withTab('http://127.0.0.1:19830/#library',async({ev,wait,send,delay,errors})=>{
 await wait('window.stage?.ready&&stage.mode==="library"',20000);
 await ev('stage.play(false);window.sheet=document.createElement("canvas");sheet.width=1100;sheet.height=825;true');
 const chosen=['walk','turn90_l','crouch_idle','jump_forward','ledge_hang','climb_move','swim_move','fly_move','mount_run','fish_cast','mine_pick','cook_chop_prep','pet_m','sit_chair_talk','emote_greet','coop_pass_drink_a','coop_pass_drink_b','pickup_kneeling','command_attack','throw_card','weapon_draw','bow_2h_draw','atk_sword_2h_dash','adv_dual_walk','hit_unarmed_front'];
 await ev('window.chosen='+JSON.stringify(chosen.map(k=>'chr_'+k))+';true');
 const ids=new Set();let variants=0,tiles=0;
 for(let i=0;i<await ev('stage.banks.library.rows.length');i++){
  const result=await ev(`(async()=>{
   $('one').selectedIndex=${i};
   await stage.load('library',true);
   const a=stage.actors[0];let changes=0,n=0;
   for(const [key,c] of Object.entries(a.row.clips)){
    const action=a.actions[key];
    if(!action||Math.abs(action.getClip().duration-c.duration)>1e-4)throw Error(key);
    if(c.refined){
     if(!a.actions[c.refined])throw Error('Missing support fix');
     changes++;
    }
    a.draw({role:c.refined||key,t:c.duration*.43,x:0,w:1});
    if(a.skeleton.bones.some(b=>!b.matrixWorld.elements.every(Number.isFinite)))throw Error('bad transform '+key);
    const j=chosen.indexOf(key);
    if(j!==-1){
     $('take').value=key;stage.configure();stage.seek(c.duration*.48);
     const ctx=sheet.getContext('2d'),x=j%5*220,y=Math.floor(j/5)*165;
     ctx.fillStyle='#243448';ctx.fillRect(x,y,220,165);
     ctx.drawImage(stage.renderer.domElement,x,y,220,142);
     ctx.font='12px sans-serif';ctx.fillStyle='white';ctx.fillText(c.label,x+6,y+157);n++;
    }
   }
   return [Object.keys(a.row.clips),changes,n];
  })()`);
  for(const k of result[0]){assert(!ids.has(k));ids.add(k)}
  variants+=result[1];tiles+=result[2];
  if(i%10===0)console.log('rig',i,ids.size);
 }
 assert.equal(ids.size,1698);assert.equal(variants,6);assert.equal(tiles,25);
 fs.writeFileSync(out+'library.jpg',Buffer.from(await ev("sheet.toDataURL('image/jpeg',.94).split(',')[1]"),'base64'));
 console.log('PASS all',ids.size,variants,tiles);
},[920,760]).catch(e=>{console.error(e);process.exitCode=1});
