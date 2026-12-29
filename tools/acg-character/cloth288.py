"""Relax a compressed shoulder after reconstructing both lining walls."""
from cloth286 import room as base,source,trial,ROOT,digest,publish,wasm97,hold,change,shoulder,check
from pathlib import Path
import shutil,sys
room=ROOT/'rain82cloth288'


from pressure288 import pressure


def stage():
    assert digest(base/'studio.js')=='ef0c7934434f8a8fa1af9bf217cf48d348c48f9c9f53f605072695a568d6aa76'
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,pressure((base/'studio.js').read_text(encoding='utf8'),3),19086,19088)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--hold' in sys.argv:hold(room)
    elif '--audit' in sys.argv:
        check(room,shoulder,'bend266',3,diagnostic=True,output='local267.json')
        for tag in ('width262','impact246','bowShots'):trial(room,tag)
    else:stage()
