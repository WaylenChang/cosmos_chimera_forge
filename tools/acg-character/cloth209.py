"""Project the lining on the final supported outer surface."""
from cloth208 import ROOT,room as base,digest,wasm97,publish
from pathlib import Path
import sys,shutil

room=ROOT/'rain82cloth209'


def stage():
    if digest(base/'studio.js')!='68acb78e3eb0df50c361da9bc511db6b42ff0c071f1e219ec0198b3296ed376c':
        raise ValueError('208 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    shell=Path(__file__).with_name('shell209.js').read_text()
    for old,new in [
        (' function route185(){',shell+' function route185(){'),
        ('rim208();trace163("final");','rim208();settle209();trace163("final");'),
    ]:
        if code.count(old)!=1:
            raise ValueError(old)
        code=code.replace(old,new)
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19009,19010)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
