"""Allow sliding if the sticking solution leaves tension or unresolved contact."""
from cloth200 import room as base, ROOT, digest, wasm97, publish
from pathlib import Path
import shutil
import sys
here=Path(__file__).resolve().parent
room=ROOT/'rain82cloth201'


def player():
    if digest(base/'studio.js')!='978e5cdc0f7391c7c7def6ef9e01b8a07db6a8a446de8ca6f316759e867b3d9e':
        raise ValueError('200 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    entry=' function route185(){'
    for before,after in [
        (entry,(here/'contact201.js').read_text()+entry),
        ('  contact196(shell196);','  return contact196(shell196);'),
        ('stationFree*(1-Math.min','stationFree*(1-slip201*Math.min'),
        ('route185();resolve196();trace163("final");','contact201();trace163("final");'),
    ]:
        if code.count(before)!=1:
            raise ValueError(before)
        code=code.replace(before,after)
    return code


def stage():
    code=player()
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19001,19002)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
