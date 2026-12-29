"""Exercise a second binding in the disposable garment lanes without constructing another full view."""

from motion807_stage import once


def bind(js):
    js = once(
        js,
        " const worker=pool415.get(kind);",
        """ const generation813=view.prepareLane813;
 const worker=pool415.get(kind);""",
    )
    # The same mailbox close path runs before replacement. The real actor
    # never has this property and retains its own uninterrupted integration.
    js = once(
        js,
        "return {valid:()=>valid.every(f=>f()),submit,close(){",
        "return {valid:()=>view.prepareLane813===generation813&&valid.every(f=>f()),submit,close(){",
    )
    js = once(
        js,
        "    const start=performance.now();\n    scheduled799=true;",
        """    if(i===13&&v===views[0])v.prepareLane813=1;
    const start=performance.now();
    scheduled799=true;""",
    )
    # Keep the opaque progress element until this callback. Resolve the
    # changed page layout before the submitted zero pose starts the clock.
    js = once(
        js,
        "  const lock=[...document.body.children].filter(k=>k!==note&&!k.inert);",
        """  const lock=[...document.body.children].filter(k=>k!==note&&!k.inert);
  let unlocked813=false;
  const unlock813=()=>{
   if(unlocked813)return;
   unlocked813=true;
   note.remove();
   for(const k of lock)k.inert=false;
   prior?.focus?.({preventScroll:true});
  };""",
    )
    js = once(
        js,
        "    boot.paintRequested=performance.now();",
        """    unlock813();
    stage.getBoundingClientRect();
    boot.paintRequested=performance.now();""",
    )
    js = once(
        js,
        "   delete boot.rebind812;\n   note.remove();\n   for(const k of lock)k.inert=false;\n   prior?.focus?.({preventScroll:true});",
        """   delete boot.rebind812;
   unlock813();""",
    )
    return js
