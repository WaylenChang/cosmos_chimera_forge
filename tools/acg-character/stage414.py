"""Overlap current panel projection and the first ordered ring solve with sleeve work."""
import argparse
import json

import stage413
from stage413 import release

ROOM = release.BASE / "perf414"
PORT = 19224
URL = f"http://127.0.0.1:{PORT}"
PIN = "764c33bea1d0dcd2e8d76eb2145ecfccef3bc7d3e82a33276ae43ec097684faa"


def transform(src):
    def change(a, b):
        nonlocal src
        release.require(src.count(a) == 1, (a[:100], src.count(a)))
        src = src.replace(a, b)

    # A ring may run concurrently with two sleeve interiors. Never hand the
    # same Wasm stack or a blocked message queue to both categories of work.
    change("const finishPool339=[];", "const finishPool339=[],helpers414=[];")
    change("   finishPool339.push({worker,ready,owner:i+1});", """   finishPool339.push({worker,ready,owner:i+1});
   if(i<2&&navigator.hardwareConcurrency>=8)helpers414.push(new Worker(url));""")
    change("const helper=finishPool339[side==='Left'?0:1]?.worker;",
           "const helper=helpers414[side==='Left'?0:1]??finishPool339[side==='Left'?0:1]?.worker;")
    change(" finish346.frames413=frames;", " finish346.parallel414=helpers414.length===2;\n finish346.frames413=frames;")
    change(" let started413=false;", " let started413=false,lastPush414=false;")
    change("panelLists:0,panelReuse:0", "panelLists:0,panelReuse:0,trial:0,used:0,veto:0,previewMs:0")
    # The sleeve field is not available yet. Hold the candidate in the private
    # panel vectors. Tube and trim routines write live attributes and stay late.
    change(" return pushed=>{", " const publish414=pushed=>{")
    change("  stats.accepted412++;\n  return true;\n };", """  stats.accepted412++;
  return true;
 };
 publish414.inputs=new Map(pending.map(({t,out,p,changed})=>[t,changed?out:p]));
 return publish414;""")
    change(" function finish346(view,prepared=false,rays){",
           " function finish346(view,prepared=false,rays,preview=null,accept=false){")
    change("  for(const surface of surfaces){if(surface.tube){round164(surface);continue}const {t,n,width,p,refs,world,move,length,gap,tube}=surface;",
           """  const panels=surfaces.filter(s=>!s.tube);
  const trace=window.trace318;
  if(!preview)for(const s of surfaces)if(s.tube)round164(s);
  if(!accept){
  for(const surface of panels){
   const {t,n,width,refs,world,move,length}=surface;
   const p=preview?.get(t)??surface.p;""")
    change("  const panels=surfaces.filter(s=>!s.tube);\n  const trace=window.trace318;\n  if(trace)",
           "  if(trace)")
    change('  routes319(view,panels);\n  phase368("project");',
           '  routes319(view,panels);\n  }\n  phase368("project");')
    change("  for(const strength of [1,.35,.1,0]){",
           "  for(const strength of [1,.35,.1,0]){\n   if(!accept||strength!==1){")
    change('   cloth290(active,48,rays);rays=null;\n  phase368("coupled");',
           """   cloth290(active,48,rays);rays=null;
   }
  phase368("coupled");
   if(preview)return;""")
    change("  skirts(staged&&staged(pushes));", """  lastPush414=pushes>0;
  const accepted=staged&&staged(pushes);
  skirts(accepted);
  if(staged?.preview){
   if(accepted)window.transfer413.used++;
   else window.transfer413.veto++;
  }""")
    change("  finish?.(view,prepared,rays);",
           "  finish?.(view,prepared,staged?.queried?null:rays,null,accepted&&staged.preview);")
    change("  if(snapshot&&!window.trace318)apply.stage412=()=>{",
           "  if(snapshot&&!window.trace318)apply.stage412=rays=>{")
    change("   staged=fit412(targets,legs73,stats412);",
           """   staged=fit412(targets,legs73,stats412);
   if(!lastPush414&&rays&&finish.parallel414){
    const start=performance.now();
    finish(view,true,()=>{rays();staged.queried=true},staged.inputs);
    staged.preview=true;
    window.transfer413.trial++;window.transfer413.previewMs+=performance.now()-start;
   }""")
    change("if(skirt?.stage412){skirt.stage412();", "if(skirt?.stage412){skirt.stage412(rays);")
    # Wait for the waist only at its first consumer. The chest upload reads
    # torso attributes only. An aliased or nonstandard mount joins immediately.
    change("  press56?.early413();\n  if(press56)window.phase105('lowerStart413');\n", "")
    change("  let pressure=press56;", """  press56?.early413();
  if(press56)window.phase105('lowerStart413');
  let pressure=press56;""")
    change("   pressure=press56.begin();", "   pressure=press56.lazy414();")
    change(" return press337;\n}", """ press337.lazy414=()=>{
  let next;
  const collect=()=>next??=press337.begin();
  const action=rays=>collect()(rays);
  action.stage412=rays=>collect().stage412?.(rays);
  action.ensure414=cloth=>{
   const inputs=new Set(cloth.map(({m})=>m.geometry.attributes.position.array.buffer));
   if(targets.some(t=>inputs.has(t.geo.attributes.position.array.buffer)))collect();
  };
  return action;
 };
 return press337;
}""")
    change('   window.phase105("sleeves");', '   skirt?.ensure414?.(cloth);\n   window.phase105("sleeves");')
    return src


def inputs():
    manifest, writes = stage413.inputs()
    release.require(release.sha256(writes["studio.js"]).hexdigest() == PIN, "413 drift")
    writes["studio.js"] = transform(writes["studio.js"].decode()).encode()
    writes["verify.cjs"] = release.replace_once(writes["verify.cjs"], ":19223/", f":{PORT}/")
    for name, data in writes.items():
        manifest["inputs"][name] = release.sha256(data).hexdigest()
    return manifest, writes


def check(folder=ROOM, live=False):
    manifest, _ = inputs()
    release.require(json.loads((folder / "stage.json").read_bytes()) == dict(port=PORT), "414 port")
    release.amemori_room.verify(folder, live, manifest, URL, release.ENTRY)
    print("Verified 414", manifest["inputs"]["studio.js"], URL, flush=True)


def build(folder):
    stage413.build(folder)
    stage413.check(folder)
    for name, data in inputs()[1].items():
        (folder / name).write_bytes(data)
    (folder / "stage.json").write_text(json.dumps(dict(port=PORT)), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stage", action="store_true")
    mode.add_argument("--serve", action="store_true")
    args = parser.parse_args()
    if args.stage:
        release.amemori_room.stage(ROOM, build, check)
    check(live=not (args.serve or args.stage))
    if args.serve:
        release.amemori_room.serve(ROOM, inputs()[0], release.ENTRY)
