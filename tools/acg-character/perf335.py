"""Overlap the first current-pose sleeve refinement with its independent peer."""
import perf329
import perf333
from perf329 import here,release

room=release.BASE/'perf335'
port=19145


def compile_cloth():
    return perf333.compile_cloth(room)


def worker_source(src):
    def section(a,b):
        start=src.index(a)
        return src[start:src.index(b,start)]
    body=section('function armContact196(','// Restore grain length')
    body+=section('function weave158','function sleeveMaterial(')
    body+=section(' const du171=', ' const fixed=[],free=[],links=[];')
    body+=section('function loft156(', '// Resolve residual webbing')
    body+=''' const contact196=armContact196(THREE,config.tri,config.indices,
        (i,v)=>v.fromArray(data.points,index(i)),side);
'''
    body+=section(' const bins172=', ' function bridge(x,f,i)')
    body+=section(' let ready=false; const ', ' const bend164=')
    body+=section(' const hinge163=', ' function trace163(')
    current=section('trace163("surface");','  if(capture){')
    worker=(here/'worker335.js').read_text()
    return worker.replace('// SOLVER335',body).replace('// CURRENT335',current)


def transform(source,binary,base=perf333):
    src=base.transform(source,binary)
    worker=worker_source(src)
    def change(a,b):
        nonlocal src
        release.require(src.count(a)==1,a)
        src=src.replace(a,b)
    start=src.index('  trace163("particles",raw154);')
    end=src.index('  if(capture){',start)
    tail=src.index(' return advance;',end)
    # The outer physics remains local. Only the fine, current-input solve is
    # delegated. Commit before chest projection and skirt pressure sampling.
    src=(src[:start]+'''
  const join=advance.parallel335&&!capture&&!window.trace163&&!window.baseline329&&
   view.defer96&&window.crossOriginIsolated&&typeof Worker==='function'?submit335():null;
  function commit(){
   if(!join||!join()){
'''+src[start:end]+'''   }
'''+src[end:tail]+'''  if(join)return commit;
  commit();
 }
'''+src[tail:])
    change(' return advance;\n}\nfunction sleevePanels', (here/'dispatch335.js').read_text()+' return advance;\n}\nfunction sleevePanels')
    # Stats and closure setup must precede the return, after function declarations.
    change('  const torso73=support73(view,"arm",side);','''  const parallel335=sleeveFinishes.length===0;
  cleanup.push(()=>solve?.dispose335());
  const torso73=support73(view,"arm",side);''')
    change('if(!silk[0].mesh.visible){solve=null;return}', 'if(!silk[0].mesh.visible){solve?.dispose335();solve=null;return}')
    change('   solve(dt);\n   for(const q of silk){','''   solve.parallel335=parallel335;
   const commit=solve(dt);
   function finish335(){
    if(commit)commit();
    for(const q of silk){''')
    change('    q.geo.attributes.position.needsUpdate=true;\n   }\n\n  });','''    q.geo.attributes.position.needsUpdate=true;
    }
   }
   if(commit)return finish335;
   finish335();
  });''')
    change('  for(const f of sleeveFinishes)f(dt);','''  let pending335;
  for(const f of sleeveFinishes){
   const commit=f(dt);
   if(commit)pending335=commit;
  }
  if(pending335)pending335();''')
    return src.replace('function sleeveMaterial(', (here/'buffers335.js').read_text()+worker+'\nfunction sleeveMaterial(')


if __name__=='__main__':
    perf329.build(room,port,transform,compile_cloth)
