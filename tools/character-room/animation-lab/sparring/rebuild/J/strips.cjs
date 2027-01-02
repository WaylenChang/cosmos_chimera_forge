// Capture the actual comparison renderer, keeping I and J on identical clocks.
const withTab=require('../../cdp.cjs'),fs=require('node:fs');
const folder='.local/rebuild40/poles/J/',url='http://127.0.0.1:19831/compare?view=linkJ&repeat=0&frame=0&weapon=';
function strip(role,angle){
 play(false);S.select(findRole(role));$('preset').value=angle;camera();
 $('track').value='hips';zoom=.88;
 const v=S.views[1],j=v.c.event.tick||Math.floor(S.duration*60);
 const board=document.createElement('canvas'),ctx=board.getContext('2d');
 const width=325,height=252;board.width=4*width;board.height=2*height;
 const samples=[-33,-15,0,17];
 for(const [i,x] of samples.entries()){
  S.seek(Math.max(0,(j+x)/(S.duration*120)));draw();
  for(let side=0;side<=1;side++){
   const h=canvas.height,w=canvas.width/2,f=Math.min(w/width,h/height);
   ctx.drawImage(canvas,w*side+(w-f*width)/2,(h-f*height)/2,f*width,f*height,i*width,side*height,width,height);
   ctx.fillStyle='#fef9e8';ctx.font='14px sans-serif';ctx.fillText((side?'J':'I')+'   '+(j+x),width*i+12,height*side+22);
  }
 }
 return board.toDataURL('image/jpeg',.93).split(',')[1];
}
async function run(){
 const all=process.argv.slice(2);
 for(const stem of all){
  await withTab(url+stem,async({ev,wait})=>{
   await wait('window.compare?.ready');
   const list=stem==='spear_2h'?['atk_front','atk_rise','atk_sweep_l','atk_jump_right']:['scythe','staff_2h'].includes(stem)?['atk_whirlwind_start','atk_whirlwind_loop','atk_whirlwind_finish']:['atk_front','atk_sweep_r',...(['axe_2h','axe_hammer_2h'].includes(stem)?['atk_roll','atk_roll_backward']:[])];
   for(const role of list){
    const b=await ev('('+strip.toString()+')("'+role+'","'+(stem==='spear_2h'&&role==='atk_front'?'side':'oblique')+'")');
    fs.writeFileSync(folder+stem+'-'+role+'.jpg',Buffer.from(b,'base64'));
   }
  },[1400,845]);
 }
}
run().catch(e=>{console.error(e);process.exitCode=1});

