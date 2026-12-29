"""Limit tensile strain across several yarns without resisting free folds."""
from cloth299 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth300'


def material(code):
    marker='   for(let pass=0;pass<passes;pass++){\n    const start=closed?pass*37%count:0;'
    return change(code,marker,'''   // A folded path can shorten its chord but cannot stretch past
   // the sum of its rest lengths. Propagate tension across seams too.
   const sums=new Float64Array(count*2+1);
   for(let i=0;i<2*count;i++)sums[i+1]=sums[i]+len[(i+1)%count];
   for(const stride of [16,8,4,2]){
    if(stride>=count)continue;
    const stop=closed?count:count-stride;
    for(let pass=0;pass<4;pass++){
     for(let i=0;i<count;i++){
      axis[i].subVectors(pos[i],prev[i]).normalize();
      shift[i].setScalar(0);
     }
     for(let i=0;i<stop;i++){
      const j=(i+stride)%count,limit=sums[i+stride]-sums[i];
      const length=d.subVectors(pos[j],pos[i]).length();
      if(length<=limit||length<1e-9)continue;
      d.multiplyScalar(1/length);
      const a=left[0].copy(d).addScaledVector(axis[i],-axis[i].dot(d));
      const b=right[0].copy(d).addScaledVector(axis[j],-axis[j].dot(d));
      const step=.42*(length-limit)/(.15+a.lengthSq()+b.lengthSq());
      shift[i].addScaledVector(a,step);
      shift[j].addScaledVector(b,-step);
     }
     for(let i=0;i<count;i++){
      if(shift[i].lengthSq()<1e-20)continue;
      shift[i].clampLength(0,.2*pitch[i]);
      pos[i].sub(prev[i]).add(shift[i]).setLength(pitch[i]).add(prev[i]);
     }
    }
   }
'''+marker)


def stage():
    assert digest(base/'studio.js')=='5a6111b2b2462c6a482796b86449cd09989d1cffc9b5e5f858ae3bd768d4fd78'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19099,19100)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
