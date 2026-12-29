"""Allow sliding if the sticking solution leaves tension or unresolved contact."""
from cloth202 import room as base, ROOT, digest, wasm97, publish
from pathlib import Path
import shutil
import sys
here=Path(__file__).resolve().parent
room=ROOT/'rain82cloth203'


def player():
    if digest(base/'studio.js')!='41f265aa8a7acfdba89ab33dcd86c7978f0872e32007643d82b522e0934a24cc':
        raise ValueError('202 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    # A slack row can hide a new tensile peak on a different row of the same face.
    for old,new in [
        ("const peak=[0,0];","const peak=[0,0],tension=[0,0];"),
        ("peak[f]=Math.max(peak[f],Math.abs(excess));",
         "tension[f]=Math.max(tension[f],excess);\n    peak[f]=Math.max(peak[f],Math.abs(excess));"),
        ("return {load,energy,peak,hits,", "return {load,energy,peak,tension,hits,"),
        ("value<=stick.peak[f]", "value<=stick.peak[f]&&slide.tension[f]<=stick.tension[f]"),
    ]:
        if code.count(old)!=1:
            raise ValueError(old)
        code=code.replace(old,new)
    return code


def stage():
    code=player()
    room.mkdir(exist_ok=True)
    for name in ('weave.c','weave.wasm'):
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19003,19004)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
