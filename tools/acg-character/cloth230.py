"""Constrain the visible assembly edges in the current skinned frame."""
from cloth229 import ROOT,room as base,digest,wasm97,publish
from probe214 import change
from pathlib import Path
import sys,shutil

room=ROOT/'rain82cloth230'


def material(code):
    start=code.index('function mount85(')
    end=code.index('function update26(',start)
    block=code[start:end]
    marker=' let outfit,pack86,drawn=false;'
    block=change(block,marker,Path(__file__).with_name('finish230.js').read_text()+marker)
    block=change(block,'for(const {m,p,g} of pieces)if(m.visible){','for(const piece of pieces)if(piece.m.visible){\n     const {p,g}=piece;')
    assert block.count('p.needsUpdate=true;normals94(g);')==2
    return code[:start]+block.replace('p.needsUpdate=true;normals94(g);','finish230(piece);p.needsUpdate=true;normals94(g);')+code[end:]


def stage():
    if digest(base/'studio.js')!='8a96f1303a3f51c17353a26f9aa3dd69e510046f4b47736b89981bed1f5fcc75':
        raise ValueError('229 player drift')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,material((base/'studio.js').read_text(encoding='utf8')),19029,19030)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
