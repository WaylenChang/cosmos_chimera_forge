"""Bound the condition number of the waist projection."""
from cloth293 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth294'


def material(code):
    return change(code,'     const diagonal=a.lengthSq()+b.lengthSq()+(error>0?.10:.001);',"""     // Uniform compliance bounds the inverse even at nearly collinear
     // links and avoids switching stiffness at zero strain.
     const diagonal=a.lengthSq()+b.lengthSq()+.15;""")


def stage():
    assert digest(base/'studio.js')=='0fafc5e6f103720112f02049cfdd88e6102095dfb2f797b6082adb19a21a9cca'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19093,19094)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
