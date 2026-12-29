"""Restore compressed hem edges only when the entire free seam is short."""
from cloth204 import room as base, ROOT, digest, wasm97, publish
from cloth199 import embed_kernel
import sys

room = ROOT/'rain82cloth205'


def stage():
    if digest(base/'studio.js')!='b489c24b989aa5c99a5d3b274f981c76860c275fa38f1056ef015e388ff922a7':
        raise ValueError('204 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    kernel=(base/'weave.c').read_text()
    start=kernel.index('static void hem189(void)')
    hem=kernel[start:]
    from pathlib import Path
    block=Path(__file__).with_name("hem205.c").read_text()
    marker="  for(int c=0;c<W;c++){\n   V v=delta[c];"
    if hem.count(marker)!=1 or hem.count("if(l<.00001)continue;")!=1:
        raise ValueError('204 hem drift')
    hem=hem.replace(marker,block+marker).replace('if(l<.00001)continue;', 'if(l<.0000001)continue;')
    room.mkdir(exist_ok=True)
    publish(base,room,embed_kernel(base,room,code,kernel[:start]+hem),19005,19006)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
