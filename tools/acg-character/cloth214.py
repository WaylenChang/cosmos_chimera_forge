"""Test local bend-rate damping and linear air resistance in the common step."""
from cloth213 import ROOT,room as base,digest,wasm97,publish
from probe214 import viscous
import sys,shutil

room=ROOT/'rain82cloth214'


def stage():
    if digest(base/'studio.js')!='325646e05a35f769c393607bda0066855ad99a80030770a6305a3140bada32a5':
        raise ValueError('213 player drift')
    code=viscous((base/'studio.js').read_text(encoding='utf8'),'180','6')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19014,19015)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
