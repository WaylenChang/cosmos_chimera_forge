"""Use the measured serial player itself for the continuous survey."""
from cloth212 import room,digest
import json


def verify():
    player='7def7241df80432dea83fb37a5aa0066f184cfd55513fec900401474f58449e9'
    served={'studio.js':player,'amemori_sumiha-astra_fit.glb':'0d23a4d257b1a701bd5e5a8223532691172840f27d1b303979e42b1cf990f2f1'}
    if digest(room/'studio.js')!=player:
        raise ValueError('Unexpected player')
    for folder in ['faces','challenge','hemRoll','bowShots']:
        if json.loads((room/folder/'served.json').read_bytes())!=served:
            raise ValueError(folder)
    if (room/'coverage.js').read_bytes()!=(room/'travel185.js').read_bytes():
        raise ValueError('Measurement drift')
    if json.loads((room/'browserReplay212.json').read_bytes())['peakMM']>1e-5:
        raise ValueError('Replay mismatch')


def stage():
    probe=(room/'travel185.js').read_text()
    runner=(room/'survey.cjs').read_text()
    if 'travel,count' not in probe or 'const hits=contacts(panels);' not in probe:
        raise ValueError('Incomplete measurement')
    if runner.count("'survey.js'")!=1 or '19013/' not in runner:
        raise ValueError('Unexpected survey runner')
    (room/'coverage.js').write_bytes((room/'travel185.js').read_bytes())
    (room/'coverage.cjs').write_text(runner.replace("'survey.js'","'coverage.js'"))


if __name__=='__main__':
    stage()
    verify()
