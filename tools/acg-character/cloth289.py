"""Apply common material-space weft constraints to the layered waist panels."""
from cloth288 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import shutil,sys
room=ROOT/'rain82cloth289'
here=Path(__file__).parent


def material(code):
    code=change(code,'  surfaces.push({...item,n,move,world,length,gap});','''  const pattern=vectors(n),lining=vectors(n),guide=vectors(n),innerCut=vectors(n);
  if(!tube)for(let i=0;i<n;i++){
   pattern[i].fromBufferAttribute(cut,i);
   innerCut[i].fromBufferAttribute(cut,i+n);
  }
  surfaces.push({...item,n,move,world,length,gap,pattern,lining,guide,innerCut});''')
    marker=' const finishTrim=stitchTrim(surfaces,trim);'
    code=change(code,marker,(here/'weft289.js').read_text()+(here/'lining289.js').read_text()+marker)
    a=code.index('   for(let i=0;i<n;i++){\n    const pt=world[i].fromBufferAttribute(p,i).applyMatrix4(refs[i].f);')
    b=code.index('   t.dirty=true;p.needsUpdate=true;normals94(t.geo);',a)
    return code[:a]+"""   const {pattern,guide,lining,innerCut}=surface;
   for(let i=0;i<n;i++){
    const pt=world[i].fromBufferAttribute(p,i).applyMatrix4(refs[i].f);
    move[i].copy(pt);
    const inner=lining[i].fromBufferAttribute(p,i+n).applyMatrix4(refs[i+n].f);
    guide[i].subVectors(inner,pt).normalize();
    if(i>=width){
     const prev=world[i-width];
     line.subVectors(pt,prev).setLength(length[i]);
     pt.addVectors(prev,line);
    }
   }
   weft289(world,pattern,width,24);
   for(let i=0;i<n;i++)lining[i].copy(world[i]).addScaledVector(guide[i],gap[i]);
   lining289(world,lining,guide,innerCut,width,gap);
   for(let i=0;i<n;i++){
    shift(p,i,refs[i],delta.subVectors(world[i],move[i]));
    temp.fromBufferAttribute(p,i+n).applyMatrix4(refs[i+n].f);
    shift(p,i+n,refs[i+n],delta.subVectors(lining[i],temp));
   }
"""+code[b:]


def stage():
    assert digest(base/'studio.js')=='ebbf5ee33ea06fa3b3c890f12aa326afa99685c1e8944051310eaacd2f79d6ef'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19088,19089)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
