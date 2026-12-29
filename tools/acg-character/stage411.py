"""One isolated GPU player using the original fitting room and 405 dynamics."""
import argparse
import json
import subprocess
from pathlib import Path

from perf407 import CONTROL, preflight
import amemori_release326 as release

HERE = Path(__file__).resolve().parent
ROOM = release.BASE/'perf411'
PORT = 19221
PARENT = release.BASE/'perf405'
URL = f'http://127.0.0.1:{PORT}'


def source():
    def text(name):
        return (HERE/name).read_text(encoding='utf8')
    js = (PARENT/'studio.js').read_bytes().decode()
    def change(old,new):
        nonlocal js
        release.require(js.count(old)==1, '405 hook drift '+old[:70])
        js=js.replace(old,new)
    change("return {chains,finish(dt){"+chr(10)+"  const pending=[];", """return {chains,finish(dt){
  // Body corrections must land before reading the mounted collision mesh.
  const gpu=view.gpu411=role==='amemori_sumiha'&&view.defer96&&views.length===1?window.study411:null;
  if(gpu){view.join103?.();gpu.begin(view)}
  const pending=[];""")
    change("if(finalBand86)finalBand86(dt,pressure,join);else{if(join)join();pressure?.()}",
           """if(finalBand86)finalBand86(dt,pressure,join);else{if(join)join();pressure?.()}
  if(gpu){gpu.finish();view.gpu411=null}""")
    change('  const join=advance.parallel335&&!capture',"""  const gpu409=view.gpu411;
  function fine409(){
   // Route the material around both moving arm segments before local projections.
   slip201=0;barrier185=0;wrap161();routed162=true;
   // Condition long yarns before the local edge stencil.
   weave(false,true);paths();
   normals172();
   const pair=rest.map((pattern,f)=>({
    n:N,width:W,pattern,innerCut:inner409[f],world:draw154[f],
    guide:dirs172[f],gap:thickness172[f]
   }));
   const done=gpu409.submit(side,pair);
   return ()=>{
    const accepted=done();
    // Both stitched ends are shared material stations, including the tip.
    for(const row of [0,40])for(let i=W*row;i<W*(row+1);i++){
     draw154[0][i].lerp(draw154[1][i],.5);
     draw154[1][i].copy(draw154[0][i]);
    }
    function stretched(){
     const measure=strain201(0);
     if(Math.max(...measure.peak)>.010)return true;
     for(let f=0;f<2;f++)for(let c=0;c<W;c++){
      let delta=0;
      for(let i=W+c;i<N;i+=W){
       delta+=draw154[f][i].distanceTo(draw154[f][i-W])-rest[f][i].distanceTo(rest[f][i-W]);
      }
      if(Math.abs(delta)>.010)return true;
     }
     return false;
    }
    if(accepted)support172();
    // Reject a visible long-range strain even when every local edge is close.
    const strained=accepted&&stretched();
    if(strained)gpu409.stats.strainRetry++;
    if(!accepted||strained||resolve196()||resolve196(true)||stretched()){
     gpu409.stats.armRetry++;
     routed162=false;surface154();
     const retry=submit335();
     return retry&&retry();
    }
    valid215=false;
    return true;
   };
  }
  const join=gpu409?.sleeve?fine409():advance.parallel335&&!capture""")
    change(" const fixed=[],free=[],links=[];"+chr(10)+" const index=(r,c)=>(startRow+3*r)*W+4*c;",
           """ const inner409=silk.map(q=>Array.from({length:N},(_,i)=>new V().fromBufferAttribute(q.source.attributes.position,i+N)));
 const fixed=[],free=[],links=[];
 const index=(r,c)=>(startRow+3*r)*W+4*c;""")
    change('  let active=panels,clear374=false;',"""  let gpuAccepted=false;
  if(view.gpu411?.skirt){
   const done=view.gpu411.submit('skirt',panels);
   if(rays){rays();rays=null}
   const stable=done();
   // Retain the exact moving thigh test. A loaded ring gets the complete
   // original retry from its own unmodified pre-projection coordinates.
   gpuAccepted=stable&&!panels.some(s=>thigh.intersects(s))&&batch339(panels)&&!panels.some(s=>thigh.intersects(s));
   if(!gpuAccepted)view.gpu411.stats.legRetry++;
  }
  if(!gpuAccepted){
  let active=panels,clear374=false;""")
    change('  phase368("recover");',"""  }else{
   for(const s of panels)commit374(s);
  }
  phase368("recover");""")
    change('  spread321(panels);',"""  spread321(panels);
  if(view.gpu411?.skirt){
   const stats=view.gpu411.stats;
   for(const s of panels)if(thigh.intersects(s))stats.finalContactPanels=(stats.finalContactPanels||0)+1;
  }""")
    change("?'Release 326':'rain82silk92'", "?'GPU 試作 '+(window.study411?.stats.mode||405):'rain82silk92'")
    shaders=','.join(json.dumps(text(s)) for s in ('contact408.wgsl','body408.wgsl','cloth409.wgsl'))
    worker=text('worker408.js')+'\ngpuWorker408('+shaders+');'
    js+='\n'+text('gpu408.js')+"""
;(()=>{
 const mode=Number(new URLSearchParams(location.search).get('study')||411);
 if(![405,408,409,410,411].includes(mode))throw Error('Invalid GPU study');
 if(mode!==405)window.study411=create408("""+json.dumps(worker)+""",mode);
})();
"""
    return js.encode()


def stage():
    release.verify()
    preflight(405)
    script=source()
    verify=release.replace_once((PARENT/'verify.cjs').read_bytes(),':19215/',f':{PORT}/')
    if not ROOM.exists():
        ROOM.mkdir()
        release.build(ROOM)
        release.verify(ROOM)
        (ROOM/'studio.js').write_bytes((PARENT/'studio.js').read_bytes())
        release.require(release.digest(ROOM/'studio.js')==json.loads((PARENT/CONTROL[405]/'served.json').read_bytes())['studio.js'],'405 copy')
        (ROOM/'verify.cjs').write_bytes(verify)
        (ROOM/'stage.json').write_text(json.dumps(dict(port=PORT)))
    # Keep every tested script addressable by its content hash.
    archive=ROOM/'players'
    archive.mkdir(exist_ok=True)
    current=ROOM/'studio.js'
    for data in (current.read_bytes(),script):
        target=archive/(release.sha256(data).hexdigest()+'.js')
        if not target.exists():
            target.write_bytes(data)
        release.require(target.read_bytes()==data,'Player archive drift')
    subprocess.run(['node','--check',target],check=True)
    if current.read_bytes()!=script:
        temp=ROOM/'studio.next'
        temp.write_bytes(script)
        temp.replace(current)
    check(False)


def check(live=True):
    manifest=release.MANIFEST['inputs'].copy()
    manifest['studio.js']=release.sha256(source()).hexdigest()
    verify=release.replace_once((release.DEST/'verify.cjs').read_bytes(),':19136/',f':{PORT}/')
    manifest['verify.cjs']=release.sha256(verify).hexdigest()
    release.amemori_room.verify(ROOM,live,{'inputs':manifest,'generated':{}},URL,release.ENTRY)
    print('Verified GPU player',manifest['studio.js'],URL,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--serve',action='store_true')
    parser.add_argument('--stage',action='store_true')
    args=parser.parse_args()
    if args.stage:
        stage()
    elif args.serve:
        check(False)
        release.amemori_room.serve(ROOM,release.MANIFEST,release.ENTRY)
    else:
        check()
