"""Coupled weft relaxation and orientation constraints on the detailed waist cut."""
from cloth290 import room as base,ROOT,digest,publish,wasm97,hold,change,here
import shutil,sys
room=ROOT/'rain82cloth291'


def material(code):
    marker=' function cloth290(pieces,passes){'
    code=change(code,marker,(here/'strip291.js').read_text()+(here/'orient291.js').read_text()+marker)
    code=change(code,'  for(let r=1;r<Math.max(...panels','  precondition291(panels,passes);\n  passes=8;\n  for(let r=1;r<Math.max(...panels')
    code=change(code,'  cloth290(surfaces,32);','  cloth290(surfaces,48);')
    call='   lining289(world,lining,guide,innerCut,width,gap);'
    return change(code,call,call+'\n   orient291(surface);')


def stage():
    assert digest(base/'studio.js')=='1397aaac2a9f367e3c51305f58ff58f7873d8f5f734de2dccfe0edced1486647'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19090,19091)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
