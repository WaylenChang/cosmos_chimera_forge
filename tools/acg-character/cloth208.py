"""Turn paired sleeve columns under compression, testing supported yarns and walls."""
from cloth207 import ROOT,room as base,digest,wasm97,publish
from upload208 import once_per_wrap
from pathlib import Path
import sys,shutil

room=ROOT/'rain82cloth208'


def stage():
    if digest(base/'studio.js')!='1c9662cad08aaf3ef86556520baaad1690bb13ef5ec326c0b83f8a89556ecf58':
        raise ValueError('207 player drift')
    code=once_per_wrap((base/'studio.js').read_text(encoding='utf8'))
    crown=Path(__file__).with_name('crown208.js').read_text()
    for old,new in [
        (' function route185(){',crown+' function route185(){'),
        ('select206();trace163("final");','select206();rim208();trace163("final");'),
        ('return p=>{\n  for(const [i,v] of points)','return (p,probe=false)=>{\n  for(const [i,v] of points)'),
        ('let hits=check(p);','let hits=check(p);\n  if(probe)return hits;'),
        ('function resolve196(){','function resolve196(probe=false){'),
        ('return contact196(shell196);','return contact196(shell196,probe);'),
    ]:
        if code.count(old)!=1:
            raise ValueError(old)
        code=code.replace(old,new)
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19008,19009)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
