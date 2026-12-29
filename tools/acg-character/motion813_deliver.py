"""Allow a completed, new ticket to paint even when the previous RAF callback is late."""

from motion807_stage import once


def deliver(js):
    # presentedBetween806 describes display callbacks, not solver ownership.
    # A stale completion cannot own the pending task after commit799 consumes it.
    js = once(
        js,
        " let waiting806=null,presentedBetween806=false;",
        """ let waiting806=null,presentedBetween806=false;
 stats.overlap813=0;
 function submit813(v){
  if(presentedBetween806)stats.overlap813++;
  paint806(v);presentedBetween806=true;
 }""",
    )
    js = once(
        js,
        """&&Atomics.waitAsync&&!arm808(current)&&!presentedBetween806){
   paint806(current);presentedBetween806=true;""",
        """&&Atomics.waitAsync&&!arm808(current)){
   submit813(current);""",
    )
    js = once(
        js,
        """if(pending799!==task||v!==current||v!==views[0]||document.hidden||focus==='reference'||presentedBetween806)return;
   paint806(v);presentedBetween806=true;""",
        """if(!changed||pending799!==task||v!==current||v!==views[0]||document.hidden||focus==='reference')return;
   submit813(v);""",
    )
    js = once(
        js, "  if(!delivered)paint806(v);", "  if(changed||!delivered)paint806(v);"
    )
    return js
