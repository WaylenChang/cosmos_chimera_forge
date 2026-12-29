// Deterministic ownership cases for the real player's completion code.
// The live timing suite measures actual simulation and rendering separately.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const root = path.resolve(__dirname, "../../Art/_incoming/astraArt18/fitting");

function adapter(room) {
  const src = fs.readFileSync(path.join(root, "motion" + room, "studio.js"), "utf8");
  const begin = src.indexOf(" let waiting806=null,presentedBetween806=false;");
  const end = src.indexOf(" draw=function(now){", begin);
  assert(begin > 0 && end > begin);
  const host = `
    const stats={}, views=[{}], current=views[0], document={hidden:false};
    const pending380=-2, messages=[], mail806=new Map(), rendered=[];
    const wake104={port2:{postMessage(id){messages.push(id)}}};
    let focus='model', token104=0, timer=null, invalid=false;
    let changed=false, pending799=null;
    function ready806(){ return pending799.ready; }
    function present(v){
      if(v!==current || !pending799 || !changed) throw Error("Stale or duplicated owner");
      rendered.push(pending799.id);
      pending799=null;
      changed=false;
    }
    ${src.slice(begin, end)}
    return {
      stats, rendered, messages, document,
      arm(id){
        const task={id};
        task.ready=new Promise(ok=>{task.done=ok});
        pending799=task;
        changed=true;
        timer=pending380;
        if(!arm808(current))throw Error("Missing completion");
        return task.done;
      },
      commit(){paint806(current)},
      remount(){views[0]={}}
    };
  `;
  return new Function(host)();
}

async function check(){
  for(const tag of ["813c","813d"]){
    const t=adapter(tag);
    t.arm(1)();
    await Promise.resolve();
    assert.deepEqual(t.rendered,[1]);
    // No display callback between two distinct, fully completed ticks.
    t.arm(2)();
    await Promise.resolve();
    const expected=tag==="813c"?[1]:[1,2];
    assert.deepEqual(t.rendered,expected);
    assert.deepEqual(t.messages,expected);
    if(tag==="813d")assert.equal(t.stats.overlap813,1);
    console.log(tag,"two owners before another RAF",t.rendered);
  }
  const t=adapter("813d");
  const old=t.arm(1);
  t.commit();
  const second=t.arm(2);
  old();
  await Promise.resolve();
  assert.deepEqual(t.rendered,[1]);
  second();
  await Promise.resolve();
  assert.deepEqual(t.rendered,[1,2]);
  assert.deepEqual(t.messages,[1,2]);
  const hidden=t.arm(3);
  t.document.hidden=true;
  hidden();
  await Promise.resolve();
  assert.deepEqual(t.rendered,[1,2]);
  const other=adapter("813d");
  const stale=other.arm(1);
  other.remount();
  stale();
  await Promise.resolve();
  assert.deepEqual(other.rendered,[]);
  console.log("Late completion after commit, hidden view and new actor checks passed");
}
check().catch(e=>{console.error(e); process.exitCode=1});
