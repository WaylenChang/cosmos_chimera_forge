"""Include binding reactions in the membrane force assembly."""
from mobility282 import kernel,options
from cloth278 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth283'


def stage():
    assert digest(base/'studio.js')=='e856d6f23e0faa0477d86d6dcefd9351f3a7e5809ce1d7074a73961e3ed0877e'
    room.mkdir(exist_ok=True)
    publish(base,room,kernel(room,options['binding']),19078,19083)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
