"""Redistribute weft stress with linked warp rotations."""
from cloth268 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth270'


def material(code):
    marker=' function finish254(){'
    code=change(code,marker,Path(__file__).with_name('span270.js').read_text()+marker)
    return change(code,'  if(resolve196(true))copy185(draw154,saved206);\n }\n function settle210()',"""  if(resolve196(true))copy185(draw154,saved206);
  copy185(saved206,draw154);
  for(let f=0;f<2;f++)span270(draw154[f],rest[f],dirs172[f],thickness172[f],inward171[f]);
  if(resolve196(true))copy185(draw154,saved206);
 }
 function settle210()""")


def stage():
    assert digest(base/'studio.js')=='768ba7125d3ef21900925577bb3d8cda13c4cf06962b2c6c2b1c1cce45a6a6a2'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19068,19070)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
