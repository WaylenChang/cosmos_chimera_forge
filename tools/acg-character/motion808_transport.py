"""Carry world-space history through the moving origin of a travelling blend."""

import json
from motion807_stage import once, dumps


def transport(js):
    # A travelling take is authored around its own origin. The fraction of
    # origin change in the current mixer sample is not a support velocity.
    def patch(a, b):
        nonlocal js
        js = once(js, a, b)

    patch(
        "function sequenceSample804(v,t){",
        """function origin808(v,prev,next,mix){
 const timeline=c=>c.tracks.find(t=>/(^|[.\\/])Hips\\.position$/.test(t.name));
 const from=timeline(prev),to=timeline(next);
 if(!from||!to||!mix||prev===next)return;
 // Only the forward origin of a long travelling take changes. Keep
 // lateral stance, height, rotation and all motion within each take.
 const dz=to.values[2]-from.values[from.values.length-1];
 if(!Number.isFinite(dz)||Math.abs(dz)<=.35)return;
 const parent=v.bones.get('Hips').parent;
 mix.origin808=new THREE.Vector3(0,0,dz).applyMatrix3(new THREE.Matrix3().setFromMatrix4(parent.matrixWorld));
 mix.progress808=0;
}
function sequenceSample804(v,t){""",
    )
    patch(
        "  const mix=v.sequenceMix={old,hand,authored:new THREE.Matrix4(),span,stride};",
        """  const mix=v.sequenceMix={old,hand,authored:new THREE.Matrix4(),span,stride};
  origin808(v,prev,next,mix);""",
    )
    patch(
        " const u=local/mix.span;\n if(u>=1-1e-6||u<0){",
        """ const u=local/mix.span;
 if(mix.origin808&&u>=0){
  const alpha=u>=1-1e-6?1:smoothMotion(u);
  const delta=alpha-mix.progress808;
  if(delta>0&&delta<1)v.rebase808=mix.origin808.clone().multiplyScalar(delta);
  mix.progress808=alpha;
 }
 if(u>=1-1e-6||u<0){""",
    )
    patch(
        "  window.phase105();\n  clock=t;",
        """  window.phase105();
  v.rebase808=null;
  clock=t;""",
    )
    patch(
        "  try{window.fitFrame(v,t)}finally{v.defer96=false}",
        """  try{window.fitFrame(v,t)}finally{v.defer96=false;v.rebase808=null}""",
    )
    patch(
        " state.time=time;\n for(const s of state.streams.values()){",
        """ state.time=time;
 if(!(dt>0&&dt<=.16))view.rebase808=null;
 for(const s of state.streams.values()){
  if(view.rebase808&&s.point)s.point.add(view.rebase808);""",
    )
    patch(
        " return {actorV,localV,actorA,localA,velocity,acceleration,load,",
        """ return {actorV,localV,actorA,localA,velocity,acceleration,load,
  shift808(d){if(ready){last.add(d);base.add(d)}},""",
    )
    patch(
        "   outfit=signature;matrices.clear();",
        """   outfit=signature;matrices.clear();
   const delta808=view.rebase808;
   if(delta808&&dt>0){
    for(const h of hair)h.bob.shift808(delta808);
    for(const g of groups.values()){
     if(g.fabric){
      const {root,joint,end}=g.fabric;
      root.end.add(delta808);joint.x.add(delta808);end.x.add(delta808);
     }else g.bob.shift808(delta808);
    }
   }""",
    )
    patch(
        "   for(const h of sides)h.fitted=false;",
        """   for(const h of sides){
    h.fitted=false;
    if(view.rebase808&&api.interval>0)for(const q of h.strap.nodes){
     q.x.add(view.rebase808);q.end.add(view.rebase808);
    }
   }""",
    )
    # Input is owned by the current ticket. No second integrator, new clock
    # or contact approximation. Never transport an uninitialized lane.
    patch(
        " const input=shared415(2);let lastClock,lastPhase,lastClip;",
        """ const input=shared415(6);let lastClock,lastPhase,lastClip;""",
    )
    patch(
        "  input[0]=dt;",
        """  input[0]=dt;
  input[2]=input[3]=input[4]=0;
  if(id>1&&dt>0&&dt<=.16&&view.rebase808)view.rebase808.toArray(input,2);""",
    )
    patch(
        "   stats.work+=phases[0];stats.done++;",
        """   stats.work+=phases[0];stats.done++;
   stats.rebases808=(stats.rebases808||0)+(input[2]!==0||input[3]!==0||input[4]!==0?1:0);
   stats.resets808=(stats.resets808||0)+input[5];""",
    )
    i = js.index("const workerSource415=") + len("const workerSource415=")
    workers, j = json.JSONDecoder().raw_decode(js, i)
    for kind, w in workers.items():
        w = "let move808=null,resets808=0;\n" + w
        w = once(
            w,
            "  run415(dt);",
            """  move808=input[2]||input[3]||input[4]?new THREE.Vector3().fromArray(input,2):null;
  resets808=0;
  run415(dt);
  input[5]=resets808;""",
        )
        if kind == "silk":
            w = once(
                w,
                "  for(const j of joints){\n   j.from.copy(j.to);",
                """  if(ready&&move808){
   for(const q of particles164)q.x.add(move808);
   for(const q of fixed)q.x.add(move808);
   pivot164.add(move808);
   for(const j of joints)j.to.add(move808);
  }
  for(const j of joints){
   j.from.copy(j.to);""",
            )
            w = once(
                w,
                "  const {steps,h}=clothStep174(dt,reset?21:0);",
                """  if(reset)resets808++;
  const {steps,h}=clothStep174(dt,reset?21:0);""",
            )
        else:
            assert kind == "waist"
            w = once(
                w,
                "  prior.set(field);oldHip.copy(inv);",
                """  prior.set(field);oldHip.copy(inv);
  if(valid318&&move808)oldHip.multiply(new M().makeTranslation(-move808.x,-move808.y,-move808.z));""",
            )
            w = once(
                w,
                "   q.start.copy(q.end);q.end.copy(q.rest).applyMatrix4(q.frame.m);",
                """   if(ready&&move808){q.x.add(move808);q.end.add(move808)}
   q.start.copy(q.end);q.end.copy(q.rest).applyMatrix4(q.frame.m);""",
            )
            w = once(
                w,
                "  if(reset)fitting420=true;",
                "  if(reset){fitting420=true;resets808++}",
            )
        workers[kind] = w
    return js[:i] + dumps(workers) + js[j:]
