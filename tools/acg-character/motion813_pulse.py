"""Wake exactly at a requested absolute deadline without spinning on the renderer."""

from motion807_stage import once


def pulse(js):
    # A dedicated sleeper owns no physics or rendered data. It can only
    # request a recheck of the same monotonic clock on the main thread.
    js = once(
        js,
        " function schedule(){\n  timer=null;",
        """ let sleeper813=null,alarm813=0;
 const pulse813=stats.sleeper813={armed:0,fired:0,fallback:0};
 if(globalThis.crossOriginIsolated&&typeof SharedArrayBuffer!=='undefined'){
  const source='const latch=new Int32Array(new SharedArrayBuffer(4));'+
    'onmessage=({data:[serial,base,due]})=>{'+
    'const at=due+(base-performance.timeOrigin);'+
    'const rest=at-performance.now();'+
    'if(rest>0)Atomics.wait(latch,0,0,rest);'+
    'postMessage(serial)}';
  const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'}));
  try{
   sleeper813=new Worker(url);
   sleeper813.onmessage=({data})=>{
    if(data!==token104||timer!==-1)return;
    pulse813.fired++;alarm813=0;schedule();
   };
   sleeper813.onerror=()=>{
    sleeper813?.terminate();sleeper813=null;pulse813.fallback++;
    if(alarm813===token104&&timer===-1)schedule();
   };
  }finally{URL.revokeObjectURL(url)}
 }
 function schedule(){
  timer=null;""",
    )
    js = once(
        js,
        "  else if(wait<4.5&&globalThis.scheduler?.postTask){",
        """  else if(sleeper813&&wait>.35){
   timer=-1;alarm813=++token104;pulse813.armed++;
   sleeper813.postMessage([alarm813,performance.timeOrigin,now+Math.min(34,1000*(1/30-sim.debt)/rate)]);
  }else if(sleeper813){
   timer=-1;wake104.port2.postMessage(++token104);
  }else if(wait<4.5&&globalThis.scheduler?.postTask){""",
    )
    return js


def follow(js):
    # Track the moving root for the banner and wheel in the default
    # full-body camera. Preserve orbit, manual views and the sampled pose.
    js = once(
        js, "  let scale=0,lift=0,track=0;", "  let scale=0,lift=0,track=0,travel813=0;"
    )
    js = once(
        js,
        "   scale+=s*(wheel?.72:guard?.42:jump?.41:roll?.34:0);",
        """   const dash=c.name==='chr_atk_banner_2h_dash';
   if(dash||wheel)travel813+=s;
   scale+=s*(dash?.86:wheel?.72:guard?.42:jump?.41:roll?.34:0);""",
    )
    js = once(
        js,
        "  v.camera.position.y+=lift;",
        """  v.camera.position.y+=lift;
  if(travel813){
   const hips=v.bones.get('Hips').position;
   v.camera.position.z+=travel813*(hips.z+.20);
   v.camera.position.x+=travel813*hips.x;
  }""",
    )
    return js
