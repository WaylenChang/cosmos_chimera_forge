"""Apply the same common-axis bending constraints to both joined edges."""
from cloth241 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from cloth238 import room as assets
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth242'


def material(code):
    marker=' let valid215=false,seed215=false;'
    code=change(code,marker,marker+"""
 // The collision warm start owns the supported geometry. Do not feed
 // the final hem bending pass back into the next contact search.
 const support242=rest.map(sheet=>sheet.map(()=>new V()));
 let eligible242=false;""")
    code=change(code,'if(seed215)copy185(prior215,draw154);','if(seed215)copy185(prior215,support242);')
    code=change(code,'spread238();spread239();','spread238();copy185(support242,draw154);eligible242=!resolve196(true)&&evaluate185().residual<=.000081;spread239();')
    return change(code,'valid215=!resolve196(true)','valid215=eligible242&&!resolve196(true)')


def stage():
    if digest(base/'studio.js')!='25abba15fdffe82f7c0872ef3763bbf42670a1dff74e62d80573700425275ce2':
        raise ValueError('241 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(assets/name,room/name)
    publish(assets,room,material((base/'studio.js').read_text(encoding='utf8')),19038,19042)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
