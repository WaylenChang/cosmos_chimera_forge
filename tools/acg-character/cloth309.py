"""Stage the same temporary lining kernel for mounted review, keeping 307 intact."""
from paired309 import room as base,candidate,wasm97,publish,digest,job,baseline
from lower289 import capture
from compare289 import read
from pathlib import Path
import json,sys,shutil
room=base.parent/'rain82cloth309'
clips={'chr_run':'跑步','chr_atk_axe_hammer_2h_dash':'雙手斧錘衝刺','chr_atk_axe_1h_sweep':'單手斧橫掃','chr_swim_move':'游泳'}

def stage():
    code=candidate()
    assert digest(base/'amemori_sumiha.glb')==digest(base.parent/'rain82drape155/amemori_sumiha.glb')
    if room.exists():
        assert (room/'studio.js').read_bytes()==code.encode()
        return
    room.mkdir()
    for name in ('weave.c','weave.wasm'):shutil.copyfile(base/name,room/name)
    publish(base,room,code,19107,19109)

def receipt():
    done=json.loads((job/'complete.json').read_bytes())
    assert done['inputs']['served.json']['studio.js']==digest(room/'studio.js')
    assert done['inputs']['served.json']['amemori_sumiha-astra_fit.glb']==digest(room/'amemori_sumiha.glb')
    paired=json.loads((job/'compared.json').read_bytes())
    assert len(paired)==done['clips']==11 and sum(x['poses'] for x in paired)==done['poses']==309
    for r,c in zip(paired,baseline(),strict=True):
        assert r['name']==c['name'] and r['poses']==len(c['rows'])
        assert not r['new'] and not any(r['peakIncrease']),r
    print('Paired faces',list(map(sum,zip(*(r['flags'] for r in paired)))))

def sample():
    for name in clips:
        ref=read(base,name)
        if not (room/'lower289'/name/'walls.json.gz').exists():
            capture(room,name,ref['summary'])
        a=read(room,name)
        assert ref['cuts']==a['cuts'] and ref['summary']==a['summary']
        print(name,a['summary'],flush=True)

if __name__=='__main__':
    if '--serve' in sys.argv:
        wasm97.DST=room
        wasm97.serve()
    elif '--capture' in sys.argv:sample()
    elif '--verify' in sys.argv:receipt()
    else:stage()
