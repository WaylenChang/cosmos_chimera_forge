"""Reduce lining strain on each thickness sphere with incident face guards."""
from cloth306 import room as base,ROOT,digest,publish,wasm97,hold,change
from pathlib import Path
import shutil,sys
room=ROOT/'rain82cloth307'


def material(code):
    marker=' function inner292(s,passes){'
    code=change(code,marker,Path(__file__).with_name('tighten307.js').read_text()+marker)
    return change(code,'    surface.guide=guide;','    surface.guide=guide;\n    tighten307(surface);')


def stage():
    assert digest(base/'studio.js')=='0e2025db91aaaf65c1123bdb31eaab7df65f8d133d1a38347f3701023e0b8ae1'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19106,19107)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:stage()
