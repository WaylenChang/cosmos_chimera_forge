"""Distribute the shared seam load through multiple rows of the original pattern."""
from cloth232 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from pathlib import Path
import sys,shutil
room=ROOT/'rain82cloth238'


def material(code):
    marker=' function shell210('
    code=change(code,marker,Path(__file__).with_name('guard238.js').read_text()+Path(__file__).with_name('spread238.js').read_text()+marker)
    return change(code,'relax212();trace163','relax212();spread238();trace163')


def stage():
    if digest(base/'studio.js')!='f575714424043d2c165dbafd6d63f1eeac0d837113a3c3c1ce9415ccad8fbb79':
        raise ValueError('232 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19032,19038)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
