"""Avoid synchronous tab reflows and recompiling a stowed rack shader."""

from motion807_stage import once


def rack(js, ui):
    # Only these two small, unsampled materials can bridge the first mount.
    # Dispose the warm pair as soon as an actual rack has been drawn.
    js = once(
        js,
        " rack.leather.dispose();rack.brass.dispose();delete v.rack806;",
        """ const boot=window.boot810;
 if(boot?.phase==='preparing'&&boot.stow&&!boot.keeper812){
  boot.keeper812=[rack.leather,rack.brass];
 }else{rack.leather.dispose();rack.brass.dispose()}
 delete v.rack806;""",
    )
    js = once(
        js,
        "   renderer.render(v.scene,v.camera);\n   stats.paints++;",
        """   renderer.render(v.scene,v.camera);
   if(v.rack806&&boot.keeper812&&boot.phase==='ready'){
    for(const mat of boot.keeper812)mat.dispose();
    delete boot.keeper812;
   }
   stats.paints++;""",
    )
    return js, scroll(ui)


def scroll(ui):
    # Preserve the original tab structure selected for this build.
    # Finish selection synchronously. Only scrolling may wait for layout.
    ui = once(
        ui,
        " function activate(index){\n  panels.forEach",
        " function activate(index){\n  rack.scrollTop=0;\n  panels.forEach",
    )
    ui = once(
        ui, "  rack.scrollTop=0;\n }\n const [motionPanel", " }\n const [motionPanel"
    )
    ui = once(
        ui, " function editQueue(change){", " function editQueue(change,reset=false){"
    )
    ui = once(
        ui,
        "  stopSequence();change();drawQueue();",
        "  stopSequence();change();drawQueue(reset);",
    )
    ui = once(ui, " function drawQueue(){", " function drawQueue(reset=false){")
    ui = once(
        ui, "  const offset=list.scrollLeft;", "  const offset=reset?0:list.scrollLeft;"
    )
    ui = once(
        ui,
        "  list.scrollLeft=offset;\n  updateSequence();",
        """  if(reset){
   const first=list.firstElementChild;
   requestAnimationFrame(()=>{if(list.firstElementChild===first&&sequenceIndex<=0)list.scrollLeft=0});
  }else list.scrollLeft=offset;
  updateSequence();""",
    )
    ui = once(
        ui,
        "   editQueue(()=>queue=names.slice());\n   list.scrollLeft=0;",
        "   editQueue(()=>queue=names.slice(),true);",
    )
    ui = once(
        ui,
        "  if(active&&!drag){\n   const rect=active.getBoundingClientRect()",
        """  if(active&&!drag)requestAnimationFrame(()=>{
   if(drag||list.children[sequenceIndex]!==active)return;
   const rect=active.getBoundingClientRect()""",
    )
    ui = once(
        ui,
        "   if(rect.right>bounds.right)list.scrollLeft+=rect.right-bounds.right;\n  }",
        "   if(rect.right>bounds.right)list.scrollLeft+=rect.right-bounds.right;\n  });",
    )
    return ui
