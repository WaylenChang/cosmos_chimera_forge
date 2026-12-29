"""Build a private derivative from the pinned, reproducible 405 player."""

import argparse
import base64
import json

import perf405
from perf329 import here, release

ROOM = release.BASE / "perf412"
PORT = 19222
URL = f"http://127.0.0.1:{PORT}"
CONTROL = "81abfe6cebb913d2a42fee322129ea6953ab8ae8a8d99cf48c510f42219271c3"


def transform(src):
    def replace(old, new):
        nonlocal src
        release.require(src.count(old) == 1, old)
        src = src.replace(old, new)

    # A matched transport solver uses exactly the same immutable row layout.
    # Share only this mesh's frame objects. Node history remains per solver.
    replace(
        "function skirtMaterial(targets,depth,columns,closed,transport=false){",
        "function skirtMaterial(targets,depth,columns,closed,transport=false,frames412){",
    )
    replace(
        "     if(closed)solvers.push(skirtMaterial(group,length,width,closed,true));\n"
        "     solvers.push(skirtMaterial(group,length,width,closed));",
        """     const pair=closed&&!window.baseline329?new Map():null;
     if(closed)solvers.push(skirtMaterial(group,length,width,closed,true,pair));
     solvers.push(skirtMaterial(group,length,width,closed,false,pair));""",
    )
    replace(
        "  const table=new Map(),map=[];\n  for(let i=0;i<p.count;i++){",
        """  const table=frames412?.get(t)??new Map(),map=[];
  frames412?.set(t,table);
  for(let i=0;i<p.count;i++){""",
    )
    replace(
        "    if(prior.size!==table.size)throw Error('Waist frame count');",
        """    if(prior===table){
     window.waistStats351.shared++;
     window.waistStats351.sharedRows412+=table.size;
     continue;
    }
    if(prior.size!==table.size)throw Error('Waist frame count');""",
    )
    replace("shared:0,loads:0,substeps:0,slips:0", "shared:0,sharedRows412:0,loads:0,substeps:0,slips:0")
    replace(
        "function skirt56(view,meshes,parts,cleanup){",
        (here / "fit412.js").read_text(encoding="utf8")
        + "\nfunction skirt56(view,meshes,parts,cleanup){",
    )
    replace(
        " return {update,fit,support,advance318,frame318,slide318,export362}",
        " return {update,fit,support,advance318,frame318,slide318,export362,clearLining412(){lining.fill(0)}}",
    )
    replace(
        " function skirts(){\n\n  for(const layer",
        """ const stats412=window.fitStats412??={prepared412:0,accepted412:0,retry412:0,earlyMs412:0,pushes412:0};
 function skirts(accepted=false){
  if(!accepted)for(const layer""",
    )
    replace(
        " function pressure337(finish,prepared=false,snapshot=null,rays=null){",
        """ function pressure337(finish,prepared=false,snapshot=null,rays=null,staged=null){
  let pushes=0;""",
    )
    replace(
        "    if(push<=0)continue;\n    inv.elements.fill(0);",
        "    if(push<=0)continue;\n    pushes++;\n    inv.elements.fill(0);",
    )
    replace(
        "  skirts();\n  if(window.thighStats368)",
        """  stats412.pushes412+=pushes;
  skirts(staged&&staged(pushes));
  if(window.thighStats368)""",
    )
    replace(
        "  return rays=>pressure337(finish,true,snapshot,rays);",
        """  let staged;
  const apply=rays=>pressure337(finish,true,snapshot,rays,staged);
  if(snapshot&&!window.trace318)apply.stage412=()=>{
   if(staged)throw Error('Duplicate skirt preview');
   staged=fit412(targets,legs73,stats412);
  };
  return apply;""",
    )
    replace(
        '    view.fabric26.swing85.begin371();window.phase105("earlyOrnaments");',
        """    view.fabric26.swing85.begin371();window.phase105("earlyOrnaments");
    if(skirt?.stage412){skirt.stage412();window.phase105("earlyFit412")}""",
    )
    return src


def inputs():
    src = perf405.room
    release.require(release.digest(src / "studio.js") == CONTROL, "405 changed")
    expected = release.MANIFEST["inputs"].copy()
    player = transform((src / "studio.js").read_text(encoding="utf8")).encode()
    verifier = release.replace_once((release.DEST / "verify.cjs").read_bytes(), ":19136/", f":{PORT}/")
    writes = {"studio.js": player, "verify.cjs": verifier}
    for name, data in writes.items():
        expected[name] = release.sha256(data).hexdigest()
    return {"inputs": expected, "generated": {}}, writes


def build(folder):
    release.build(folder)
    release.verify(folder)
    # Verify the original program in the sibling before changing the schedule.
    binary = base64.b64encode((perf405.room / "strip329.wasm").read_bytes()).decode()
    control = perf405.transform((folder / "studio.js").read_text(encoding="utf8"), binary)
    release.require(release.sha256(control.encode()).hexdigest() == CONTROL, "405 rebuild drift")
    for name, data in inputs()[1].items():
        (folder / name).write_bytes(data)
    (folder / "stage.json").write_text(json.dumps(dict(port=PORT)), encoding="ascii")


def check(folder=ROOM, live=False):
    manifest, _ = inputs()
    release.require(json.loads((folder / "stage.json").read_bytes()) == dict(port=PORT), "Port drift")
    release.amemori_room.verify(folder, live, manifest, URL, release.ENTRY)
    print("Verified 412", manifest["inputs"]["studio.js"], URL, flush=True)


if __name__ == "__main__":
    modes = argparse.ArgumentParser()
    actions = modes.add_mutually_exclusive_group()
    actions.add_argument("--stage", action="store_true")
    actions.add_argument("--serve", action="store_true")
    args = modes.parse_args()
    if args.stage:
        release.amemori_room.stage(ROOM, build, check)
    check(live=not (args.stage or args.serve))
    if args.serve:
        release.amemori_room.serve(ROOM, inputs()[0], release.ENTRY)
