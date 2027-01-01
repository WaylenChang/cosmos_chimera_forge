const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const src=require('node:fs').readFileSync(require('node:path').join(__dirname,'duel.js'),'utf8');
const round=vm.runInNewContext(src+'\nduelRound');
function start(mode='timing'){
 const log=[],game=round(mode,(kind)=>log.push(kind),()=>.5);
 const run=(seconds,key)=>{
  if(key)game.press(key);
  for(let i=0;i<Math.round(seconds*120);i++)game.step(1/120,new Set());
 };
 return {game,run,log};
}
test('light chain to heavy finisher, then reset',()=>{
 const {game,run}=start('dummy');
 for(const t of [.25,.315,.43])run(t,'KeyJ');
 run(.7,'KeyK');
 assert.equal(game.enemy.hp,36);assert.equal(game.chain,4);
 run(1.4);assert.equal(game.chain,0);
});
test('perfect parry interrupts a strike and grants one counter',()=>{
 const {game,run,log}=start();
 run(1.42);run(.3,'KeyL');run(.45,'KeyJ');
 assert.ok(log.includes('parry'));assert.equal(game.hero.hp,100);
 assert.equal(game.enemy.hp,68);assert.ok(game.bonus<=0);
});
test('early parry fails, timely roll avoids damage',()=>{
 const a=start(),b=start();
 a.run(1.1);a.run(.6,'KeyL');assert.equal(a.game.hero.hp,86);
 b.run(1.42);b.run(.3,'Space');assert.equal(b.game.hero.hp,100);
 assert.ok(b.log.includes('evade')||b.log.includes('miss'));
});
test('out of reach and off axis attacks miss',()=>{
 for(const [x,z] of [[3,0],[.6,1.4]]){
  const {game,run,log}=start('dummy');
  Object.assign(game.enemy,{x,z});run(.5,'KeyJ');
  assert.equal(game.enemy.hp,100);assert.ok(log.includes('miss'));
 }
});
test('defeat and victory end combat',()=>{
 const a=start(),b=start('dummy');
 a.run(30);assert.equal(a.game.over,'落敗');
 for(let i=0;i<10;i++)b.run(1,'KeyK');
 assert.equal(b.game.over,'勝利');assert.equal(b.game.enemy.hp,0);
 const t=b.game.time;b.run(1,'KeyJ');assert.equal(b.game.time,t);
});
