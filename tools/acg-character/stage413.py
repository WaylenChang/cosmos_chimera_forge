"""Build a separate 413 room with the exact 412 model, kernels and controls."""
import argparse
import json
from pathlib import Path

import stage412
from stage412 import here, release

ROOM = release.BASE / "perf413"
PORT = 19223
URL = f"http://127.0.0.1:{PORT}"
PIN = "2d97f4ca9f098d72c2da17d985776263134ff5322fe826e733d806737e1971ee"


def transform(src):
    def change(a, b):
        nonlocal src
        release.require(src.count(a) == 1, (a[:100], src.count(a)))
        src = src.replace(a, b)

    def between(a, b):
        i = src.index(a)
        return src[i:src.index(b, i)]

    # The two routes use the same integration, interpolation and projection code.
    worker = (here / "waist413.js").read_text(encoding="utf8")
    hip = between(" function frame318(t,before,h)", " function slide318(node")
    kernel = between("const api362=new WebAssembly.Instance(", "function projector362(")
    worker = worker.replace("// HIP_INTERPOLATION", hip).replace("// CONTACT_KERNEL", json.dumps(kernel) + ",")
    cuts = between("   for(const [part,length,width,closed]", "\n  }\n  const support=[],moving=[]")
    change(between("function waistPanels(){", "// Project each material path"),
           "function cuts413(active){\n const solvers=[];\n" + cuts + "\n return solvers;\n}\n" + worker)
    change(" return (dt,legs,support,moving,pose)=>{", " function solve413(dt,legs,support,moving,pose){")
    change(" };\n}\n\nconst module330=", """ }
 solve413.size413=nodes.length;
 solve413.history413=(save,state)=>{
  checkpoint413(nodes,save,state);
  if(!save)ready=true;
 };
 return solve413;
}

const module330=""")
    change("const motion=closed?(t.slip322", "const motion=closed&&!t.motion413?(t.slip322")
    change("  if(closed)for(let j=start;j<end;j++)motion[j].fromArray(slip,3*(j-start));",
           """  if(closed&&t.motion413)t.motion413.set(slip.subarray(0,3*(end-start)),3*start);
  else if(closed)for(let j=start;j<end;j++)motion[j].fromArray(slip,3*(j-start));""")
    change("    if(r)for(let c=0;c<w;c++)v.add(s.t.slip322[r*w+c]);",
           """    if(r)for(let c=0;c<w;c++){
     const j=r*w+c;
     v.add(s.t.motion413?temp.fromArray(s.t.motion413,3*j):s.t.slip322[j]);
    }""")
    change(" finish346.prepare=prepare346;", " finish346.frames413=frames;\n finish346.prepare=prepare346;")
    change("   if(!reference){run354(matrices,table);continue}",
           "   if(!reference){if(!finish346.packed413)run354(matrices,table);continue}")
    change("export362,clearLining412()", """export362,snapshot413(matrices,fields){
  oldHip.toArray(matrices);inv.toArray(matrices,16);fields.set(prior);fields.set(field,4160);
 },clearLining412()""")
    change(" function integrate337(){", """ let started413=false;
 function prepare413(){""")
    change("  legs73.advance318();return view.cloth86.skirts(targets,view.cloth86.elapsed,legs73);",
           """  legs73.advance318();
 }
 function integrate337(){
  if(!started413)prepare413();
  started413=false;
  return view.cloth86.skirts(targets,view.cloth86.elapsed,legs73);""")
    change(" press337.begin=()=>{", """ press337.early413=()=>{
  if(!view.defer96||window.baseline329||window.trace318||window.material165)return;
  if(started413)throw Error('Duplicate lower step');
  view.join103?.();
  prepare413();
  view.cloth86.skirts.early413(targets,view.cloth86.elapsed,legs73);
  started413=true;
 };
 press337.begin=()=>{""")
    change("  for(const f of sleeveFinishes){", """  press56?.early413();
  if(press56)window.phase105('lowerStart413');
  for(const f of sleeveFinishes){""")

    # Use existing panel lanes. Store the ordered list once per mounted batch,
    # then post only a ticket until a retry changes the set or its order.
    change(" let execute,api;", " let execute,api,resident413;")
    change("  for(const storage of buffers)execute(storage,ticket,owner);",
           """  if(buffers)resident413=buffers;
  for(const storage of resident413)execute(storage,ticket,owner);""")
    change("  for(const {worker,ready,owner} of finishPool339)if(Atomics.load(ready,0)===1)worker.postMessage({buffers,ticket,owner});",
           """  for(const lane of finishPool339)if(Atomics.load(lane.ready,0)===1){
   const previous=lane.list413;
   const same=previous?.length===buffers.length&&previous.every((b,i)=>b===buffers[i]);
   lane.worker.postMessage({buffers:same?null:buffers,ticket,owner:lane.owner});
   if(same)transfer413.panelReuse++;
   else{lane.list413=buffers;transfer413.panelLists++}
  }""")

    # Keep fallback poses on the original local path. Only completed worker
    # tickets may publish both sleeve attributes, never a partially fitted face.
    change("function buffers335(n,bodyCount,sab){",
           (here / "sleeve413.js").read_text(encoding="utf8") + "\nfunction buffers335(n,bodyCount,sab){")
    change("n*(6+6+24+18)", "n*(6+6+6)")
    change("refs:take(24*n),out:take(6*n),dir:take(6*n),support:", "support:")
    change(between("  const panels=rest.map((face,f)=>({refs:", "  const joints=Array.from({length:3}"),
           "  const batch=sleeveBatch413(config,N),panels=batch.panels;\n")
    change("   store335(data.out,draw154);store335(data.dir,dirs172);store335(data.support,support242);",
           "   batch.finish(draw154,dirs172);store335(data.support,support242);")
    change("read335.toString()+", r"read335.toString()+'\n'+sleeveBatch413.toString()+'\n'+write391.toString()+")
    change("  const config={ids,side,tri:armFaces196,", """  const block=sleeveLayout413(panels,N);
  const config={ids413:block.ids,transforms413:block.transforms,positions413:block.positions,
   thickness413:thickness172,ids,side,tri:armFaces196,""")
    change("return {record,worker,data,ids,config,ticket:0}", "return {record,worker,data,ids,config,block,ticket:0}")
    change(between("  for(let f=0;f<2;f++)for(let i=0;i<N;i++){\n   const m=panels[f].refs[i].m.elements,offset=",
                   "  for(let j=0;j<3;j++)joints[j].at.toArray"), "  lane.block.send();\n")
    change("   read335(data.out,draw154);read335(data.dir,dirs172);read335(data.support,support242);",
           "   lane.block.publish();stats335.writes391+=4*N;read335(data.support,support242);")
    change("   if(!join||!join()){", "   if(join&&join())return;\n   {")
    return src


