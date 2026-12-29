"""Exercise fresh bindings and a first stow on disposable actors only."""

from motion807_stage import once


def prepare(js, ui):
    # Keep both SVG lists laid out. A collapsed, inert tab has no input,
    # accessibility or scrolling footprint. The wardrobe stays lazy.
    ui = once(
        ui,
        "   panel.hidden=i!==index;",
        """   if(i===1)panel.hidden=i!==index;
   else{
    panel.inert=i!==index;
    panel.style.cssText=i===index?'':'height:0;min-height:0;flex:none;overflow:clip;opacity:0;pointer-events:none';
   }""",
    )
    js = once(js, "line.max=32;", "line.max=48;")
    js = once(
        js,
        "   for(let i=0;i<line.max;i++){",
        """   const api=window.playback96;
   const tool=equipment805[v.clip.name];
   const exercise=tool&&window.armed803?.menu[v.clip.name]&&!api.queued806;
   const other=exercise&&Array.from(asset.actualClips.values()).find(c=>
    /^chr_adv_(axe_hammer_2h|sword_2h)_walk$/.test(c.name)&&equipment805[c.name]?.id!==tool.id);
   const originalQueue=api.queued806;
   for(let i=0;i<line.max;i++){""",
    )
    js = once(
        js,
        "    try{sample(v,i/30)}finally{scheduled799=false}",
        """    try{
     if(other&&i===12){
      v.undo806?.(v);
      api.queued806=[other];
      transfer805(v,{kind:'sheathe'},i/30);
     }
     sample(v,i/30);
    }finally{scheduled799=false}""",
    )
    js = once(
        js,
        "   if(views[0]===v){\n    boot.rebind812=[];",
        """   if(other){
    api.queued806=originalQueue;
    boot.stow=!!v.exchange805;
   }
   if(views[0]===v){
    boot.rebind812=[];""",
    )
    # Cache an unplayed action with the actual actor's mixer. Existing
    # gesture805 always derives the hand splines again from the live pose.
    js = once(
        js,
        "    boot.bound=performance.now();",
        """    if(other&&actor!==v&&actor.clip===v.clip){
     actor.mixer.clipAction(gesture805(actor,'sheathe',tool));
    }
    boot.bound=performance.now();""",
    )
    return js, ui


def rebind(js):
    # V8 sees new closure instances on the second binding. Exercise that
    # change once before the real reset. Keep only the compiled materials.
    js = once(js, "line.max=48;", "line.max=40;")
    js = once(
        js,
        "   for(let i=0;i<line.max;i++){",
        """   let origin812=0;
   for(let i=0;i<line.max;i++){""",
    )
    js = once(js, "     sample(v,i/30);", "     sample(v,(i-origin812)/30);")
    js = once(
        js,
        "    line.value=i+1;",
        """    line.value=i+1;
    if(i===19&&views[0]===v){
     if(other){
      api.queued806=originalQueue;
      boot.stow=!!v.exchange805;
     }
     boot.rebind812=[];
     buildViews();
     v=views[0];
     origin812=i+1;
     if(!supported(v)||clock!==0)throw Error('Failed second warm binding');
    }""",
    )
    js = once(
        js,
        "   if(other){\n    api.queued806=originalQueue;\n    boot.stow=!!v.exchange805;\n   }\n   if(views[0]===v){\n    boot.rebind812=[];",
        """   if(other)api.queued806=originalQueue;
   if(views[0]===v){
    boot.rebind812??=[];""",
    )
    return js
