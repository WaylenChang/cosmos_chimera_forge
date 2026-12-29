"""Optimize binding and submission. Preserve every live fixed step and every kernel byte."""

import re
from motion807_stage import catalog, dumps, once

DECODE = """function bytes812(s){
 if(Uint8Array.fromBase64)return Uint8Array.fromBase64(s);
 const raw=atob(s),out=new Uint8Array(raw.length);
 for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i);
 return out;
}
"""


def decode(text):
    return re.sub(
        r"Uint8Array\.from\(\s*atob\(([^()]+)\),(\w+)=>\2\.charCodeAt\(0\)\)",
        r"bytes812(\1)",
        text,
    )


def optimize(js):
    # Cache code only. Each panel receives a new instance with private memory.
    i, j, workers = catalog(js, "workerSource415")
    for lane, src in workers.items():
        src = decode(src)
        src, n = re.subn(
            r"new WebAssembly.Module\(\s*(bytes812\('[^']+'\))\)", r"module812(\1)", src
        )
        assert n, lane
        # Store each compiled module by its exact constant, never by length.
        src = re.sub(r"module812\(bytes812\(('[^']+')\)\)", r"module812(\1)", src)
        workers[lane] = (
            DECODE
            + """const code812=new Map();
function module812(s){
 if(!code812.has(s))code812.set(s,new WebAssembly.Module(bytes812(s)));
 return code812.get(s);
}
"""
            + src
        )
    js = decode(js[:i]) + dumps(workers) + decode(js[j:])
    js = once(
        js,
        '"use strict";\n// One synchronous',
        '"use strict";\n' + DECODE + "// One synchronous",
    )
    js = once(
        js,
        "    advance(performance.now());\n    present(views[0]);",
        """    advance(performance.now());
    boot.bound=performance.now();
    // Yield to queued uploads and layout while the progress surface still owns input.
    await new Promise(done=>requestAnimationFrame(done));
    present(views[0]);""",
    )
    # A busy wait at mount used to block loading UI for the full first solve.
    # Use the same signed mailbox for ticket one and fail on a missed ticket.
    js = once(
        js,
        "if(scheduled799&&id>1&&dt>0&&view.defer96)mail806.set(flag,id);",
        "if(scheduled799&&view.defer96)mail806.set(flag,id);",
    )
    js = once(
        js,
        "    advance(performance.now());\n    boot.bound",
        """    scheduled799=true;
    try{advance(performance.now())}finally{scheduled799=false}
    if(mail806.size&&Atomics.waitAsync)await ready806();
    commit799();
    boot.bound""",
    )
    # Parse the worker's own constant Wasm bytes alongside GLB loading.
    js = once(
        js,
        " const url=URL.createObjectURL(new Blob([workerSource415[key]??workerSource415.silk],{type:'text/javascript'}));",
        """ const code=workerSource415[key]??workerSource415.silk;
 const primer=[...new Set(Array.from(code.matchAll(/module812\\('([A-Za-z0-9+/=]+)'\\)/g),m=>m[1]))];
 const warm=primer.map(s=>"module812('"+s+"');").join("");
 const url=URL.createObjectURL(new Blob([code,'\\n',warm],{type:'text/javascript'}));""",
    )
    js = once(js, "line.max=48;", "line.max=32;")
    # During a cold rebind, retain a reference to the compiled GPU programs
    # only until the replacement's own paint variants have been drawn.
    js = once(
        js,
        "    for (const group of cache.values()) for (const mat of group.values()) mat.dispose();",
        """    const old=window.boot810?.rebind812;
    for(const group of cache.values())for(const mat of group.values()){
     if(old)old.push(mat);else mat.dispose();
    }""",
    )
    js = once(
        js,
        "   if(views[0]===v)buildViews();",
        """   if(views[0]===v){
    boot.rebind812=[];
    buildViews();
   }""",
    )
    js = once(
        js,
        "   note.remove();",
        """   for(const mat of boot.rebind812||[])mat.dispose();
   delete boot.rebind812;
   note.remove();""",
    )
    js = once(
        js,
        "    await new Promise(done=>requestAnimationFrame(done));\n    present(views[0]);",
        """    await new Promise(done=>requestAnimationFrame(done));
    boot.paintRequested=performance.now();
    present(views[0]);""",
    )
    # Start at the actual request for pose zero. Its own submission latency
    # counts as elapsed wall time, even if this creates a backlog.
    js = once(
        js,
        "boot.phase='ready';previousFrame=boot.ready;",
        "boot.phase='ready';previousFrame=boot.paintRequested??boot.ready;",
    )
    # The entry rack needs all common fixed-mesh carry modes before the first
    # switch. Hand-selectable paired weapons still resolve against the live UI.
    js = once(
        js,
        "(sword_2h|axe_hammer_2h|axe_2h|spear_2h)_(walk|run|front|sweep|block)",
        "(sword_2h|axe_hammer_2h|axe_2h|spear_2h|ranged_line)_(idle|crouch|walk|run|front|sweep|block)",
    )
    return js
