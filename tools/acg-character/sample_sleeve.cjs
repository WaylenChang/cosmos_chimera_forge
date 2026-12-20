// Read the mounted sleeve after skinning in a new tab of the existing test browser.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const port = Number(process.env.ROOM_CDP_PORT);
assert(Number.isInteger(port) && port > 0 && port <= 65535, 'Set ROOM_CDP_PORT');
const [url, destination, frames] = process.argv.slice(2);
assert.equal(new URL(url).hostname, '127.0.0.1');
const api = 'http://127.0.0.1:' + port + '/json/';

async function sample(style, frame) {
    const paint = () => new Promise(resolve => requestAnimationFrame(resolve));
    window.freeze = true;
    if (frame === 0) {
        $('wardrobeSlot').value = 'middle';
        $('wardrobeStyle').value = style;
        $('wardrobeStyle').onchange();
    }
    clock = frame / 30;
    await paint();
    await paint();
    const view = views[0], V = THREE.Vector3;
    if (view.clip.name !== 'chr_sleeve_cycle' || asset.outfit.get('middle') !== style ||
        asset.outfit.get('pack') !== 'off') throw Error('Wrong study, style or pack');
    const data = [];
    let angle = 0;
    for (const q of view.fabric26.parts.filter(q => q.binding && q.mesh.visible)) {
        const transform = view.fabric26.streams.get(q.key).frame;
        const inverse = transform.clone().invert();
        const sign = q.key === 'Left' ? 1 : -1;
        const origin = new V(.405 * sign, 1.323, 0).applyMatrix4(transform);
        const lip = i => q.lip.boneTransform(i, new V()).applyMatrix4(q.lip.matrixWorld).applyMatrix4(inverse);
        for (let j = 10; j <= 40; j++) {
            const tangent = lip(j * 57 + 56).sub(lip(4674 + j)).normalize();
            angle = Math.max(angle, Math.acos(Math.min(1, sign * tangent.x)) * 180 / Math.PI);
        }
        const point = i => q.mesh.boneTransform(i, new V().fromBufferAttribute(q.geo.attributes.position, i))
            .applyMatrix4(q.mesh.matrixWorld);
        const edge = [40, 32, 24, 16].map(j => point(j * 57 + 56));
        let width = 0, last = point(1710);
        for (let i = 1; i <= 56; i++) {
            const next = point(1710 + i);
            width += next.distanceTo(last);
            last = next;
        }
        data.push({side:q.key, width, band:edge.map(p => sign * (origin.x - p.x)),
            bandZ:edge.map(p => p.z - origin.z), bandY:edge.map(p => p.y),
            height:Array.from({length:51}, (_, i) => point(2286 + i).y)});
    }
    return {style, i:frame, time:clock, clip:state.motion, angle, data};
}

async function main() {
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
        await send('Page.navigate', {url});
        let ready = false;
        for (let i = 0; i < 100 && !ready; i++) {
            await new Promise(r => setTimeout(r, 250));
            ready = await read("!!document.querySelector('#sleeveCycle47[aria-pressed=true] svg')");
        }
        assert(ready, 'Native sleeve cycle did not mount');
        const report = [];
        for (const style of ['original', 'alternate', 'original']) {
            for (const frame of JSON.parse(frames))
                report.push(await read('(' + sample.toString() + ')(' + JSON.stringify(style) + ',' + frame + ')'));
            console.log(style, report.length);
        }
        fs.writeFileSync(destination, JSON.stringify(report), {flag:'wx'});
    } finally {
        ws.close();
        await fetch(api + 'close/' + tab.id);
    }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
