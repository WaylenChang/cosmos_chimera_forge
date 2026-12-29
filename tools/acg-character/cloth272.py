"""Distribute boundary bending along the doubled warp without changing pitch."""
from cloth271 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
import sys,shutil
room=ROOT/'rain82cloth272'


def material(code):
    code=change(code,'paired=false,tension=false){','paired=false,tension=false,binding=false){')
    code=change(code,'  let stressed=false;',"""  let stressed=false;
  // The hinge angle at the moving point is fixed by its two neighbours.
  // Its rotation changes the two adjacent hinge energies instead.
  function hinge(j){
   if(j<w||j>=n-w)return 0;
   return 1-a.subVectors(p[j],p[j-w]).normalize().dot(b.subVectors(p[j+w],p[j]).normalize());
  }""")
    code=change(code,'   if(!paired&&!sharp(i))continue;',"""   if(binding&&i%w!==w-1)continue;
   if(!paired&&!sharp(i))continue;""")
    code=change(code,'if(paired&&!stressed&&!tension)continue;', 'if(paired&&!stressed&&!tension&&!binding)continue;')
    code=change(code,'   const local0=l0*l0+r0*r0;',"""   const local0=l0*l0+r0*r0;
   let cap=0,bend=0;
   if(binding){
    const prev=hinge(i-w),next=hinge(i+w);
    cap=Math.max(prev,next);bend=prev+next;
    if(cap<.015)continue;
    cost+=12*bend;
   }""")
    code=change(code,'    const delta=local-initial;',"""    if(binding){
     const prev=hinge(i-w),after=hinge(i+w);
     if(Math.max(prev,after)>cap||prev+after>=bend||Math.abs(l0+dw)>Math.abs(l0))continue;
     next+=12*(prev+after);
    }
    const delta=local-initial;""")
    return change(code,'  if(resolve196(true))copy185(draw154,saved206);\n }\n function settle210()',"""  if(resolve196(true))copy185(draw154,saved206);
  copy185(saved206,draw154);
  for(let f=0;f<2;f++)fold212(draw154[f],rest[f],dirs172[f],thickness172[f],inward171[f],6,true,false,true);
  if(resolve196(true))copy185(draw154,saved206);
 }
 function settle210()""")
def stage():
    assert digest(base/'studio.js')=='a186016021bb680a5ed09499232934df33cf1814a1c5cb717d2363cc291cfd67'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19071,19072)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
