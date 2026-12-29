"""Use the area-weighted particle material with the compiled lining projection."""
from cloth223 import ROOT,room as base,digest,wasm97,publish
from pose226 import stage as compile_solver
from sweep219 import material
import sys

room=ROOT/'rain82cloth227'


def stage():
    if digest(base/'studio.js')!='e8482e2c8ce3befbac3c2e7e6110a87623279f4fecf89938ee537ae0a9e6312e':
        raise ValueError('223 player drift')
    room.mkdir(exist_ok=True)
    code=material(compile_solver(room),.7,.6,.5)
    publish(base,room,code,19023,19027)
    if digest(room/'studio.js')!='46175f60daecd116840237b0469e0f029218a779e73e6d3d45eca5bd1d1f3168':
        raise ValueError('Reproducible build mismatch')


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