def inputs():
    src = stage412.ROOM / "studio.js"
    release.require(release.digest(src) == PIN, "412 player drift")
    expected = stage412.inputs()[0]["inputs"].copy()
    writes = {"studio.js": transform(src.read_text(encoding="utf8")).encode(),
              "verify.cjs": release.replace_once((stage412.ROOM / "verify.cjs").read_bytes(),
                                                ":19222/", f":{PORT}/")}
    for name, data in writes.items():
        expected[name] = release.sha256(data).hexdigest()
    return {"inputs": expected, "generated": {}}, writes


def check(folder=ROOM, live=False):
    manifest, _ = inputs()
    release.require(json.loads((folder / "stage.json").read_bytes()) == dict(port=PORT), "413 port")
    release.amemori_room.verify(folder, live, manifest, URL, release.ENTRY)
    print("Verified 413", manifest["inputs"]["studio.js"], URL, flush=True)


def build(folder):
    if not (folder / "stage.json").exists():
        stage412.build(folder)
    stage412.check(folder)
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
        if ROOM.exists() and release.digest(ROOM / "studio.js") == PIN:
            build(ROOM)
        else:
            release.amemori_room.stage(ROOM, build, check)
    check(live=not (args.serve or args.stage))
    if args.serve:
        release.amemori_room.serve(ROOM, inputs()[0], release.ENTRY)
