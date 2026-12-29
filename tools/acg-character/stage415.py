"""Build a separate real-time fitting room from the sealed 414 player."""
import argparse
import base64
import json
import shutil
from pathlib import Path

import stage414
from stage414 import release

HERE = Path(__file__).parent
ROOM = release.BASE / "perf415"
PORT = 19225
URL = f"http://127.0.0.1:{PORT}"
PIN = "9cdc5176da8afecded00d9f3195470ecf3a72bac17757c92e1e9f90aa892cbb1"

def transform(src):
    # These ranges are an extraction table for the pinned generated 414 file.
    # The digest check is mandatory before any selection or substitution.
    release.require(release.sha256(src.encode()).hexdigest() == PIN, "414 source drift")
    lines = src.splitlines(keepends=True)

    def part(a, b):
        return "".join(lines[a-1:b])

    staged = lines.copy()

    def replace(a, b, new):
        release.require(staged[a-1:b] == lines[a-1:b], (a, b, "overlapping edits"))
        staged[a-1:b] = [new] + [""] * (b-a)

    def file(name):
        return (HERE / name).read_text(encoding="utf8")

    grid=release.BASE/'kernels415/grid415.wasm'
    release.require(release.digest(grid)=="a66a99ccf6b05467cfe7a3f8f98b976897d41a4832e90c91150e39e12d647ed6","Grid kernel drift")
    core = (file("worker415.js").replace('BINARY415',base64.b64encode(grid.read_bytes()).decode()) + "\n" + part(1253, 1253) + part(1328, 1335)
            + part(1393, 1425) + "}\n" + part(9504, 9526)
            + part(13396, 13748).replace("i+=arm?8:1", "i+=arm?12:6"))
    core=core.replace("return {update,fit,support,advance318", "return {inv,field,bones,update,fit,support,advance318")

    core = (core.replace("raw=dt*120", "raw=dt*30").replace("h:1/120", "h:1/30")
            .replace("arm?12:6", "arm?16:9")
            .replace("reset?36:0", "reset?9:0"))
    # Retain the forward and reverse sweep and the last collision / slip pair.
    core = core.replace("pass<6;pass++){", "pass<6;pass++){if(pass===2)pass=4;")
    silk = (core + part(9385, 9442).replace("if(pose){", "if(false){")
            + part(6995, 7117) + part(7147, 7150) + part(7166, 7183)
            + part(7236, 7377) + part(7452, 7692) + " let ready=false;const finishGrid415=finishSilk415(rest,joints);\n"
            + part(8072, 8127) + part(9178, 9254).replace("  routed162=false;", """
  const begin=performance.now();routed162=false;""").replace("  solveFabric({", """
  const posed=performance.now();
  solveFabric({""") + """
  const solved=performance.now();
  surface154();
  turn163(draw154,.65);
  // Feed the material shortening on a bent arm into the free drape.
  for(let f=0;f<2;f++)for(let r=1;r<40;r++)for(let c=1;c<W;c++){
   const i=r*W+c,s=smooth26(10,39,c)*smooth26(3,16,r);
   draw154[f][i].lerp(raw154[f][i],.49*s);
  }
  finishGrid415(draw154);
  const surface=performance.now();
  normals172();
  for(let f=0;f<2;f++)write391(panels[f],draw154[f],dirs172[f],thickness172[f],u,air,wind);
  measures[2]=posed-begin;measures[3]=solved-posed;
  measures[4]=surface-solved;measures[5]=performance.now()-surface;
 }
 const stats335={surfaces392:0};
 return advance;
}
""")
    # Reuse the original Wasm envelope raster without the separate ray tree.
    raster = (part(14373,14380) + part(14381,14385) + part(14405,14432) + " };})();\n")
    raster = raster.replace("m.boneTransform!==THREE.SkinnedMesh.prototype.boneTransform", "false")
    # Keep the skin indices and weights in disjoint storage from the lining.
    raster=raster.replace("const mat=65*mb", "const mat=(lining?90:65)*mb").replace(
        "   new Float32Array(bytes,pos", "   if(lining||!this.resident){new Float32Array(bytes,pos").replace(
        "   const field=new Float32Array(bytes,64*mb", "   if(!lining)this.resident=true}\n   const field=new Float32Array(bytes,64*mb")
    binary=release.BASE/"kernels415/contact415.wasm"
    release.require(release.digest(binary)=="381226b085a93c0babb491699a143cce61348e90a3fe6b0a97ba39dc5b71bb5a", "Build kernels415.py first")
    old=part(1337,1392)
    kernel=old[:old.index("atob('")+6]+base64.b64encode(binary.read_bytes()).decode()+old[old.index("'),c=>"):]
    waist = (core + raster + kernel + part(1430, 1436) + part(1556, 1621)
             + part(1699, 1767) + " const skin415=frames415(nodes,pieces);\n"
             + part(1768, 1770) + "  let a415=performance.now();skin415();measures[5]+=performance.now()-a415;a415=performance.now();\n" + part(1806, 1846) + """
  measures[6]+=performance.now()-a415;
  for(const q of nodes)q.shift.subVectors(q.x,q.end).applyMatrix3(q.frame.inv);
  for(const {map,p,t,frame} of pieces){
""" + part(1866, 1874).replace(".applyMatrix3(frame.inv)", "") +
             " return solve413;\n}\n" + part(2211, 2228).replace(
                 "   if(closed)solvers.push(skirtMaterial(group,length,width,closed,true,pair));", ""
             ).replace("width,closed,false,pair", "width,closed,closed,pair"))
    # The pressure path handles the current sleeves after joining them.
    silk = (silk.replace("reset?84:0", "reset?21:0")
            .replace("returnEdge();bend152();arc153(pass);","returnEdge();if(pass%2) bend152();arc153(pass);")
            .replace("for(let pass=0;pass<5;pass++){", "for(let pass=0;pass<3;pass++){")
            .replace("if(pass!==4)actual", "if(pass!==2)actual").replace("if(pass===4)continue;", "if(pass===2)continue;")
            .replace("if(pass===3||pass===5)", "if(pass===5)")
            .replace("for(let pass=0;pass<9;pass++)", "for(let pass=0;pass<4;pass++)"))
    waist = waist.replace("arm?16:9","arm?16:12")
    replace(40,40," if(face415(v,a,ids)){n.needsUpdate=true;return}\n"+part(40,40))
    replace(1, 1, part(1, 1) + file("lane415.js").replace("BINARY415",base64.b64encode(grid.read_bytes()).decode()) + "\nconst workerSource415=" +
            json.dumps(dict(silk=silk, waist=waist)) + """;
const pool415=new Map();
for(const key of ['Left','Right','waist']){
 const url=URL.createObjectURL(new Blob([workerSource415[key]??workerSource415.silk],{type:'text/javascript'}));
 pool415.set(key,new Worker(url));pool415.get(key).onerror=e=>console.error(e.message,e.lineno);
 URL.revokeObjectURL(url);
}
""")
    # Keep the 414 bend and fold equations in an isolated worker.
    body = release.BASE/"kernels415/body415.wasm"
    release.require(release.digest(body)=="e6185f4bc505f831f8cf043f9481ccab64bca1d6102b359ef34d76de9b436404", "Body kernel drift")
    original=part(14254,14254)
    replace(14254,14254,original[:original.index("atob('")+6]+base64.b64encode(body.read_bytes()).decode()+
            original[original.index("'),"):])

    replace(14272, 14272, """
 const owner415=new Worker(url);
 URL.revokeObjectURL(url);
 Atomics.store(flag,0,2);
 owner415.postMessage({module,memory,flag});
""")
    replace(14362,14362,part(14362,14362).replace("!==0", "===1"))
    replace(14359, 14359, """
  if(Atomics.load(flag,0)===2)flag[1]=serialBody.body103(3<<20,(2<<20)+8);
  else{
   Atomics.store(flag,0,1);
   Atomics.notify(flag,0);
  }
""")
    # Release the draped cuts before the independent hair and gear operations.
    replace(10073,10073,"  else if(!view.drawn105)state.swing85?.draw();\n")
    replace(10025,10025,"")
    replace(10030,10032,"""
  state.tailor.step(elapsed);
  state.tailor.start415(elapsed);
  state.swing85.advance(elapsed);
 }else state.tailor.step(elapsed);
 window.phase105("pose");
""")
    replace(12237,12237,"    p.needsUpdate=true;if(!q.binding)normals94(q.geo);\n")
    replace(10049,10049,"   if(mesh.userData && state.tailor.launched415?.has(mesh)||state.tailor.dress(mesh))continue;\n")
    replace(12132,12132,part(12132,12132).replace('pass<18','pass<2'))
    replace(12165,12170,"""
  let lane;
  const cover=meshes.find(m=>m.visible&&m.name.includes('Shoulder')&&m.geometry.attributes.position.count===(side===1?2140:2137));
  cleanup.push(()=>lane?.close());
  sleeveFinishes.push(dt=>{
   if(!silk[0].mesh.visible){lane?.close();lane=null;return}
   for(const q of silk){panels.get(q.mesh)();launched415.add(q.mesh)}
""")
    replace(12188,12197,"""
   if(!lane?.valid()){lane?.close();lane=null}
   lane??=lane415(key,view,silk.map(q=>({...q,m:q.mesh})),cover);
   const commit=lane.submit(dt);
   return ()=>{
    commit();
""")
    replace(12203,12204,"")
    replace(12241,12258,"""
 const launched415=new Set();
 let sleeves,lower;
 return {chains,launched415,start415(dt){
  launched415.clear();
  lower=press56.start415(dt);
  sleeves=sleeveFinishes.map(start=>start(dt)).filter(Boolean);
 },finish(dt){
  if(!press56){finalBand86?.(dt);return}
  finalBand86?.(dt);
  window.phase105('pack415');
  view.fabric26.swing85.draw();view.drawn105=true;
  window.phase105('ornaments415');
  for(const join of sleeves)join();
  view.join103?.();
  window.phase105('sleeves415');
  lower();
  window.phase105('skirt415');
 },step(dt){for(const update of updates)update(dt)},
""")
    # Bindings use the refined axial draw. The original binding only carries indices.
    replace(12199,12199,"    normals94(q.geo);q.idleLip(axis);\n")
    # Project the moving shoulder cover once for both rails and all contacts.
    replace(11395,11395,"""   const height415=rain?chest415(cloth,frame,projected95,project95):null;
   parallel102=null;
""")
    replace(11417,11417,"   const packed99=rain;\n")
    replace(11436,11436,"     if(rain)return height415(v);\n"+part(11436,11436))
    replace(11447,11447,part(11447,11447)+"     const raw415=rain?c.clone():null;\n")
    replace(11481,11481,"     return {c,n,blend,ring,raw415};\n")
    replace(11483,11483,"""
    if(rain){
     const pose=new Float32Array(3*profile.length),previous=previous75.get(m);
     const width=pad?9:7,center=(width-1)/2;
     // Fit thickness and pitch at both edges and the middle. Use a single
     // skin frame per station for the residual, independent of strip width.
     for(let j=0;j<profile.length;j++){
      const row=profile[j],{c,n,ring,blend}=row;
      row.rails=[{active:false}];
      if(!blend)continue;
      const relief=pad?.003*(1-S(0,4,j))+.003*S(19,24,j):
       .005*S(35,38,j)*(1-S(39,42,j))+.0015*S(6,9,j)*(1-S(11,15,j));
      const gap=(leather?.013:pad?.009:.0056+(.002+.003*reach)*S(11,15,j)*(1-S(20,24,j)))+relief;
      const lift=v=>{
       const h=height415(v);
       const r=Math.sqrt(Math.max(0,v.y-1.25)**2+v.z*v.z);
       return h&&Math.abs(h-r)<.079?h-r+gap:0;
      };
      const left=lift(ring[0].v),right=lift(ring[width-1].v);
      const slope=Math.max(-.012,Math.min(.012,.5*(right-left)));
      row.lift=blend*Math.max(lift(c),left+slope,right-slope);
      row.slope=blend*slope;
     }
     for(let j=0;j<profile.length;j++){
      const r=profile[j];
      if(!r.blend)continue;
      const a=profile[j-1],b=profile[j+1];
      const smoothed=k=>.5*r[k]+.25*((a?.[k]??r[k])+(b?.[k]??r[k]));
      r.c.addScaledVector(r.n,smoothed('lift'));
      if(previous){
       tmp.fromArray(previous,j*3);
       r.c.sub(tmp).clampLength(0,.24*dt).add(tmp);
      }
      r.c.toArray(pose,j*3);
      r.pitch=smoothed('slope')/center;
      for(const {v} of r.ring)v.copy(r.c);
     }
     const complete97=()=>{
      if(!pad)view.cloth86.fit(p.getX(0),profile,p,frame);
      const dir=new T.Matrix3();
      for(let j=0;j<profile.length;j++){
       const {ring,c,raw415,n,blend,pitch}=profile[j];
       if(!blend)continue;
       const load=view.cloth86.rail(p.getX(0),j,pad);
       load.addScaledVector(n,-load.dot(n));
       if(!prepare375(m,ring[center].i,skin))throw Error('Singular strap station');
       dir.setFromMatrix4(skin);
       tmp.subVectors(c,raw415).add(load).applyMatrix3(dir);
       up.copy(n).applyMatrix3(dir).multiplyScalar(pitch);
       for(let k=0;k<ring.length;k++){
        const i=ring[k].i,d=k%width-center;
        dst.setXYZ(i,p.getX(i)+tmp.x+up.x*d,p.getY(i)+tmp.y+up.y*d,p.getZ(i)+tmp.z+up.z*d);
       }
      }
""" + part(11656,11656) + part(11674,11720) + "     continue;\n    }\n" + part(11483,11483))
    # Ornament springs and both pivots still use the ordinary step.
    replace(9938,9938,"      p.needsUpdate=true;normals94(g);\n")
    replace(13392,13392,"""
 let lane,active=[];
 cleanup.push(()=>lane?.close());
 press337.start415=dt=>{
  // The separate ornament solver owns moving hard fittings and their links.
  const next=targets.filter(({m,geo})=>m.visible&&m.geometry===geo&&(
   ['Red skirt','Over skirt','Apron'].includes(m.userData.studyPart)||
   /^(Hem_piping|Embroidered_crest|Pennant|Prayer_slip|Waist_sling)/.test(m.name)));
  if(!lane?.valid()||next.length!==active.length||next.some((t,j)=>t!==active[j])){
   lane?.close();active=next;
   lane=active.length?lane415('waist',view,active):null;
  }
  if(!lane)return ()=>{};
  for(const t of active){
   t.geo.attributes.position.array.set(t.source.attributes.position.array);
   t.dirty=true;
  }
  const join=lane.submit(dt);
  return ()=>{
   join();
   pressure337(null,true,null,null,()=>true);
  };
 };
 return press337;
""")
    replace(13314,13314,part(13314,13314).replace("panel?", "(panel||m.userData.studyPart==='Apron')?").replace(":.087+ease",":.014+ease"))
    replace(13315,13315,part(13315,13315).replace("pennant?.105:compliance","pennant?.018:compliance"))
    replace(13268,13268,"  let near415=false;\n"+part(13268,13268))
    replace(13278,13278, "     near415=true;\n"+part(13278,13278))
    replace(13285,13285,"""  if(!near415){skirts(true);return}
  const matrices=new Map();
""")
    replace(13297,13297,"""   const sparse415=p.count===570||p.count===1458;
   const step415=sparse415?3:1;
   if(!sparse415&&!/^(Pennant|Prayer_slip|Waist_sling)/.test(m.name))continue;
   for(let i=0;i<(sparse415?p.count/2:p.count);i+=step415){
""")
    replace(13330,13331,"""    for(let j=0;j<step415;j++)for(let k=i+j;k<p.count;k+=sparse415?p.count/2:p.count){
     v.fromBufferAttribute(p,k).add(shift);
     p.setXYZ(k,v.x,v.y,v.z);
    }
""")
    replace(13273,13273,part(13273,13273).replace("i++","i+=3"))
    replace(13277,13277,part(13277,13277).replace("x>.30","x>.265"))
    replace(10037,10037,part(10037,10037)+"""
   if(shaped&&role==='amemori_sumiha'&&asset.outfit.get('hat')!=='alternate'){
    hair415(p,rest,weights,state.swing85.hairNodes);continue;
   }
""")
    replace(9567,9567,part(9567,9567).replace("clothStep174(dt,reset?36:0)", "dt>0&&!reset?{steps:2,h:dt/2}:clothStep174(dt,reset?36:0)"))
    # Scope the candidate to an isolated room and keep its title unambiguous.
    return "".join(staged).replace("?'Release 326':'rain82silk92'", "?'415 · 即時試作':'rain82silk92'")


