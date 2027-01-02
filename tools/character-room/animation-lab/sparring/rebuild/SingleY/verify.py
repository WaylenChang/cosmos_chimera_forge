"""Fail on lost amplitude, slower attack, misaligned grips or stale output."""
import json,csv
from base_y import *
def read(n):
    with (Y/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def verify():
    stats=json.loads((Y/'summary.json').read_bytes())
    for bank in ['Y','edges']:
        r=stats[bank]
        assert r['cross']==r['lost']==0 and r['floorMM']>=0 and r['grip']<2,r
    attacks=read('amplitude.csv')
    assert len(attacks)>88
    for row in attacks:
        for name in ['arc','span','peak','contact']:assert float(row[name])>.9999,(row,name)
    strokes=read('strokes.csv')
    assert len(strokes)==78
    x,y=[{(r['stem'],r['slot'],r['tool']):r for r in strokes if r['stage']==b} for b in 'XY']
    for key,r in y.items():
        for name in ['launch','through','withdraw']:
            assert float(r[name])>=float(x[key][name])-.0001,(key,name)
        assert float(r['backtrack'])==0
    lanes=[r for r in read('lanes.csv') if r['bank']=='Y']
    assert len(lanes)==53
    for r in lanes:
        if r['kind']=='cut':assert float(r['across'])<.003 and float(r['drop'])>1.7
        else:assert float(r['feed'])>.24 and float(r['minimumCos'])>.97 and float(r['lateral'])<.01,r
    wheel=read('wheel.csv')
    for r in wheel:
        if r['edge']=='False':
            assert float(r['Y_bend'])<80 and float(r['Y_axial'])<float(r['X_axial']),r
    assert len(read('seams-X.csv'))==len(read('seams.csv'))==4660
    assert len(read('balance.csv'))==2519
    playback=json.loads((Y/'playback.json').read_bytes())
    for s in STEMS:
        bank=load(pathq(s,'Y'))['asset']['extras']
        assert bank['parent']==sha(pathq(s,'X'))
        assert playback[s][3]==sum(1+(e['frames']-1)*e['density'] for e in bank['edges'].values())
    print('Verified',len(attacks),'attack tracks, 39 dagger beats, wheel, contacts, edge graph and browser samples.')
if __name__=='__main__':verify()
