"""Keep fixed-step physics intact. Warm multiple instances before the live mount."""

from motion807_stage import once, catalog, dumps


def stamps(js):
    i, j, workers = catalog(js, "workerSource415")
    for k, src in workers.items():
        workers[k] = once(
            src,
            "  Atomics.store(flag,0,-id);",
            "  config.finish814[0]=performance.timeOrigin+performance.now();\n  Atomics.store(flag,0,-id);",
        )
    js = js[:i] + dumps(workers) + js[j:]
    js = once(
        js,
        " const config={kind,bones,packet,",
        " const config={kind,bones,packet,finish814:shared415(1),",
    )
    js = once(
        js,
        "   stats.work+=phases[0];",
        """   stats.completed814=config.finish814[0]-performance.timeOrigin;
   stats.work+=phases[0];""",
    )
    return once(
        js,
        "timing810:[stats.due810",
        "finish814:Object.values(live415).map(x=>x.completed814),timing810:[stats.due810",
    )


def optimize(js, tag):
    from motion814_kernel import install

    if tag != "814p":
        js = install(js)
    js = stamps(js)
    js = once(js, "line.max=32;", "line.max=64;")
    js = once(
        js,
        "   for(let i=0;i<line.max;i++){",
        """   let start814=0;
   boot.rebind812=[];
   for(let i=0;i<line.max;i++){""",
    )
    js = once(
        js,
        "    try{sample(v,i/30)}finally{scheduled799=false}",
        "    try{sample(v,(i-start814)/30)}finally{scheduled799=false}",
    )
    js = once(
        js,
        "    line.value=i+1;",
        """    line.value=i+1;
    // Exercise both first-tick closure specialization and new buffers.
    if((i===23||i===43)&&v===views[0]){
     if(boot.rack813)v.scene.remove(boot.rack813.keeper);
     buildViews();
     v=views[0];
     if(!supported(v)||clock!==0)throw Error('Invalid preparatory mount');
     if(boot.rack813)v.scene.add(boot.rack813.keeper);
     start814=i+1;
    }""",
    )
    js = once(js, "    boot.rebind812=[];\n    buildViews();", "    buildViews();")
    # Finish expensive cleanup before releasing the progress surface.
    js = once(
        js,
        "    boot.paintRequested=performance.now();",
        """    for(const mat of boot.rebind812||[])mat.dispose();
    delete boot.rebind812;
    for(const k of lock)k.inert=false;
    prior?.focus?.({preventScroll:true});
    stage.getBoundingClientRect();
    await new Promise(done=>requestAnimationFrame(done));
    boot.paintRequested=performance.now();""",
    )
    js = once(
        js,
        "   note.remove();\n   for(const k of lock)k.inert=false;\n   prior?.focus?.({preventScroll:true});",
        """   note.remove();
   if(boot.phase==='failed')for(const k of lock)k.inert=false;""",
    )
    # The worker sleeps through most of the wait. Return to the ordinary
    # monotonic deadline check just before expiry to bound timer quantization.
    js = once(
        js,
        "if(rest>0)Atomics.wait(latch,0,0,rest);",
        "if(rest>1.1)Atomics.wait(latch,0,0,rest-1.1);",
    )
    js = once(js, "else if(sleeper813&&wait>.35)", "else if(sleeper813&&wait>1.2)")
    if tag not in ("814p", "814q", "814"):
        # The last disposable draw keeps its shared programs alive until
        # the live view has acquired them. Early disposal forces a recompile.
        js = once(
            js,
            """    for(const mat of boot.rebind812||[])mat.dispose();
    delete boot.rebind812;
    for(const k of lock)""",
            "    for(const k of lock)",
        )
        js = once(js, "line.max=64;", "line.max=56;")
        js = once(js, "(i===23||i===43)", "i===25")
        # Allow the browser to release detached warm-up views before paint zero.
        js = once(
            js,
            "    boot.paintRequested=performance.now();",
            """    await new Promise(done=>{
     if(window.requestIdleCallback)requestIdleCallback(()=>done(),{timeout:120});
     else requestAnimationFrame(done);
    });
    boot.paintRequested=performance.now();""",
        )
    return js
