"""Transport the opening span across moving local warp tangents without changing the cut."""
from cloth252 import room as base,ROOT,digest,publish,wasm97,change
from finish255 import material as wall
from cloth253 import hold
import sys,shutil
room=ROOT/'rain82cloth258'


def material(code):
    code=wall(code)
    marker=' const widthAxis=new V(),targetSpan=new V();'
    code=change(code,marker,marker+"""
 const axis258=new V(),warp258=new V();
 const frame258=Array.from({length:C+1},()=>({warp:new V(),span:new V()}));
 function transport258(frame,warp,span,r258){
  if(r258===1||!frame.warp.lengthSq()){
   frame.span.copy(span);
  }else{
   // Minimal rotation from the preceding material tangent, without
   // inheriting a twist from the transverse compression of a fold.
   const dot=frame.warp.dot(warp);
   if(dot>-.999999){
    axis258.addVectors(frame.warp,warp);
    frame.span.addScaledVector(axis258,-frame.span.dot(warp)/(1+dot));
   }
  }
  frame.span.addScaledVector(warp,-frame.span.dot(warp));
  if(frame.span.lengthSq()<1e-12){frame.warp.setScalar(0);return;}
  frame.span.normalize();
  frame.warp.copy(warp);
  span.lerp(frame.span,smooth26(0,4,r258)).normalize();
 }
""")
    marker='   targetSpan.copy(widthAxis).multiplyScalar(span);'
    return change(code,marker,"""
   warp258.setScalar(0);
   for(const panel of sheets)warp258.add(panel[r+1][c].x).sub(panel[r-1][c].x);
   if(r===1)frame258[c].warp.setScalar(0);
   if(warp258.lengthSq()>1e-12)
    transport258(frame258[c],warp258.normalize(),widthAxis,r);
"""+marker)


def stage():
    assert digest(base/'studio.js')=='8aabf114eb7039d7d17b99dbcac86e2cccdf26fe4861cf2efd3c2dd6952e468a'
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19052,19058)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    else:stage()
