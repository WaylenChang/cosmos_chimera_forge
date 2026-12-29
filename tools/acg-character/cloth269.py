"""Relieve weft strain along the supported surface before the coupled solve."""
from cloth268 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth269'


def material(code):
    marker=' function wrap161(){'
    code=change(code,marker,Path(__file__).with_name('slide269.js').read_text()+marker)
    return change(code,'wrap161();trace163("wrapped");','wrap161();redistribute269();trace163("wrapped");')


def stage():
    assert digest(base/'studio.js')=='768ba7125d3ef21900925577bb3d8cda13c4cf06962b2c6c2b1c1cce45a6a6a2'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19068,19069)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
