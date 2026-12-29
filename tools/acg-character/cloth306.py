"""Resolve sewn edges after the common multi-row strain step."""
from cloth305 import room as base,ROOT,digest,publish,wasm97,hold,change
import shutil,sys
room=ROOT/'rain82cloth306'


def material(code):
    code=change(code,'   relax305(active,12);\n','')
    return change(code,'  precondition291(panels,passes);','''  precondition291(panels,passes);
  relax305(panels,12);''')


def stage():
    assert digest(base/'studio.js')=='4aaaaabc45bad277808696f83bf0605292f43b57edf69e3eca215212d62cfb3f'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19105,19106)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
