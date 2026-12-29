"""Transport the opening span across moving local warp tangents without changing the cut."""
from cloth252 import room as base,ROOT,digest,publish,wasm97,change
from finish255 import material as wall
from cloth253 import hold
import sys,shutil
room=ROOT/'rain82cloth256'


def material(code):
    code=wall(code)
    marker=' const widthAxis=new V(),targetSpan=new V();'
    code=change(code,marker,marker+'\n const tangent256=new V(),width256=new V();')
    marker='   targetSpan.copy(widthAxis).multiplyScalar(span);'
    return change(code,marker,"""   // Remove the tangential component of the support span gradually as
   // the opening leaves the arm. Both sides receive opposite impulses.
   tangent256.setScalar(0);
   for(const panel of sheets)tangent256.add(panel[r+1][c].x).sub(panel[r-1][c].x);
   tangent256.normalize();
   width256.copy(widthAxis).addScaledVector(tangent256,-tangent256.dot(widthAxis));
   const freedom=smooth26(0,5,r)*smooth26(.12,.6,width256.length());
   widthAxis.lerp(width256.normalize(),freedom).normalize();
"""+marker)


def stage():
    assert digest(base/'studio.js')=='8aabf114eb7039d7d17b99dbcac86e2cccdf26fe4861cf2efd3c2dd6952e468a'
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19052,19056)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    else:stage()
