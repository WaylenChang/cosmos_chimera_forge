"""Area-weighted, rotation-invariant sleeve study. No changes to the original cut."""
from cloth217 import ROOT,room as base,digest,wasm97,publish
from hold223 import material
import sys,shutil

room=ROOT/'rain82cloth223'


def stage():
    if digest(base/'studio.js')!='d4810ea1bb3c97b6c2c3b541daf4251457a3ad1c6828d08a0093e86bad4c54a0':
        raise ValueError('217 player drift')
    code=material((base/'studio.js').read_text(encoding='utf8'))
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19018,19023)
    if digest(room/'studio.js')!='e8482e2c8ce3befbac3c2e7e6110a87623279f4fecf89938ee537ae0a9e6312e':
        raise ValueError('Mounted hold mismatch')


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