def inputs():
    manifest, _ = stage414.inputs()
    src = (stage414.ROOM / "studio.js").read_bytes()
    writes = {"studio.js": transform(src.decode()).encode(),
              "verify.cjs": release.replace_once((stage414.ROOM / "verify.cjs").read_bytes(),
                                                ":19224/", f":{PORT}/")}
    for name, data in writes.items():
        manifest["inputs"][name] = release.sha256(data).hexdigest()
    return manifest, writes


def check(folder=ROOM, live=False):
    manifest, _ = inputs()
    release.require(json.loads((folder/"stage.json").read_bytes()) == dict(port=PORT), "415 port")
    release.amemori_room.verify(folder, live, manifest, URL, release.ENTRY)
    print("Verified 415", manifest["inputs"]["studio.js"], URL, flush=True)


def build(folder):
    manifest, writes = inputs()
    for name in manifest["inputs"]:
        if name not in writes:
            shutil.copyfile(stage414.ROOM/name, folder/name)
    for name, data in writes.items():
        (folder/name).write_bytes(data)
    (folder/"stage.json").write_text(json.dumps(dict(port=PORT)), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    args = parser.add_mutually_exclusive_group()
    args.add_argument("--stage", action="store_true")
    args.add_argument("--serve", action="store_true")
    options = parser.parse_args()
    if options.stage:
        release.amemori_room.stage(ROOM, build, check)
    check(live=not (options.stage or options.serve))
    if options.serve:
        release.amemori_room.serve(ROOM, inputs()[0], release.ENTRY)
