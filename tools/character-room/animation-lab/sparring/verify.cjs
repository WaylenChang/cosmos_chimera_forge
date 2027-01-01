const fs=require('fs'),withTab=require('./cdp.cjs'),assert=require('node:assert/strict');
const root='.local/sparring-0101/';
const {plan}=require('./exchange.js');
const results={};
for(const key of ['A','B']){
 const {rows}=JSON.parse(fs.readFileSync(root+key+'/manifest.json'));
 assert.equal(rows.length,40);
 const totals={};
 let runs=0;
 for(const x of rows)for(const y of rows)for(const policy of ['open','steady','counter','mixed','roll']){
  const s=plan(x,y,policy,0,0);
  assert(s.duration>1 && s.turns.length===2);
  const result=s.turns.map(t=>t.outcome).join('/');
  totals[policy]??={};totals[policy][result]=(totals[policy][result]||0)+1;
  for(const v of s.turns){
   const f=s.tick(v.wall);assert(Number.isFinite(f.left.root+f.right.root));
   assert.deepEqual(s.tick(v.wall),f);
  }
  runs++;
 }
 results[key]={runs,totals};
 console.log(key,runs,JSON.stringify(totals));
}
withTab('http://127.0.0.1:19830/',async({ev,wait,send,delay,errors,resize})=>{
 await wait('window.stage?.ready',15000);
 await ev('stage.play(false);window.sheet=document.createElement("canvas");sheet.width=1100;sheet.height=1216;true');
 for(const key of ['A','B']){
  await ev("$('ver').value='"+key+"'");
  for(let i=0;i<40;i++){
   const v=await ev(`(async()=>{
    const i=${i},s=stage;
    $('one').selectedIndex=i;$('two').selectedIndex=(i+9)%40;
    await s.load('duel');
    const a=s.actors[0],r=a.row,all=Object.keys(r.clips);
    for(const role of all){
     const c=r.clips[role],action=a.actions[role];
     if(!action||Math.abs(c.duration-action.getClip().duration)>.0001)throw Error(r.stem+' '+role);
     for(const t of [0,c.duration*.5,c.duration]){
      a.draw({role,t,x:0,w:1});
      if(a.skeleton.bones.some(o=>!o.matrixWorld.elements.every(Number.isFinite)))throw Error(role);
     }
    }
    for(const n of [1,0]){
     const v=s.sim.turns[n];s.seek(v.wall+.001);
     if(!n){
      const ctx=sheet.getContext('2d'),x=i%5*220,y=Math.floor(i/5)*152;
      ctx.fillStyle='#243448';ctx.fillRect(x,y,220,152);
      ctx.drawImage(s.renderer.domElement,x,y,220,132);
      ctx.font='12px sans-serif';ctx.fillStyle='white';ctx.fillText(r.label+' / '+terms[v.outcome],x+6,y+145);
     }
    }
    return [all.length,a.skeleton.bones.length];
   })()`);
   assert.equal(v[1],53);results[key].takes=(results[key].takes||0)+v[0];
   if(i%10===9)console.log(key,i+1,'loaded');
  }
  fs.writeFileSync(root+key+'-contact.jpg',Buffer.from(await ev("sheet.toDataURL('image/jpeg',.94).split(',')[1]"),'base64'));
 }
 await ev("document.querySelector('[data-mode=single]').click()");
 await wait("stage.ready&&stage.mode==='single'");
 await ev("$('take').value='cross';$('take').dispatchEvent(new Event('change'));$('bones').click();$('next').click()");
 assert(await ev("stage.time>0&&stage.actors[0].skeleton.visible&&$('left').textContent==='後手直拳'"));
 await ev("document.querySelector('[data-mode=duel]').click()");
 await wait("stage.ready&&stage.mode==='duel'");
 await ev("$('swap').click()");await wait("stage.ready");
 assert(await ev("$('two').value==='unarmed'"));
 await ev("$('gap').value='1.2';$('policy').value='open';configure();$('play').click()");
 await delay(430);assert(await ev('stage.time>0'));await ev("$('play').click()");
 await resize(390,844);await delay(250);
 results.phone=await ev('[innerWidth,document.body.scrollWidth,document.body.scrollHeight]');
 assert.equal(errors.length,0);
 fs.writeFileSync(root+'checks.json',JSON.stringify(results,null,2));
 console.log('PASS',results.A.takes,results.B.takes,results.phone);
},[960,740]).catch(e=>{console.error(e);process.exitCode=1});

