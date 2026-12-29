"""Penalize a collapsing projected area in the rotating local cloth frame."""
from cloth263 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change
from cloth199 import embed_kernel
from pathlib import Path
import sys
room=ROOT/'rain82cloth264'


def material(folder):
    code=(base/'studio.js').read_text(encoding='utf8')
    k=(base/'weave.c').read_text()
    k=change(k,' V a=scale(cross(v,dn),gain),b=scale(cross(dn,u),gain);',""" // The tangent derivative vanishes for an overturned triangle.
 // Use the material normal to retain signed area below half the cut area.
 V drive=scale(dn,gain);
 double ratio=l*dot(n,goal)/(rest+1e-12);
 double loss=clamp(.5-ratio,0,1);
 drive=add(drive,scale(goal,.65*loss));
 V a=cross(v,drive),b=cross(drive,u);""")
    return embed_kernel(base,folder,code,k,strip_debug=True)


def stage():
    assert digest(base/'studio.js')=='be5692b7186a7682eaf6c0e3521064c21a578b782b126f892b75fc8b83e76ddb'
    room.mkdir(exist_ok=True)
    publish(base,room,material(room),19063,19064)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
