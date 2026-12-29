"""Estimate the wrap angle using two components expressed in metres."""
from cloth215 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
import sys,shutil

room=ROOT/'rain82cloth216'


def stage():
    if digest(base/'studio.js')!='bcdedcd0e2e02db873c5d96f49fd9899c7a196abcef6397e4bb2ef4fb7102ec9':
        raise ValueError('215 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    code=change(code,'let phi=Math.atan2(y+.24*common/Math.max(.01,span),x);',
                '''// Blend transverse displacements before resolving their angle.
   let phi=Math.atan2(y+.24*common,x);''')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19016,19017)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
