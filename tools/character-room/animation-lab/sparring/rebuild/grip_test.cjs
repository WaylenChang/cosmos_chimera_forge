// Use the existing automation browser. Do not change source marks or video alignment.
const withTab=require('../cdp.cjs'),assert=require('node:assert/strict');
const url='http://127.0.0.1:19831/compare?weapon=sword_2h&role=attack&view=grip&focus=hilt&frame=140&rate=0.25';
withTab(url,async({ev,wait,errors,delay,send})=>{
 await wait('window.compare?.ready');
 const read=()=>ev("[S.playing,+$('frameNo').value,...S.views.map(v=>Math.round(v.action.time*120))]");
 const key=async code=>{
  for(const type of ['keyDown','keyUp'])await send('Input.dispatchKeyEvent',{type,code,key:code});
 };
 assert.deepEqual(await read(),[false,140,140,140]);
 assert(await ev("keys.length===257&&$('track').value==='hilt'&&$('rate').value==='0.25×'"));
 for(const sync of ['phase','event','seconds']){
  await ev(" $('sync').value='"+sync+"';$('sync').onchange();$('jump').click();true");
  await key('ArrowRight');
  assert.deepEqual(await read(),[false,141,141,141]);
  await key('ArrowLeft');
  assert.deepEqual(await read(),[false,140,140,140]);
  await ev("$('prev').click();true");
  assert.deepEqual(await read(),[false,139,139,139]);
  await key('KeyK');
  assert.deepEqual(await read(),[false,140,140,140]);
 }
 await ev("$('frameNo').focus();$('frameNo').value=134;true");
 await key('Enter');
 assert.deepEqual(await read(),[false,134,134,134]);
 await key('KeyI');await key('KeyK');await key('KeyO');
 assert.equal(await ev("$('segment').textContent"),'134–140');
 await key('Space');await delay(530);
 assert(await ev("S.playing&&S.cursor>=lo&&S.cursor<hi&&!$('band').hidden"));
 await key('KeyL');await wait('!S.playing');
 assert.deepEqual(await read(),[false,140,140,140]);
 await key('Escape');assert(await ev("lo===0&&hi===1&&$('band').hidden"));
 await ev("$('track').value='hands';$('track').onchange();$('slider').value=.5;$('slider').oninput();true");
 assert.deepEqual(await read(),[false,128,128,128]);
 await ev("$('start').click();S.select('follow');true");
 assert(await ev("lo===0&&hi===1&&S.cursor===0&&keys.length>2"));
 assert(await ev("$('next').getBoundingClientRect().bottom<=innerHeight&&document.documentElement.scrollWidth<=innerWidth"));
 assert.deepEqual(errors,[]);
 console.log('PASS: synchronized stepping, numeric seek, impact, range, loop, speed, reset, scrub and viewport.');
},[1120,650]).catch(e=>{console.error(e);process.exitCode=1});
