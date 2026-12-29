"""Seat the fitted webbing on the current sewn shoulder surface."""
from cloth232 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth235'


def material(code):
    marker='   const deferred97=[],profiles105=[];'
    here=Path(__file__).parent
    strap=(here/'seat233.js').read_text()
    pad=(here/'seat234.js').read_text()
    pad=pad[pad.index('   function seat234'):].replace('support234','support233')
    code=change(code,marker,strap+pad+marker)
    marker="      write(m,dst,a.i,tmp.copy(a.v));\n     }\n    }\n    if(role==='roen')for(const item of view.fit35.pads){"
    return change(code,marker,"""     }
    }
    if(rain)(pad?seat234:seat233)(profile);
    for(const r of profile)if(r.rails[0].active)for(const a of r.ring)write(m,dst,a.i,tmp.copy(a.v));
    if(role==='roen')for(const item of view.fit35.pads){""")


def stage():
    if digest(base/'studio.js')!='f575714424043d2c165dbafd6d63f1eeac0d837113a3c3c1ce9415ccad8fbb79':
        raise ValueError('232 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19032,19035)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
