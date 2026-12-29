"""Constrain lining length on the paired material spheres."""
from cloth291 import room as base,ROOT,digest,publish,wasm97,hold,change,here
import shutil,sys
room=ROOT/'rain82cloth292'


def material(code):
    marker=' function orient291(s){'
    code=change(code,marker,(here/'inner292.js').read_text()+marker)
    return change(code,'   orient291(surface);','   orient291(surface);\n   inner292(surface,6);')


def stage():
    assert digest(base/'studio.js')=='2be0e5c11ef75771c5edbeca51e80cbe7c3810eed1ee42cb408eb95e1abd4709'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19091,19092)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
