const fs=require('fs'),withTab=require('./cdp.cjs'),assert=require('node:assert/strict');
const out='.local/sparring-0101/';
withTab('http://127.0.0.1:19830/#video',async({ev,wait,send,delay,errors})=>{
 await wait('window.stage?.ready&&stage.mode==="video"');
 await ev("stage.play(false);true");
 for(let i=0;i<await ev('stage.banks.video.rows.length');i++){
  const k=await ev(`(async()=>{$('one').selectedIndex=${i};await stage.load('video',true);return stage.actors[0].row.key})()`);
  await wait("film.readyState>=2&&!film.seeking",5000);
  const result=await ev(`(async()=>{
   const sheet=document.createElement('canvas'),a=stage.actors[0],ar=a.row.aspect;
   const W=Math.round(Math.min(315,205*ar)),H=Math.round(W/ar);
   sheet.width=5*W;sheet.height=H*3+25;
   const ctx=sheet.getContext('2d');ctx.fillStyle='#192e3e';ctx.fillRect(0,0,sheet.width,sheet.height);
   let delta=0;
   for(const [i,u] of [.03,.27,.48,.68,.95].entries()){
    const t=stage.total*u;
    stage.seek(t);film.currentTime=t;
    for(let n=0;n<150&&(film.seeking||film.readyState<2);n++)await new Promise(r=>setTimeout(r,12));
    if(film.seeking||film.readyState<2)throw Error('video seek');
    delta=Math.max(delta,Math.abs(t-film.currentTime));
    ctx.drawImage(film,W*i,0,W,H);
    for(const [j,key] of ['A','B'].entries()){
     $('take').value=key;stage.seek(t);
     const dom=stage.renderer.domElement;
     const w=Math.min(dom.width,dom.height*ar),h=w/ar;
     ctx.drawImage(dom,(dom.width-w)/2,(dom.height-h)/2,w,h,W*i,H*(j+1),W,H);
    }
    ctx.fillStyle='#a7ccdc';ctx.font='13px sans-serif';ctx.fillText(a.row.key+'  '+t.toFixed(2)+'s',W*i+3,H*3+17);
   }
   return [delta,sheet.toDataURL('image/jpeg',.94).split(',')[1]];
  })()`);
  assert(result[0]<.02);
  fs.writeFileSync(out+k+'-ab.jpg',Buffer.from(result[1],'base64'));
  console.log(k,'paired',result[0]);
 }
},[1280,820]).catch(e=>{console.error(e);process.exitCode=1});

