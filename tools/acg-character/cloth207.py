"""Run the paired yarn projection in the existing WebAssembly kernel."""
from cloth206 import ROOT, room as base, digest, wasm97, publish
from path207 import compile_player
import sys

room=ROOT/'rain82cloth207'


def stage():
    if digest(base/'studio.js')!='ce038492802a1fa43f5c31f445201e02016e185cf84d509a31d1ac589bbd1009':
        raise ValueError('206 player drift')
    room.mkdir(exist_ok=True)
    code=compile_player(room)
    publish(base,room,code,19007,19008)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
