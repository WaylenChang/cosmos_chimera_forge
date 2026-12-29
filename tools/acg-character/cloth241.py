"""Apply the same common-axis bending constraints to both joined edges."""
from cloth240 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth241'


def material(code):
    # The initial seam is still awaiting wall relaxation. Protect only the
    # finished faces when redistributing the remaining seam compression.
    code=change(code,'function crown208(grid,cut,field,depth,passes,limit,sign,gauge){',
                     'function crown208(grid,cut,field,depth,passes,limit,sign,gauge,finished=false){')
    code=change(code,'else if(flags&~priorFaces[index])','else if(finished&&(flags&~priorFaces[index]))')
    # Preserve the measured upper-seam control through all earlier stages.
    return change(code,'Math.sqrt(depth),inward171,g))break;', 'Math.sqrt(depth),inward171,g,true))break;')


def stage():
    if digest(base/'studio.js')!='d532c0201a30f435c52e8f77878d086736b9cacf0e3252ababba98c358430342':
        raise ValueError('240 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19040,19041)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
