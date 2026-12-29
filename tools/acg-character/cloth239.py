"""Apply the same common-axis bending constraints to both joined edges."""
from cloth238 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth239'


def material(code):
    code=change(code,'function protected238(depth){','function protected238(depth,start=0){')
    code=change(code,'for(let r=0;r<depth;r++)for(let c=0;c<W-1;c++){','for(let r=start;r<start+depth;r++)for(let c=0;c<W-1;c++){')
    marker=' function shell210('
    code=change(code,marker,Path(__file__).with_name('spread239.js').read_text()+marker)
    return change(code,'spread238();trace163','spread238();spread239();trace163')


def stage():
    if digest(base/'studio.js')!='87c39bfbd74469ec32b071ebb0916deb748234f6d6f8809e134dc91c6dd4c20f':
        raise ValueError('238 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19038,19039)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
