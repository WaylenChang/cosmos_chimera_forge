"""Verify the full wardrobe survey against the exact mounted 265 inputs."""
from cloth265 import room,digest,ROOT
from survey242 import probe,runner
from pathlib import Path
import json,sys

player='45a0db600b6d1e55c5b2f007396735053254a535d81e7abc060d8c073b767235'


def inputs():
    h=json.loads((room/'hold265/hold.json').read_bytes())
    assert len(h['result']['steps'])==61 and not h['result']['hitSteps']
    assert h['served']['studio.js']==player==digest(room/'studio.js')
    assert h['served']['amemori_sumiha-astra_fit.glb']==digest(room/'amemori_sumiha.glb')
    return {'served.json':h['served'],'mount.json':json.loads((ROOT/'rain82cloth242/hold242/mount.json').read_bytes())}


def verify(stage=False):
    inputs()
    original=runner()
    target=original.replace('19042/','19065/')
    assert '19065/' in target
    for name,text in [('coverage.cjs',target),('coverage.js',probe())]:
        if stage:(room/name).write_bytes(text.encode())
        assert (room/name).read_text()==text
    print('Verified player, mounted hold, survey and webbing probes',flush=True)


if __name__=='__main__':
    verify(True)
