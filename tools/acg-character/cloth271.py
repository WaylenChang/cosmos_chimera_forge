"""Redistribute weft stress with linked warp rotations."""
from cloth268 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth271'


def material(code):
    from cloth270 import material as rotation
    code=rotation(code)
    code=change(code,'let torque=0,stiff=0,initial=0;', 'let torque=0,stiff=0,initial=0,localBefore=0,rowsBefore=0;')
    code=change(code,'initial+=e*e+row[j]*row[j]/(2*(w-1));',"""initial+=e*e+row[j]*row[j]/(2*(w-1));
       localBefore+=e*e;rowsBefore+=.5*row[j]*row[j];""")
    code=change(code,'      let cost=0;\n      for(let j=l+1;j<h;j++){','      let cost=0,localAfter=0,rowsAfter=0;\n      for(let j=l+1;j<h;j++){')
    code=change(code,'shift+=len-backup[j].distanceTo(p[k]);cost+=e*e;', 'shift+=len-backup[j].distanceTo(p[k]);cost+=e*e;localAfter+=e*e;')
    code=change(code,'       cost+=y*y/(w-1);','       cost+=y*y/(w-1);rowsAfter+=y*y;')
    return change(code,'if(cost>=initial||!patch(c,l,h,false)', 'if(localAfter>localBefore||rowsAfter>rowsBefore||cost>=initial||!patch(c,l,h,false)')


def stage():
    assert digest(base/'studio.js')=='768ba7125d3ef21900925577bb3d8cda13c4cf06962b2c6c2b1c1cce45a6a6a2'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19068,19071)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
