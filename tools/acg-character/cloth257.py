"""Transport the opening span across moving local warp tangents without changing the cut."""
from cloth252 import room as base,ROOT,digest,publish,wasm97,change
from finish255 import material as wall
from cloth253 import hold
import sys,shutil
room=ROOT/'rain82cloth257'


def material(code):
    code=wall(code)
    marker=' const widthAxis=new V(),targetSpan=new V();'
    code=change(code,marker,marker+"""
 const tangent257=new V(),width257=new V(),weft257=new V();
 const opening257=Array.from({length:C+1},()=>new V());
""")
    marker='   targetSpan.copy(widthAxis).multiplyScalar(span);'
    return change(code,marker,"""   // Transport the opening normal across the moving material frame.
   // The previous section fixes the hemisphere at a near-flat fold.
   const guide=opening257[c];
   if(r===1)guide.copy(widthAxis);
   tangent257.setScalar(0);weft257.setScalar(0);
   for(const panel of sheets){
    tangent257.add(panel[r+1][c].x).sub(panel[r-1][c].x);
    weft257.add(panel[r][Math.min(C,c+1)].x).sub(panel[r][c-1].x);
   }
   tangent257.normalize();weft257.normalize();
   width257.crossVectors(tangent257,weft257);
   const freedom=smooth26(.15,.65,width257.length());
   if(width257.dot(guide)<0)width257.negate();
   guide.lerp(width257.normalize(),.45*freedom).normalize();
   widthAxis.lerp(guide,smooth26(0,4,r)).normalize();
"""+marker)


def stage():
    assert digest(base/'studio.js')=='8aabf114eb7039d7d17b99dbcac86e2cccdf26fe4861cf2efd3c2dd6952e468a'
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19052,19057)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    else:stage()
