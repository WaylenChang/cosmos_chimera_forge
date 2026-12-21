// Read the mounted sleeve after skinning in a new tab of the existing test browser.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const port = Number(process.env.ROOM_CDP_PORT);
assert(Number.isInteger(port) && port > 0 && port <= 65535, 'Set ROOM_CDP_PORT');
const [url, destination, frames] = process.argv.slice(2);
assert.equal(new URL(url).hostname, '127.0.0.1');
const api = 'http://127.0.0.1:' + port + '/json/';

async function sample(style, frame, motion, count) {
    const paint = () => new Promise(resolve => requestAnimationFrame(resolve));
    window.freeze = true;
    if (frame === 0) {
        $('wardrobeSlot').value = 'middle';
        $('wardrobeStyle').value = style;
        $('wardrobeStyle').onchange();
    }

    if(state.motion!==motion)selectMotion(motion);
    views[0].transition=null;
    zoom=1.18;yaw=frame===0?0:frame===.5?1.57:frame===count-.5?3.14:-.75;
    clock=views[0].clip.duration*frame/count;
    await paint();
    await paint();
    const view = views[0], V = THREE.Vector3;
    if (view.clip.name !== 'chr_'+motion || asset.outfit.get('middle') !== style ||
        asset.outfit.get('pack') !== 'off') throw Error('Wrong study, style or pack');

 const center=view.bones.get('Hips').getWorldPosition(new V());
 const body=view.meshes.find(e=>e.mesh.userData.fittingOnlyLayer==='body').mesh;
 const arms=['Right','Left'].map(key=>{
  const q=view.fabric26.parts.find(q=>q.binding&&q.mesh.visible&&q.key===key);
  return [q.upper().toArray(),view.fabric26.streams.get(key).frame.toArray(),
   ...['UpperArm','LowerArm','Hand'].map(b=>view.bones.get(key+b).getWorldPosition(new V()).toArray())];
 });
 const cloud=[],v=new V();
 function collect(m,arm){
  const a=m.geometry.attributes.position;
  for(let i=0;i<a.count;i++){
   if(arm&&(Math.abs(a.getX(i))<.18||Math.abs(a.getX(i))>.55))continue;
   m.boneTransform(i,v.fromBufferAttribute(a,i)).applyMatrix4(m.matrixWorld).sub(center);
   if(!arm && (v.y<-.16||Math.abs(v.x)<.065))continue;
   cloud.push([arm?Math.round(1000*a.getX(i)):0,...v.toArray().map(x=>Math.round(x*1000))]);
  }
 }
 collect(body,true);
 view.clone.traverseVisible(m=>{if(m.isSkinnedMesh&&m.userData.wardrobeSlot==='bottoms')collect(m,false)});
 return {motion,frame,style,arms,center:center.toArray(),cloud};
}
async function main() {
    assert(!fs.existsSync(destination),'Choose a fresh pose ledger');
    const tab = await (await fetch(api + 'new?about:blank', {method:'PUT'})).json();
    const ws = new WebSocket(tab.webSocketDebuggerUrl);
    const pending = new Map();
    let serial = 0, failure;
    try {
        await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
        ws.onmessage = event => {
            const {id, method, params, result, error} = JSON.parse(event.data);
            if (method === 'Runtime.exceptionThrown') failure = params.exceptionDetails;
            if (!pending.has(id)) return;
            const {resolve, reject} = pending.get(id);
            pending.delete(id);
            if (failure || error || result?.exceptionDetails)
                reject(Error(JSON.stringify(failure || error || result.exceptionDetails)));
            else resolve(result);
        };
        function send(method, params = {}) {
            return new Promise((resolve, reject) => {
                const id = ++serial;
                pending.set(id, {resolve, reject});
                ws.send(JSON.stringify({id, method, params}));
            });
        }
        const read = async expression => (await send('Runtime.evaluate',
            {expression, returnByValue:true, awaitPromise:true})).result.value;
        await send('Runtime.enable');
        await send('Emulation.setDeviceMetricsOverride',{width:1120,height:880,deviceScaleFactor:1,mobile:false});await send('Page.navigate', {url});
        let ready = false;
        for (let i = 0; i < 100 && !ready; i++) {
            await new Promise(r => setTimeout(r, 250));

            ready = await read("typeof sleeveCycle47!=='undefined' && typeof asset!=='undefined' && !!asset && !!views[0]?.clip && sleeveCycle47.has(views[0]) && asset.actualClips.size===159");
        }
        assert(ready,'Gait room mount failed');
        const report=[];
        for(const [motion,count] of Object.entries(JSON.parse(frames))){
            for(const style of ['original','alternate']){
                for(const i of [...Array(count).keys()]){
                    const args=JSON.stringify([style,i,motion,count]);
                    const row=await read('('+sample.toString()+')(...'+args+')');
                    fs.appendFileSync(destination,JSON.stringify(row)+'\n');
                    report.push(i);
                }
                console.log(motion,style,report.length);
            }
        }

    } finally {
        ws.close();
        await fetch(api + 'close/' + tab.id);
    }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
