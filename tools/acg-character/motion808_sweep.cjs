// Measure sewn support travel on every mounted tick. Diagnostic only.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const tag=process.env.ROOM808||'808b';
const port=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../../Art/_incoming/astraArt18/fitting/motion'+tag+'/stage.json'))).port;
let src=fs.readFileSync(path.join(__dirname,'motion806_check.cjs'),'utf8');
function edit(a,b){assert.equal(src.split(a).length,2,a);src=src.replace(a,()=>b)}
edit('motion797/room806','motion797/room'+tag);
edit('19617:19618','19617:'+port);
edit('actualClips.size===694','actualClips.size===774');
function boot(){
 const original=window.Blob;
 window.Blob=class extends original {
  constructor(parts,opt){
   if(typeof parts?.[0]==='string' && parts[0].includes('if(reset)resets808++') && parts[0].includes('const flow801=')){
    const marker='  if(ready&&reset&&wrap420){';
    const probe=`  let maximum808=0;
  for(const q of fixed)maximum808=Math.max(maximum808,q.start.distanceTo(q.end));
  measures[6]=[maximum808,...joints.map(j=>j.to.distanceTo(j.from))].reduce((n,d)=>n*1000+Math.min(999,Math.round(d*1000)),0);
`;
    parts=[parts[0].replace(marker,probe+marker)];
   }
   super(parts,opt);
  }
 };
}
edit("  await send('Page.navigate'",`  await send('Page.addScriptToEvaluateOnNewDocument',{source:'('+boot.toString()+')()'});
  await send('Page.navigate'`);
function inspect(preset,ticks){
 const e=playback96;
 e.stop();cancelAnimationFrame(frame);
 $('roomTab2').click();document.querySelector('[data-preset="'+preset+'"]').click();$('comboPlay').click();
 const v=views[0],rows=[];
 let prior;
 for(let i=0;i<=ticks;i++){
  e.pump(1000+1000*i/30);
  if(e.due()||Math.abs(clock-i/30)>1e-6||views[0]!==v)throw Error('Lost tick '+i);
  e.render();updatePlayback();
  const s=window.live415.Left;
  const total=s.phases[6];
  if(i){
   if(!total||s.sent!==s.done||s.done!==prior.done+1||s.errors)throw Error('Unmeasured '+i);
   const values=String(Math.round(total-prior.total)).padStart(12,'0').match(/.{3}/g).map(Number);
   rows.push({i,t:clock,clip:v.clip.name,mm:values,reset:s.resets808-prior.resets,work:s.work-prior.work});
  }
  prior={total,done:s.done,resets:s.resets808,work:s.work};
 }
 return rows;
}
const begin=src.indexOf("   const rows=await ev('('+audit.toString()");
const end=src.indexOf("  }else if(mode==='custom')",begin);
assert(begin>0&&end>begin);
src=src.slice(0,begin)+`
   const result=await ev('('+inspect.toString()+')("雙持連斬",241)');
   save('sweep',result);
   console.log(result.filter(r=>r.reset||Math.abs(r.i-211)<=2));
`+src.slice(end);
new Function('require','__dirname','process','boot','inspect',src)(require,__dirname,process,boot,inspect);
