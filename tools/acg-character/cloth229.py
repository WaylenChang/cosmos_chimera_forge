"""Combine the 223 sheet with the 226 equivalent projection and 228 soft assemblies."""
from cloth223 import ROOT,room as base,digest,wasm97,publish
from pose226 import stage as compile_solver
from cloth228 import material
import sys

room=ROOT/'rain82cloth229'


def stage():
    if digest(base/'studio.js')!='e8482e2c8ce3befbac3c2e7e6110a87623279f4fecf89938ee537ae0a9e6312e':
        raise ValueError('223 player drift')
    room.mkdir(exist_ok=True)
    code=material(compile_solver(room))
    publish(base,room,code,19023,19029)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
