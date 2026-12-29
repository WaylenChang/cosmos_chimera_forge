"""Relax local folds at constant longitudinal segment lengths."""
from cloth210 import ROOT,room as base,digest,wasm97,publish
from pathlib import Path
import sys,shutil

room=ROOT/'rain82cloth211'


def stage():
    if digest(base/'studio.js')!='0e6be7dd4d9d275524ce1eaa17b17b0285d8f904fe494d9ea054e90e3069dad1':
        raise ValueError('210 player drift')
    code=(base/'studio.js').read_text(encoding='utf8')
    kernel=Path(__file__).with_name('fold211.js').read_text()
    marker=' function route185(){'
    if code.count(marker)!=1 or code.count('settle210();')!=1:
        raise ValueError('Unexpected sleeve kernel')
    code=code.replace(marker,kernel+marker).replace('settle210();','settle210();relax211();')
    room.mkdir(exist_ok=True)
    for name in ['weave.c','weave.wasm']:
        shutil.copyfile(base/name,room/name)
    publish(base,room,code,19011,19012)


if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    else:
        stage()
