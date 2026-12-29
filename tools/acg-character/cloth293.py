"""Permit additional lining rotation only at inverted material triangles."""
from cloth292 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth293'


def material(code):
    return change(code,'    if(y[i].dot(s.guide[i])<.65)continue;', '''    // Release the director only while a local wall is inverted.
    const limit=fan.some(f=>f.mask&2)?.30:.65;
    if(y[i].dot(s.guide[i])<limit)continue;''')


def stage():
    assert digest(base/'studio.js')=='2237025862688409c5e0e70b2d58817e0358c4546ccd513ebb199a7988df5a27'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19092,19093)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
