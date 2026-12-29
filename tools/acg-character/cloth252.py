"""Release transverse reaction at the end of the actual sewn support."""
from cloth242 import room as base,ROOT,digest,wasm97,publish
from cloth199 import embed_kernel
from free246 import trial,change
from tempfile import TemporaryDirectory
from pathlib import Path
import sys
room=ROOT/'rain82cloth252'


def material(folder):
    if digest(base/'studio.js')!='673f9feb87b56f3ee0b5bcd05fae3c1a79abfe9cb766c8023eb8ddfdfa57fed0':
        raise ValueError('242 drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    kernel=(base/'weave.c').read_text()
    assert 'const startRow=7,R=(40-startRow)/3;' in code
    assert 'const rearStation=4,rearRow=startRow+3*rearStation;' in code
    marker='  p[i]=add(p[i],scale(v,1./(1+(h-l)/W)));'
    kernel=change(kernel,'void tension(void){','void tension(void){\n V centre[H]={{0}};')
    kernel=change(kernel,'   tmp[start+c]=v;',"""   tmp[start+c]=v;
   centre[r]=add(centre[r],scale(v,(c==0||c==W-1)?.5:1));""")
    kernel=change(kernel,marker,"""  // Only sewn rows can transfer net weft tension to an external support.
  // Release the reaction along the compliant shoulder attachment.
  const int rear=7+3*4;
  double t=clamp((i/W-7)/(double)(rear-7),0,1);
  if(t>0){
   V drift={0};
   for(int j=l;j<=h;j+=W)drift=add(drift,centre[j/W]);
   v=sub(v,scale(drift,t*t*(3-2*t)/(W-1)));
  }
"""+marker)
    return embed_kernel(base,folder,code,kernel,strip_debug=True)


def stage():
    room.mkdir(exist_ok=True)
    publish(base,room,material(room),19042,19052)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--stage' in sys.argv:stage()
    else:
        with TemporaryDirectory(dir=base) as tmp:
            trial(material(Path(tmp)),'release252')
