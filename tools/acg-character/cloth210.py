"""Project the lining on the final supported outer surface."""
from cloth209 import ROOT,room as base,digest,wasm97,publish
from pathlib import Path
import sys,shutil

room=ROOT/'rain82cloth210'


def stage():
    if digest(base/'studio.js')!='37fbf9527f3ca2622ae23a52e62e17630ee4a7dafedad797132f504f314b88e7':
        raise ValueError('209 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    old=Path(__file__).with_name('shell209.js').read_text()
    new=Path(__file__).with_name('seam210.js').read_text()
    if code.count(old)!=1 or code.count('settle209();')!=1:
        raise ValueError('Unexpected lining kernel')
    code=code.replace(old,new).replace('settle209();','settle210();')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19010,19011)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
