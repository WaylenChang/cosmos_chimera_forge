"""Continue membrane relaxation under unresolved transverse tension."""
from tension284 import kernel
from cloth283 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth284'


def stage():
    assert digest(base/'studio.js')=='22e33a9812a716dceb3cd6fc04da1d65a3e639cb36ac6511a6cfb6865bd482c3'
    room.mkdir(exist_ok=True)
    publish(base,room,kernel(room,48),19083,19084)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
