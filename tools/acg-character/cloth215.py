"""Balance compression against tensile load on each sleeve panel."""
from cloth214 import ROOT,room as base,digest,wasm97,publish
from load215 import relax
import sys,shutil

room=ROOT/'rain82cloth215'


def stage():
    if digest(base/'studio.js')!='038dd1c7acf63b1bef0add7feea3f87549851e4ce144e7bb39faf16fa364862e':
        raise ValueError('214 player drift')
    code=relax((base/'studio.js').read_text(encoding='utf8'))
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19015,19016)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
