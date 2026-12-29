"""Use the sewn velocity to disambiguate a fast continuous arm sweep."""

import json
from motion807_stage import once, dumps


def swept(js, extended=False):
    js = once(js, " const input=shared415(6);", " const input=shared415(8);")
    js = once(
        js,
        "  lastPhase=phase;lastClip=view.clip;lastClock=clock;",
        """  input[6]=+(id>2&&Math.abs(dt-1/30)<1e-6&&view.clip===lastClip&&
    !view.exchange805&&!view.sequenceMix&&!view.rebase808&&
    Math.abs(phase-lastPhase-dt)<1e-6&&Math.abs(clock-lastClock-dt)<1e-6);
  lastPhase=phase;lastClip=view.clip;lastClock=clock;""",
    )
    js = once(
        js,
        "   stats.resets808=(stats.resets808||0)+input[5];",
        """   stats.resets808=(stats.resets808||0)+input[5];
   stats.sweeps808=(stats.sweeps808||0)+input[7];""",
    )
    i = js.index("const workerSource415=") + len("const workerSource415=")
    workers, j = json.JSONDecoder().raw_decode(js, i)
    w = workers["silk"]
    w = once(
        w,
        "let move808=null,resets808=0;",
        "let move808=null,resets808=0,continuous808=false,sweeps808=0;",
    )
    w = once(
        w,
        "  run415(dt);",
        """  continuous808=input[6]===1;sweeps808=0;
  run415(dt);
  input[7]=sweeps808;""",
    )
    w = once(
        w,
        "  let reset=!ready||dt<0||dt>.16;",
        """  let reset=!ready||dt<0||dt>.16;
  let fast808=false;""",
    )
    w = once(
        w,
        "   if(q.x.distanceTo(q.end)>(dt===0?.00001:.35))reset=true;",
        """   const travel=q.x.distanceTo(q.end);
   if(travel>(dt===0?.00001:.35)){
    // q.v is the previous pin velocity. A true jump is still large
    // after subtracting the predicted movement. Keep the same limit
    // on both the prediction residual and each interpolated substep.
    if(ready&&continuous808&&travel/4<=.35&&
       d.subVectors(q.end,q.x).addScaledVector(q.v,-dt).length()<=.35)fast808=true;
    else reset=true;
   }""",
    )
    w = once(
        w,
        "  const {steps,h}=clothStep174(dt,reset?21:0);",
        """  const swept808=fast808&&!reset;
  if(swept808)sweeps808++;
  const {steps,h}=swept808?{steps:4,h:dt/4}:clothStep174(dt,reset?21:0);""",
    )
    if extended:
        # Resolve fast loading and deceleration at the same time scale as
        # the sweep. Both the old velocity and new chord belong to the pin.
        w = once(
            w,
            "   const travel=q.x.distanceTo(q.end);",
            """   const travel=q.x.distanceTo(q.end);
   if(continuous808&&(travel>.35/2||q.v.lengthSq()*dt*dt>(.35/2)**2))fast808=true;""",
        )
    workers["silk"] = w
    return js[:i] + dumps(workers) + js[j:]
