"""Preserve the tangent of compressed cloth during longitudinal projection."""
from cloth295 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth296'


def material(code):
    code=change(code,' function ring290(',''' // A support can compress a chain below its cut length. Bound the
 // attraction to that support by local tangential reach so it cannot
 // pull a projected segment back through its predecessor.
 function project296(x,raw,i,w,pitch,line,correction){
  const prev=x[i-w];
  const tangent=line.subVectors(raw[i],raw[i-w]);
  if(tangent.lengthSq()<1e-16&&i>=2*w)tangent.subVectors(prev,x[i-2*w]);
  if(tangent.lengthSq()<1e-16)tangent.subVectors(raw[i],prev);
  const reach=tangent.length();
  correction.subVectors(raw[i-w],prev);
  if(correction.lengthSq()>.49*reach*reach)correction.setLength(.7*reach);
  x[i].copy(prev).add(tangent.add(correction).setLength(pitch));
 }
 function ring290(''')
    return change(code,'''     const prev=world[i-width];
     line.subVectors(pt,prev).setLength(length[i]);
     pt.addVectors(prev,line);''','''     project296(world,move,i,width,length[i],line,delta);''')


def stage():
    assert digest(base/'studio.js')=='c3df0d8952e6dada2712b7a78c46ac796016190b81b4dd34f643a8d874ba6abc'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19095,19096)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
